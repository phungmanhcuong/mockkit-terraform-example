# 07 The next release

The first release works for months. The next one changes the table, and changing needs other rights than creating. A test that only creates does not see it.

<!-- file: pipeline-rights/07-the-next-release/runner-policy.json -->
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
        "dynamodb:ListTagsOfResource",
        "dynamodb:UpdateContinuousBackups",
        "dynamodb:UpdateTimeToLive"
      ],
      "Resource": "arn:aws:dynamodb:us-east-1:111122223333:table/shop-*"
    }
  ]
}
```

<!-- run: pipeline-rights/07-the-next-release/tests/pipeline.tftest.hcl::the_next_release -->
```hcl
run "the_next_release" {
  variables {
    next = true
  }
}
```

## Good to know

- Two `run` blocks work on the same state: the first release, and then the next one.
- Test the change that you are about to deliver, not only the final state.

## The mistakes

| Mistake | The report says |
|---|---|
| [The next release sets a time to live](mistakes/1-may-not-expire.patch) | `refused: dynamodb:UpdateTimeToLive on arn:aws:dynamodb:us-east-1:111122223333:table/shop-sessions` |
| [The next release switches a backup on](mistakes/2-may-not-back-up.patch) | `refused: dynamodb:UpdateContinuousBackups on arn:aws:dynamodb:us-east-1:111122223333:table/shop-sessions` |

## Try it

```bash
cd pipeline-rights/07-the-next-release
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-may-not-expire.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-may-not-expire.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
