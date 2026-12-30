"""One lamp is in stock, and two people order it."""

import json
import sys
import time

import boto3

q = json.load(sys.stdin)
db, sfn = boto3.client("dynamodb"), boto3.client("stepfunctions")
db.put_item(TableName=q["stock"], Item={"id": {"S": "lamp"}, "amount": {"N": "1"}})


def order():
    run = sfn.start_execution(stateMachineArn=q["workflow"], input='{"item": "lamp"}')["executionArn"]
    while (e := sfn.describe_execution(executionArn=run))["status"] == "RUNNING":
        time.sleep(0.2)
    return f"{e['status']} {e.get('error', '')}".strip()


found = {"first": order(), "second": order()}
found["left"] = db.get_item(TableName=q["stock"], Key={"id": {"S": "lamp"}})["Item"]["amount"]["N"]
print(json.dumps(found))
