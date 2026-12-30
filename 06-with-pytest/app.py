"""A small program: saves a report in the bucket that the parameter names."""

import boto3


def save_report(parameter: str, day: str, text: str) -> str:
    bucket = boto3.client("ssm").get_parameter(Name=parameter)["Parameter"]["Value"]
    boto3.client("s3").put_object(Bucket=bucket, Key=f"{day}.txt", Body=text.encode())
    return f"s3://{bucket}/{day}.txt"
