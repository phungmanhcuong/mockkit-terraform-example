# 08 A rule above

The policy of the pipeline is right, and AWS still says no: a permissions boundary, or a rule of the organization, stands above it. Both must allow it.

<!-- file: pipeline-rights/08-a-rule-above/runner-boundary.json -->
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:*",
        "s3:*",
        "sns:*"
      ],
      "Resource": "*"
    }
  ]
}
```

## Good to know

- The rule stands in `runner-boundary.json`, and goes in with `--runner-boundary`.
- The refusal says `because no permissions boundary allows`, so you know whom to ask.

## The mistakes

| Mistake | The report says |
|---|---|
| [The company has not approved SNS](mistakes/1-service-not-approved.patch) | `refused: sns:CreateTopic on arn:aws:sns:us-east-1:111122223333:shop-orders` |
| [The company forbids to delete tables](mistakes/2-nobody-deletes-tables.patch) | `refused: dynamodb:DeleteTable on arn:aws:dynamodb:us-east-1:111122223333:table/shop-orders` |

## Try it

```bash
cd pipeline-rights/08-a-rule-above
uv run mockkit-terraform test --runner-policy runner-policy.json --runner-boundary runner-boundary.json
patch -p0 -i mistakes/1-service-not-approved.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json --runner-boundary runner-boundary.json
patch -p0 -R -i mistakes/1-service-not-approved.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
