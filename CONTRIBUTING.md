# Contributing

## Set up

You need [uv](https://docs.astral.sh/uv/), git and Terraform 1.11 or later. No AWS account: every test runs offline, after
`setup.sh` has downloaded the AWS provider.

```bash
git clone https://github.com/phungmanhcuong/mockkit-terraform-example && cd mockkit-terraform-example
uv sync
./setup.sh
```

## Check your change

```bash
uv run pytest -n 4
uv run ruff check . && uv run ruff format --check . && terraform fmt -check -recursive
```

## Rules

- **An example shows one risk.** Say which in the first lines of its page.
- **Test the outcome:** what arrived, what is stored, what runs. Not what stands in the module.
- **Every example has mistakes.** A patch begins with two lines: what is wrong, and `# expect:` with the words that the test must say.
- **The names come from outputs,** never written by hand.
- **In `pipeline-rights`, the policy is the smallest one that works,** and a mistake may change the policy or the module.
- **An example is complete in its folder:** `main.tf`, `tests`, `mistakes`, `README.md`, and a row in the [README](README.md).

## Docs

Code blocks with a comment above them, and the table about moto, are taken from the files. After a change, run
`uv run python test_docs.py`. After a change of a module or a mistake, run `uv run python moto_alone.py` first.
