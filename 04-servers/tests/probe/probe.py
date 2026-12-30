"""Looks at the servers of a group. With 'kill' one of them ends first."""

import json
import sys

import boto3

step, q = sys.argv[1], json.load(sys.stdin)
scaling, ec2 = boto3.client("autoscaling"), boto3.client("ec2")


def servers():
    group = scaling.describe_auto_scaling_groups(AutoScalingGroupNames=[q["group"]])["AutoScalingGroups"][0]
    return [i for i in group["Instances"] if i["LifecycleState"] == "InService"]


if step == "kill":
    scaling.terminate_instance_in_auto_scaling_group(
        InstanceId=servers()[0]["InstanceId"], ShouldDecrementDesiredCapacity=False
    )
now = servers()
disks = set()
for r in ec2.describe_instances(InstanceIds=[i["InstanceId"] for i in now])["Reservations"]:
    for i in r["Instances"]:
        ids = [d["Ebs"]["VolumeId"] for d in i["BlockDeviceMappings"]]
        kinds = ["encrypted" if v["Encrypted"] else "readable" for v in ec2.describe_volumes(VolumeIds=ids)["Volumes"]]
        disks.add(", ".join(f"{kinds.count(k)} {k}" for k in sorted(set(kinds))))
zones = {i["AvailabilityZone"] for i in now}
print(json.dumps({"servers": f"{len(now)} in {len(zones)} zones", "disks": " / ".join(sorted(disks))}))
