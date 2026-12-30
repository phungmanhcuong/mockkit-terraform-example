# 06 Your Python program on what Terraform made

Terraform makes a bucket, and a parameter that names it. The program finds the bucket through the parameter. Each part can be
right alone, and the two still not fit together: that is what this test looks at.

```mermaid
flowchart LR
  T["aws_mock.apply()"] -->|creates| S[(S3 bucket)] & P[SSM parameter]
  A["app.py"] -->|"which bucket?"| P
  A -->|"stores the report"| S
  X[test] -->|"is it there?"| S
```

## The program

<!-- file: 06-with-pytest/app.py -->
```python
"""A small program: saves a report in the bucket that the parameter names."""

import boto3


def save_report(parameter: str, day: str, text: str) -> str:
    bucket = boto3.client("ssm").get_parameter(Name=parameter)["Parameter"]["Value"]
    boto3.client("s3").put_object(Bucket=bucket, Key=f"{day}.txt", Body=text.encode())
    return f"s3://{bucket}/{day}.txt"
```

## The test

The fixture `program` applies the [infrastructure](infrastructure/main.tf) and points the program to the mock:

<!-- function: 06-with-pytest/test_app.py::program -->
```python
@pytest.fixture
def program(aws_mock, tmp_path, monkeypatch):
    """The program app.py sees only the mock."""
    folder = shutil.copytree(HERE / "infrastructure", tmp_path / "infrastructure")
    for name in ("AWS_ENDPOINT_URL", "AWS_REGION", "AWS_DEFAULT_REGION", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        monkeypatch.setenv(name, aws_mock.env[name])
    return aws_mock.apply(folder, name="shop")
```

The test calls the real program, and then looks into the bucket:

<!-- function: 06-with-pytest/test_app.py::test_the_report_is_in_the_bucket -->
```python
def test_the_report_is_in_the_bucket(aws_mock, program):
    assert app.save_report(program["parameter"], "2027-01-01", "3 orders") == "s3://shop-reports/2027-01-01.txt"
    stored = aws_mock.client("s3").get_object(Bucket="shop-reports", Key="2027-01-01.txt")
    assert stored["Body"].read() == b"3 orders"
```

[`mock_override.tf`](infrastructure/mock_override.tf) holds the provider block for the mock. Terraform reads `*_override.tf` files
last. Do not deploy it with the module.

## Try it

```bash
uv run pytest 06-with-pytest
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../README.md#your-first-test).
