"""Every example must pass, and every mistake must be found, for the right reason.

./setup.sh once, then: uv run pytest -n 4
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).parent
EXAMPLES = sorted(p.parent for p in HERE.glob("0*/main.tf"))
MISTAKES = sorted(HERE.glob("0*/mistakes/*.patch"))


def terraform_test(example: Path, folder: Path, mistake: Path | None = None) -> tuple[int, str]:
    if not (example / ".terraform").exists():
        pytest.fail("run ./setup.sh first")
    shutil.copytree(example, folder, ignore=shutil.ignore_patterns(".terraform", "mistakes"))
    (folder / ".terraform").symlink_to(example / ".terraform")
    if mistake:
        subprocess.run(["patch", "-s", "main.tf", str(mistake)], cwd=folder, check=True)
    done = subprocess.run(
        ["mockkit-terraform", "test", "--fast", "-no-color"], cwd=folder, capture_output=True, text=True
    )
    return done.returncode, re.sub(r"\s+", " ", done.stdout + done.stderr)


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda p: p.name)
def test_good(example, tmp_path):
    code, text = terraform_test(example, tmp_path / "e")
    assert code == 0, text


@pytest.mark.parametrize("mistake", MISTAKES, ids=lambda p: f"{p.parent.parent.name[:2]}-{p.stem}")
def test_mistake_is_found(mistake, tmp_path):
    expected = re.search(r"^# expect: (.*)$", mistake.read_text(), re.M)[1]
    code, text = terraform_test(mistake.parent.parent, tmp_path / "e", mistake)
    assert code == 1, "the mistake was not found"
    assert re.search(expected, text), f"found, but not because of {expected!r}: {text[-1500:]}"
