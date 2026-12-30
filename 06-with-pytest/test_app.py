"""Terraform makes the infrastructure, and then the real program uses it."""

import shutil
from pathlib import Path

import app
import pytest

HERE = Path(__file__).parent


@pytest.fixture
def program(aws_mock, tmp_path, monkeypatch):
    """The program app.py sees only the mock."""
    folder = shutil.copytree(HERE / "infrastructure", tmp_path / "infrastructure")
    for name in ("AWS_ENDPOINT_URL", "AWS_REGION", "AWS_DEFAULT_REGION", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        monkeypatch.setenv(name, aws_mock.env[name])
    return aws_mock.apply(folder, name="shop")


def test_the_report_is_in_the_bucket(aws_mock, program):
    assert app.save_report(program["parameter"], "2027-01-01", "3 orders") == "s3://shop-reports/2027-01-01.txt"
    stored = aws_mock.client("s3").get_object(Bucket="shop-reports", Key="2027-01-01.txt")
    assert stored["Body"].read() == b"3 orders"


def test_an_unknown_parameter_is_an_error(aws_mock, program):
    with pytest.raises(Exception, match="ParameterNotFound"):
        app.save_report("/shop/other", "2027-01-01", "3 orders")
