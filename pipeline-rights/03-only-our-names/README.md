# 03 Only our names

The pipeline may only touch what begins with `shop-`. That keeps teams apart, until somebody turns a name around.

<!-- file: pipeline-rights/03-only-our-names/runner-policy.json -->
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:DeleteLogGroup",
        "logs:ListTagsForResource",
        "logs:PutRetentionPolicy"
      ],
      "Resource": "arn:aws:logs:us-east-1:111122223333:log-group:shop-*"
    },
    {
      "Effect": "Allow",
      "Action": "logs:DescribeLogGroups",
      "Resource": "*"
    }
  ]
}
```

## Good to know

- The plan is fine with every name: only creating shows the mistake.
- A list (`logs:DescribeLogGroups`) is not about one name. It needs `"Resource": "*"`.

## The mistakes

| Mistake | The report says |
|---|---|
| [The module turns the name around: it no longer begins with shop-](mistakes/1-another-name.patch) | `refused: logs:CreateLogGroup on arn:aws:logs:us-east-1:111122223333:log-group:audit-shop-orders` |
| [The policy is for Ireland, the module runs in Virginia](mistakes/2-another-region.patch) | `refused: logs:CreateLogGroup on arn:aws:logs:us-east-1:111122223333:log-group:shop-orders-a` |
| [A list is about everything, so a policy with names does not allow it](mistakes/3-a-list-needs-a-star.patch) | `refused: logs:DescribeLogGroups on *` |

## Try it

```bash
cd pipeline-rights/03-only-our-names
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-another-name.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-another-name.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
