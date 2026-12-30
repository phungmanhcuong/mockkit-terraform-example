"""Sends one message of each type, and reads what arrived in each queue."""

import json
import sys

import boto3

q = json.load(sys.stdin)
sns, sqs = boto3.client("sns"), boto3.client("sqs")
for kind in ("paid", "changed"):
    sns.publish(
        TopicArn=q["topic"], Message=kind, MessageAttributes={"type": {"DataType": "String", "StringValue": kind}}
    )


def read(url):
    got = []
    while messages := sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=10).get("Messages"):
        got += [m["Body"] for m in messages]
    return ",".join(sorted(got)) or "nothing"


print(json.dumps({name: read(url) for name, url in q.items() if name != "topic"}))
