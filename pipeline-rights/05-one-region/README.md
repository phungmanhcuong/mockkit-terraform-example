# 05 One region

Everything has to stay in Ireland: a `Deny` stops all other regions. But IAM has no regions. AWS counts its requests to `us-east-1`, so such a rule has to leave IAM out.

<!-- file: pipeline-rights/05-one-region/runner-policy.json -->
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:CreateTable",
        "dynamodb:DeleteTable",
        "dynamodb:DescribeContinuousBackups",
        "dynamodb:DescribeTable",
        "dynamodb:DescribeTimeToLive",
        "dynamodb:ListTagsOfResource"
      ],
      "Resource": "arn:aws:dynamodb:*:111122223333:table/shop-*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "iam:CreateRole",
        "iam:DeleteRole",
        "iam:DeleteRolePolicy",
        "iam:GetRole",
        "iam:GetRolePolicy",
        "iam:ListAttachedRolePolicies",
        "iam:ListInstanceProfilesForRole",
        "iam:ListRolePolicies",
        "iam:PutRolePolicy"
      ],
      "Resource": "arn:aws:iam::111122223333:role/shop-*"
    },
    {
      "Effect": "Deny",
      "NotAction": [
        "iam:*",
        "sts:*"
      ],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "aws:RequestedRegion": "eu-west-1"
        }
      }
    }
  ]
}
```

## Good to know

- `NotAction` with `iam:*` and `sts:*` is what leaves them out.
- A `Deny` wins over every `Allow`, so the refusal says `with an explicit deny`.

## The mistakes

| Mistake | The report says |
|---|---|
| [The table is made in another region](mistakes/1-table-elsewhere.patch) | `refused: dynamodb:CreateTable on arn:aws:dynamodb:us-east-1:111122223333:table/shop-orders` |
| [IAM has no regions: its requests go to Virginia, and the rule forbids them](mistakes/2-iam-forgotten.patch) | `refused: iam:CreateRole on arn:aws:iam::111122223333:role/shop-orders-reader` |

## Try it

```bash
cd pipeline-rights/05-one-region
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-table-elsewhere.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-table-elsewhere.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
