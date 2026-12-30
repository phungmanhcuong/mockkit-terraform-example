# 13 Not sure

The policy asks for the tag of a log group that exists. The mock does not look up such tags, and it does not guess: the request passes, and the report says so.

<!-- file: pipeline-rights/13-not-sure/runner-policy.json -->
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:TagResource"
      ],
      "Resource": "arn:aws:logs:us-east-1:111122223333:log-group:shop-*",
      "Condition": {
        "StringEquals": {
          "aws:RequestTag/team": "shop"
        }
      }
    },
    {
      "Effect": "Allow",
      "Action": "logs:DescribeLogGroups",
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:DeleteLogGroup",
        "logs:ListTagsForResource",
        "logs:PutRetentionPolicy"
      ],
      "Resource": "arn:aws:logs:us-east-1:111122223333:log-group:shop-*",
      "Condition": {
        "StringEquals": {
          "aws:ResourceTag/team": "shop"
        }
      }
    }
  ]
}
```

The end of the report:

```text
Rights of the pipeline: 3 actions allowed, 0 refused.
  not sure, please check: logs:DeleteLogGroup on arn:aws:logs:us-east-1:111122223333:log-group:shop-orders
  not sure, please check: logs:ListTagsForResource on arn:aws:logs:us-east-1:111122223333:log-group:shop-orders
  not sure, please check: logs:PutRetentionPolicy on arn:aws:logs:us-east-1:111122223333:log-group:shop-orders
```

## Good to know

- Read the lines with `not sure`: here they are the ones to check on AWS.
- What is missing for sure is still refused.

## The mistakes

| Mistake | The report says |
|---|---|
| [No statement allows it, whatever the tags are](mistakes/1-missing-for-sure.patch) | `refused: logs:ListTagsForResource on arn:aws:logs:us-east-1:111122223333:log-group:shop-orders` |

## Try it

```bash
cd pipeline-rights/13-not-sure
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-missing-for-sure.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-missing-for-sure.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
