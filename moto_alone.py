"""Which mistakes does moto find without the rules of mockkit-terraform? Writes moto-alone.csv.

./setup.sh once, then: uv run python moto_alone.py        about three minutes
"""

import csv
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from mockkit_terraform.cli import count_runs, end
from mockkit_terraform.mock import AwsMock, terraform_program

from test_examples import EXAMPLES, HERE, MISTAKES

WAIT = 150  # seconds; moto needs about 120 to delete the subscriptions of example 01


def moto() -> tuple[subprocess.Popen, dict[str, str]]:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    program = str(Path(sys.executable).parent / "moto_server")
    server = subprocess.Popen(
        [program, "-H", "127.0.0.1", "-p", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    for _ in range(300):
        try:
            socket.create_connection(("127.0.0.1", port), 1).close()
            break
        except OSError:
            time.sleep(0.1)
    aws = AwsMock(port=port)
    # moto starts workflows only if it is asked to: the same start for both
    urllib.request.urlopen(aws.url + "/moto-api/config", b'{"stepfunctions": {"execute_state_machine": true}}').close()
    return server, aws.env


def result(example: Path, mistake: Path | None = None) -> str:
    folder = Path(tempfile.mkdtemp()) / "e"
    shutil.copytree(example, folder, ignore=shutil.ignore_patterns(".terraform", "mistakes"))
    (folder / ".terraform").symlink_to(example / ".terraform")
    if mistake:
        subprocess.run(["patch", "-s", "main.tf", str(mistake)], cwd=folder, check=True)
    runs = count_runs(folder, [])
    server, env = moto()
    terraform = subprocess.Popen(
        [terraform_program(), "test", "-no-color"],
        cwd=folder,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    late = threading.Event()

    def stop():
        late.set()
        end(terraform)

    timer = threading.Timer(WAIT, stop)
    timer.start()
    text, passed = "", 0
    for line in terraform.stdout:
        text += line
        passed += bool(re.search(r'^\s+run ".*"\.\.\. pass', line))
        if passed == runs:  # deleting everything is not the question here
            end(terraform)
            break
    timer.cancel()
    terraform.wait()
    server.terminate()
    server.wait()
    if passed == runs:
        return "passes"
    if late.is_set():
        return "does not finish"
    expected = mistake and re.search(r"^# expect: (.*)$", mistake.read_text(), re.M)[1]
    return "fails, right reason" if expected and re.search(expected, re.sub(r"\s+", " ", text)) else "fails"


if __name__ == "__main__":
    jobs = [(e, None) for e in EXAMPLES] + [(m.parent.parent, m) for m in MISTAKES]
    with ThreadPoolExecutor(8) as pool:
        found = list(pool.map(lambda j: result(*j), jobs))
    rows = sorted([e.name, m.stem if m else "good", r] for (e, m), r in zip(jobs, found, strict=True))
    with (HERE / "moto-alone.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["example", "version", "moto alone"], *rows])
    print("\n".join(", ".join(r) for r in rows))
