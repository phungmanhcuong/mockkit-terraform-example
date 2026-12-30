"""Does the role on AWS still allow what the policy file says? Asks AWS itself. Nothing is created or changed.

    uv run python pipeline-rights/ask_aws.py <ARN of the role> <runner-policy.json>

The login needs iam:SimulatePrincipalPolicy for this role. Exit code 1 when something is not allowed.
"""

import json
import sys
from pathlib import Path

import boto3

MOCK = "111122223333"  # the account in the policy files of the examples


def listed(x) -> list:
    return x if isinstance(x, list) else [x]


def questions(policy: dict, account: str) -> list[dict]:
    """One question for each statement that allows something, with the facts that its conditions want to see."""
    text = json.loads(json.dumps(policy).replace(f":{MOCK}:", f":{account}:"))
    out = []
    for s in listed(text["Statement"]):
        if s["Effect"] != "Allow" or "Action" not in s or "Resource" not in s:
            continue
        facts = [
            {"ContextKeyName": key, "ContextKeyValues": listed(value)[:1], "ContextKeyType": "string"}
            for test, keys in s.get("Condition", {}).items()
            if test in ("StringEquals", "StringLike", "ArnEquals", "ArnLike")
            for key, value in keys.items()
        ]
        out.append({"ActionNames": listed(s["Action"]), "ResourceArns": listed(s["Resource"]), "ContextEntries": facts})
    return out


def main(role: str, file: str) -> int:
    iam, bad = boto3.client("iam", region_name="us-east-1"), 0
    for q in questions(json.loads(Path(file).read_text()), role.split(":")[4]):
        for page in iam.get_paginator("simulate_principal_policy").paginate(PolicySourceArn=role, **q):
            for r in page["EvaluationResults"]:
                if r["EvalDecision"] != "allowed":
                    bad += 1
                    print(f"{r['EvalDecision']}: {r['EvalActionName']} on {r['EvalResourceName'].split(':', 5)[-1]}")
    print(f"{bad} not allowed" if bad else "The role allows everything in the file.")
    return int(bool(bad))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
