"""The examples of pipeline-rights: each policy is enough and holds nothing too much, and every mistake is found.

./setup.sh once, then: uv run pytest -n 4 test_pipeline_rights.py
"""

import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).parent / "pipeline-rights"
EXAMPLES = sorted(p.parent for p in HERE.glob("[01]*/main.tf"))
MISTAKES = sorted(HERE.glob("[01]*/mistakes/*.patch"))


def program(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def copied(example: Path, folder: Path) -> Path:
    if not (example / ".terraform").exists():
        pytest.fail("run ./setup.sh first")
    shutil.copytree(example, folder, ignore=shutil.ignore_patterns(".terraform", "mistakes", "*.zip"))
    (folder / ".terraform").symlink_to(example / ".terraform")
    return folder


def as_pipeline(folder: Path) -> tuple[int, str]:
    """Without --fast: a pipeline must be able to delete too."""
    command = ["mockkit-terraform", "test", "-no-color", "--runner-policy", "runner-policy.json"]
    if (folder / "runner-boundary.json").exists():
        command += ["--runner-boundary", "runner-boundary.json"]
    done = subprocess.run(command, cwd=folder, capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


def allowed(folder: Path) -> set[str]:
    """The actions that the policy allows."""
    statements = json.loads((folder / "runner-policy.json").read_text())["Statement"]
    lists = [s["Action"] for s in statements if s["Effect"] == "Allow"]
    return {a for x in lists for a in (x if isinstance(x, list) else [x])}


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda p: p.name)
def test_the_policy_is_enough_and_holds_nothing_too_much(example, tmp_path):
    code, text = as_pipeline(copied(example, tmp_path / "e"))
    assert code == 0 and ", 0 refused." in text, text
    unsure = set(re.findall(r"not sure, please check: (\S+)", text))
    assert bool(unsure) == (example.name == "13-not-sure"), text
    used = int(re.search(r"(\d+) actions allowed", text)[1]) + len(unsure)
    assert used == len(allowed(example)), text
    if unsure:  # the page shows the report
        assert text[text.index("Rights of the pipeline") :].strip() in (example / "README.md").read_text(), text


@pytest.mark.parametrize("mistake", MISTAKES, ids=lambda p: f"{p.parent.parent.name[:2]}-{p.stem}")
def test_mistake_is_found(mistake, tmp_path):
    folder = copied(mistake.parent.parent, tmp_path / "e")
    subprocess.run(["patch", "-s", "-p0", "-i", str(mistake)], cwd=folder, check=True)
    expected = re.search(r"^# expect: (.*)$", mistake.read_text(), re.M)[1]
    code, text = as_pipeline(folder)
    assert code == 1, "the mistake was not found: " + text
    assert f"  {expected}" in text, text


def test_needed_writes_the_policy(tmp_path):
    """What needed.py prints is a policy that works, with the same actions as the one written by hand."""
    example = EXAMPLES[0]
    folder = copied(example, tmp_path / "e")
    policy = program("needed").needed(str(folder))
    (folder / "runner-policy.json").write_text(json.dumps(policy))
    assert allowed(folder) == allowed(example)
    assert as_pipeline(folder)[0] == 0


def test_the_questions_to_aws():
    """What ask_aws.py asks: the right account, and the facts of the conditions."""
    policy = json.loads((HERE / "01-hand-over-a-role/runner-policy.json").read_text())
    first, second = program("ask_aws").questions(policy, "222233334444")
    assert "lambda:CreateFunction" in first["ActionNames"] and first["ContextEntries"] == []
    assert second["ResourceArns"] == ["arn:aws:iam::222233334444:role/shop-app"]
    assert second["ContextEntries"] == [
        {
            "ContextKeyName": "iam:PassedToService",
            "ContextKeyValues": ["lambda.amazonaws.com"],
            "ContextKeyType": "string",
        }
    ]
