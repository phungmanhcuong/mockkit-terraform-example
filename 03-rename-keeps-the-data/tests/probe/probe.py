"""Writes an order, or looks whether it is there."""

import json
import sys

import boto3

step, q = sys.argv[1], json.load(sys.stdin)
db = boto3.client("dynamodb")
if step == "write":
    db.put_item(TableName=q["table"], Item={"id": {"S": "o-1"}})
found = db.get_item(TableName=q["table"], Key={"id": {"S": "o-1"}}).get("Item", {})
print(json.dumps({"order": found.get("id", {}).get("S", "lost")}))
