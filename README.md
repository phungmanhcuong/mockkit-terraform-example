# mockkit-terraform by example

[![tests](https://github.com/phungmanhcuong/mockkit-terraform-example/actions/workflows/tests.yml/badge.svg)](https://github.com/phungmanhcuong/mockkit-terraform-example/actions/workflows/tests.yml)

Small Terraform modules that show how to use
[mockkit-terraform](https://github.com/phungmanhcuong/mockkit-terraform), an AWS on your computer for `terraform test`. No AWS
account, no cost. Each test **uses** what Terraform made: it sends a message, stores a file, ends a server.

New here? Start with [your first test](#your-first-test), then open [01 topic and queues](01-topic-and-queues/README.md).

```mermaid
flowchart LR
  M["your module"] --> C["run: create it"] --> P["run: use it<br>(probe.py)"] --> A{"is the result<br>what we want?"}
  A -->|yes| OK(["pass"])
  A -->|no| NO(["fail"])
```

## The examples

| Example | The test asks | Mistakes to try |
|---|---|---|
| [01 topic and queues](01-topic-and-queues/README.md) | Does each queue get the right messages? | The filter looks elsewhere; the queue allows another topic |
| [02 bucket with own key](02-bucket-with-own-key/README.md) | Can a file be stored and read? | S3 may not use the key; the key of AWS is used |
| [03 rename keeps the data](03-rename-keeps-the-data/README.md) | Is the order still there after the upgrade? | No `moved` block; the key column is renamed |
| [04 servers](04-servers/README.md) | Do two servers run, and is a dead one replaced? | The size has another processor; an extra disk |
| [05 order workflow](05-order-workflow/README.md) | What happens to the second order for the last lamp? | A misspelled error name; the role may only read |
| [06 with pytest](06-with-pytest/README.md) | Does the real program work with what Terraform made? | |

**May my pipeline do this?** [13 more examples](pipeline-rights/README.md) for the role of a CI runner that lacks a right: a role
that may not be handed over, a forgotten read, a missing tag, a rule of the company. Each with its policy and its mistakes.

## Your first test

Needs [uv](https://docs.astral.sh/uv/), Terraform 1.11 or later, and Linux or macOS.

```bash
uv sync
./setup.sh                                          # downloads the AWS provider once
cd 02-bucket-with-own-key
uv run mockkit-terraform test --fast
```

The test creates the module, and then stores a file in its bucket and reads it again:

<!-- run: 02-bucket-with-own-key/tests/flow.tftest.hcl::a_file_can_be_stored_and_read -->
```hcl
run "a_file_can_be_stored_and_read" {
  module {
    source = "./tests/probe"
  }

  variables {
    step = "store_and_read"
    with = { bucket = run.created.bucket, key = run.created.key }
  }

  assert {
    condition     = output.found.file == "hello"
    error_message = "A file must come back as it was stored, not: ${output.found.file}"
  }

  assert {
    condition     = output.found.key == "our key"
    error_message = "The file must be encrypted with our key."
  }
}
```

**When the module has a mistake**, the test shows what AWS would say. Here the policy of the key does not let S3 use it:

```bash
patch main.tf mistakes/1-s3-may-not-use-the-key.patch
uv run mockkit-terraform test --fast                # fails: ... not authorized to perform: kms:GenerateDataKey
patch -R main.tf mistakes/1-s3-may-not-use-the-key.patch
```

This one is real: a module passed all checks without AWS, and then on AWS nobody could store a file.

## How an example is built

```text
01-topic-and-queues/
├── main.tf                 # the module
├── tests/
│   ├── flow.tftest.hcl     # the provider block for the mock, and the steps
│   └── probe/
│       ├── main.tf         # starts probe.py, and gives back what it found
│       └── probe.py        # uses the module
└── mistakes/*.patch        # what goes wrong, and the words that the test must say
```

| Part | Why it is so |
|---|---|
| `provider "aws"` in the test file | Everything goes to the mock, and your module stays as it is |
| The probe gets its names from the outputs of the module | A wrong output is found too |
| The assert compares the complete result, such as `changed,paid` | It also finds what is there too much |
| `mistakes/` | A test that never failed shows little |

## Would moto alone be enough?

[moto](https://github.com/getmoto/moto) is the simulator inside mockkit-terraform. Without the rules on top, it finds 4 of the
10 mistakes, and one of these only in an example whose good version fails too:

<!-- generated: moto -->
| Example | Good version | Mistake 1 | Mistake 2 |
|---|---|---|---|
| 01 | ✅ passes | ✅ found | ❌ passes |
| 02 | ✅ passes | ❌ passes | ✅ found |
| 03 | ✅ passes | ❌ does not finish | ✅ found |
| 04 | ❌ fails | ❌ fails, does not say why | ✅ found |
| 05 | ❌ does not finish | ❌ does not finish | ❌ does not finish |
<!-- end -->

"Finds" means: the test fails, and says the right words. Measured by [`moto_alone.py`](moto_alone.py), with a limit of
150 seconds for each version.

## Run the checks

```bash
uv run pytest -n 4                                  # every example, every mistake: about 5 minutes
uv run pytest -n 4 -k 01                            # one example
uv run pytest -n 4 test_pipeline_rights.py          # only the rights of a pipeline
uv run pytest test_docs.py                          # only the documents
uv run ruff check . && terraform fmt -check -recursive
```

[`test_examples.py`](test_examples.py) checks that every example passes, and that every mistake is found **for the right reason**.

## One feature at a time

| To see | Read |
|---|---|
| A probe in Python, started by Terraform | [`01-topic-and-queues/tests/probe`](01-topic-and-queues/tests/probe/main.tf) |
| Messages that AWS drops without a word | [01](01-topic-and-queues/README.md) |
| The policy of a key, enforced for S3 | [02](02-bucket-with-own-key/README.md) |
| **An upgrade**: version 1 with data, then version 2 on the same state (`state_key`) | [03](03-rename-keeps-the-data/README.md) |
| A network that must exist first | [`04-servers/tests/network`](04-servers/tests/network/main.tf) |
| Something breaks: a server ends | [04](04-servers/README.md) |
| A workflow that really changes a table | [05](05-order-workflow/README.md) |
| **A missing right of the CI role**, found before AWS says no | [pipeline-rights](pipeline-rights/README.md) |
| Which rights a module needs, written down by a program | [`needed.py`](pipeline-rights/needed.py) |
| **Your Python program on what Terraform made** (`aws_mock`) | [06](06-with-pytest/README.md) |

The examples themselves have not been on real AWS. The mock under them was compared with
[159 recordings of real AWS](https://github.com/phungmanhcuong/mockkit-terraform/blob/main/docs/evidence.md).
What it cannot do:
[limits](https://github.com/phungmanhcuong/mockkit-terraform/blob/main/docs/limits.md).

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md) has the setup and the checks. Security: [SECURITY.md](SECURITY.md).
