"""The documents must not drift from the examples: links lead somewhere, shown code is the real code, and each page
names its mistakes with the words that the test really says (test_examples.py proves the words).

    uv run python test_docs.py        writes the shown code and the table again
"""

import ast
import csv
import re
from pathlib import Path

import pytest

HERE = Path(__file__).parent
RIGHTS = HERE / "pipeline-rights"
PAGES = [*sorted(HERE.glob("*.md")), *sorted(HERE.glob("0*/README.md")), *sorted(RIGHTS.glob("**/README.md"))]
MISTAKES = sorted(HERE.glob("0*/mistakes/*.patch"))
MISTAKES_OF_RIGHTS = sorted(RIGHTS.glob("[01]*/mistakes/*.patch"))


def moto_table() -> str:
    with (HERE / "moto-alone.csv").open() as f:
        rows = list(csv.DictReader(f))
    good = {r["example"]: r["moto alone"] for r in rows if r["version"] == "good"}
    out = ["| Example | Good version | Mistake 1 | Mistake 2 |", "|---|---|---|---|"]
    sign = {"passes": "❌ passes", "fails, right reason": "✅ found", "fails": "❌ fails, does not say why"}
    for example, how in good.items():
        others = [r["moto alone"] for r in rows if r["example"] == example and r["version"] != "good"]
        first = "✅ passes" if how == "passes" else f"❌ {how}"
        out.append(f"| {example[:2]} | {first} | " + " | ".join(sign.get(o, f"❌ {o}") for o in others) + " |")
    return "\n".join(out)


def source(kind: str, ref: str) -> str:
    path, _, name = ref.partition("::")
    text = (HERE / path).read_text()
    if kind == "run":
        return re.search(rf'^run "{name}" \{{.*?^\}}|^run "{name}" \{{\}}', text, re.M | re.S)[0]
    if kind == "function":
        node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
        first = min([node.lineno, *(d.lineno for d in node.decorator_list)])
        return "\n".join(text.splitlines()[first - 1 : node.end_lineno])
    return text.rstrip()


def filled(page: Path) -> str:
    text = re.sub(
        r"(<!-- (run|function|file): (\S+) -->\n```\w*\n).*?(^```)$",
        lambda m: m[1] + source(m[2], m[3]) + "\n" + m[4],
        page.read_text(),
        flags=re.S | re.M,
    )
    return re.sub(
        r"(<!-- generated: moto -->\n).*?(<!-- end -->)", lambda m: m[1] + moto_table() + "\n" + m[2], text, flags=re.S
    )


def name(path: Path) -> str:
    return path.relative_to(HERE).as_posix()


@pytest.mark.parametrize("page", PAGES, ids=name)
def test_shown_code_is_the_real_code(page):
    assert page.read_text() == filled(page), "run: uv run python test_docs.py"


@pytest.mark.parametrize("page", PAGES, ids=name)
def test_links_lead_somewhere(page):
    for link in re.findall(r"\]\(([^)\s]+)\)", page.read_text()):
        if link.startswith("https://"):
            continue
        path, _, part = link.partition("#")
        target = (page.parent / path).resolve() if path else page
        assert target.exists(), f"broken link {link}"
        heads = re.findall(r"^#+ (.+)$", target.read_text(), re.M) if part else []
        assert not part or part in {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in heads}, link


def test_every_example_has_a_page_and_a_row():
    readme = (HERE / "README.md").read_text()
    for folder in sorted(HERE.glob("0*/")):
        assert (folder / "README.md").exists() and f"({folder.name}/README.md)" in readme, folder.name
    folders, readme = sorted(RIGHTS.glob("[01]*/")), (RIGHTS / "README.md").read_text()
    for folder in folders:
        count = len(list(folder.glob("mistakes/*.patch")))
        row = next((x for x in readme.splitlines() if f"({folder.name}/README.md)" in x), "")
        assert (folder / "README.md").exists() and row.endswith(f"| {count} |"), folder.name
    assert f"These {len(folders)}\n" in readme and f"[{len(folders)} more examples]" in (HERE / "README.md").read_text()


@pytest.mark.parametrize("mistake", MISTAKES + MISTAKES_OF_RIGHTS, ids=name)
def test_every_mistake_is_on_its_page_with_the_real_words(mistake):
    page = (mistake.parent.parent / "README.md").read_text()
    row = next((x for x in page.splitlines() if f"(mistakes/{mistake.name})" in x), "")
    said = re.search(r"\| `([^`]+)` \|$", row)
    expected = re.search(r"^# expect: (.*)$", mistake.read_text(), re.M)[1]
    assert said and said[1] in expected.split("|"), row or "no row"


def test_moto_was_measured_for_every_version():
    with (HERE / "moto-alone.csv").open() as f:
        measured = {(r["example"], r["version"]) for r in csv.DictReader(f)}
    examples = {(p.parent.name, "good") for p in HERE.glob("0*/main.tf")}
    assert measured == examples | {(m.parent.parent.name, m.stem) for m in MISTAKES}


if __name__ == "__main__":
    for p in PAGES:
        if p.read_text() != filled(p):
            p.write_text(filled(p))
            print("written:", name(p))
