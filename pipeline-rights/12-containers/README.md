# 12 Containers

A task on ECS has two roles: one starts the container, the other one belongs to the program. And some requests of ECS cannot be limited to names.

<!-- file: pipeline-rights/12-containers/runner-policy.json -->
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ecs:CreateCluster",
        "ecs:DeleteCluster",
        "ecs:DescribeClusters"
      ],
      "Resource": "arn:aws:ecs:us-east-1:111122223333:cluster/shop-*"
    },
    {
      "Effect": "Allow",
      "Action": "ecs:RegisterTaskDefinition",
      "Resource": "arn:aws:ecs:us-east-1:111122223333:task-definition/shop-*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "ecs:DeregisterTaskDefinition",
        "ecs:DescribeTaskDefinition"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": "iam:PassRole",
      "Resource": [
        "arn:aws:iam::111122223333:role/shop-start",
        "arn:aws:iam::111122223333:role/shop-app"
      ],
      "Condition": {
        "StringEquals": {
          "iam:PassedToService": "ecs-tasks.amazonaws.com"
        }
      }
    }
  ]
}
```

## Good to know

- Both roles go to `ecs-tasks.amazonaws.com`.
- Which requests cannot be limited stands in the [list of AWS](https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonelasticcontainerservice.html). The mock knows it.

## The mistakes

| Mistake | The report says |
|---|---|
| [The role that starts the container is not on the list](mistakes/1-only-one-role.patch) | `refused: iam:PassRole on arn:aws:iam::111122223333:role/shop-start` |
| [AWS cannot limit this read to some names](mistakes/2-needs-a-star.patch) | `refused: ecs:DescribeTaskDefinition on *` |

## Try it

```bash
cd pipeline-rights/12-containers
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-only-one-role.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-only-one-role.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
