# 02 A bucket with its own key

A bucket whose files are encrypted with an own KMS key. The policy of the key says who may use it, and it is easy to lock everybody out.

```mermaid
flowchart LR
  P[probe] -->|"PutObject, GetObject"| S[(S3 bucket)]
  S -->|"kms:GenerateDataKey, kms:Decrypt"| K{{own KMS key}}
  K -.->|"its policy decides"| S
```

## What the test does

The probe stores a file, reads it again, and looks which key was used:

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

The steps of the probe are in [`probe.py`](tests/probe/probe.py).

## The mistakes

| Mistake | What happens on AWS | The test says |
|---|---|---|
| [The key asks for the name of the app, S3 sends the name of the bucket](mistakes/1-s3-may-not-use-the-key.patch) | The bucket is created, and nobody can store a file | `kms:GenerateDataKey` |
| [The bucket forgets our key](mistakes/2-key-of-aws.patch) | Files are stored with a key of AWS | `encrypted with our key` |

## Try it

```bash
cd 02-bucket-with-own-key
uv run mockkit-terraform test --fast
patch main.tf mistakes/1-s3-may-not-use-the-key.patch        # now it must fail
uv run mockkit-terraform test --fast
patch -R main.tf mistakes/1-s3-may-not-use-the-key.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../README.md#your-first-test).
