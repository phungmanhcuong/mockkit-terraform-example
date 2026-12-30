# mockkit-terraform by example

[![tests](https://github.com/phungmanhcuong/mockkit-terraform-example/actions/workflows/tests.yml/badge.svg)](https://github.com/phungmanhcuong/mockkit-terraform-example/actions/workflows/tests.yml)

Six small Terraform modules, tested on an AWS on your computer: [mockkit-terraform](https://github.com/phungmanhcuong/mockkit-terraform). No AWS account, no cost. Each test **uses** what Terraform made: it sends a message, stores a file, ends a server.

```mermaid
flowchart LR
    m["Your module"] --> c["run: create it"] --> p["run: use it<br/>(probe.py)"] --> a{"Is the result<br/>what we want?"}
    a -->|yes| ok(["pass"])
    a -->|no| no(["fail"])
```

## Start

Needs [uv](https://docs.astral.sh/uv/), Terraform 1.11 or later, and Linux or macOS.

```bash
uv sync
./setup.sh                                          # downloads the AWS provider once
cd 01-topic-and-queues
uv run mockkit-terraform test --fast                # one example
cd .. && uv run pytest -n 4                         # everything, 2 to 3 minutes
```

## The examples

| Example | The test asks | Mistakes to try |
|---|---|---|
| [01 topic and queues](01-topic-and-queues) | Does each queue get the right messages? | the filter looks elsewhere; **the queue allows another topic** |
| [02 bucket with own key](02-bucket-with-own-key) | Can a file be stored and read? | **S3 may not use the key**; the key of AWS is used |
| [03 rename keeps the data](03-rename-keeps-the-data) | Is the order still there after the upgrade? | **no `moved` block**; the key column is renamed |
| [04 servers](04-servers) | Do two servers run, and is a dead one replaced? | **the size has another processor**; an extra disk |
| [05 order workflow](05-order-workflow) | What happens to the second order for the last lamp? | **a misspelled error name**; **the role may only read** |
| [06 with pytest](06-with-pytest) | Does the real program work with what Terraform made? | |

**Bold:** moto alone, without mockkit-terraform, does not find this mistake (measured on 30 December 2026). It lets two of them pass. It gets stuck when a table is renamed. And it cannot run the good versions of 04 and 05 at all.

## Try a mistake

```bash
cd 02-bucket-with-own-key
patch main.tf mistakes/1-s3-may-not-use-the-key.patch
uv run mockkit-terraform test --fast                # fails: ... not authorized to perform: kms:GenerateDataKey
patch -R main.tf mistakes/1-s3-may-not-use-the-key.patch
```

This one is real: a module passed all checks without AWS, and then nobody could store a file.

## How an example is built

```
01-topic-and-queues/
  main.tf                 the module
  tests/flow.tftest.hcl   provider block for the mock, and the steps
  tests/probe/probe.py    uses the module, and prints what it found
  mistakes/*.patch        what goes wrong, and the words that the test must say
```

- **`provider "aws"`** in the test file sends everything to the mock. Your module stays as it is.
- **The probe** gets its names from the outputs of the module. So a wrong output is found too.
- **The assert** compares the complete result, such as `changed,paid`. So it also finds what is there too much.
- [`test_examples.py`](test_examples.py) checks that every example passes, and that every mistake is found **for the right reason**.

What the mock cannot do, such as checking the rights of your pipeline: [limits](https://github.com/phungmanhcuong/mockkit-terraform/blob/main/docs/limits.md).
