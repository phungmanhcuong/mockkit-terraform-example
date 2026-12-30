"""Stores a file and reads it again, as a program would."""

import json
import sys

import boto3
from botocore.exceptions import ClientError

q, s3 = json.load(sys.stdin), boto3.client("s3")
try:
    s3.put_object(Bucket=q["bucket"], Key="a.txt", Body=b"hello")
    r = s3.get_object(Bucket=q["bucket"], Key="a.txt")
    found = {"file": r["Body"].read().decode(), "key": "our key" if r.get("SSEKMSKeyId") == q["key"] else "another key"}
except ClientError as e:
    found = {"file": f"{e.response['Error']['Code']}: {e.response['Error']['Message'][:150]}", "key": "none"}
print(json.dumps(found))
