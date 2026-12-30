"""Which rights does my module need? Runs its test as a pipeline that may do everything, and prints a policy with
exactly what was asked for.

    uv run python pipeline-rights/needed.py pipeline-rights/01-hand-over-a-role
"""

import json
import sys

from mockkit_terraform import AwsMock

ALL = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}


def needed(folder: str) -> dict:
    with AwsMock(runner_policy=ALL) as aws:
        done = aws.terraform(folder, "test", "-no-color")
        if done.returncode:
            sys.exit(done.stdout + done.stderr)
        asked = aws.rights()
    actions: dict[str, set[str]] = {}
    for _result, operation, action, resource in asked:
        actions.setdefault(action or f"unknown, look it up: {operation}", set()).add(resource or "*")
    same: dict[tuple[str, ...], list[str]] = {}
    for action, resources in sorted(actions.items()):
        same.setdefault(("*",) if "*" in resources else tuple(sorted(resources)), []).append(action)
    return {
        "Version": "2012-10-17",
        "Statement": [{"Effect": "Allow", "Action": a, "Resource": list(r)} for r, a in same.items()],
    }


if __name__ == "__main__":
    print(json.dumps(needed(sys.argv[1]), indent=2))
