# 04 Tags are required

The company wants to know who owns what, so the policy allows new topics only with the tag `team`. A module without the tag gets the same refusal as somebody without any rights, and that is hard to guess.

<!-- file: pipeline-rights/04-tags-are-required/runner-policy.json -->
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "sns:CreateTopic",
        "sns:TagResource"
      ],
      "Resource": "arn:aws:sns:us-east-1:111122223333:shop-*",
      "Condition": {
        "StringEquals": {
          "aws:RequestTag/team": "shop"
        }
      }
    },
    {
      "Effect": "Allow",
      "Action": [
        "sns:DeleteTopic",
        "sns:GetTopicAttributes",
        "sns:ListTagsForResource",
        "sns:SetTopicAttributes"
      ],
      "Resource": "arn:aws:sns:us-east-1:111122223333:shop-*"
    }
  ]
}
```

## Good to know

- The message of AWS does not say that the tag is missing. Look for conditions in the policy.
- To set a tag while creating, `sns:TagResource` is needed too.

## The mistakes

| Mistake | The report says |
|---|---|
| [The module forgets the tag](mistakes/1-no-tag.patch) | `refused: sns:CreateTopic on arn:aws:sns:us-east-1:111122223333:shop-orders` |
| [`Shop` is not `shop`](mistakes/2-another-spelling.patch) | `refused: sns:CreateTopic on arn:aws:sns:us-east-1:111122223333:shop-orders` |
| [A tag is demanded, but setting one is not allowed](mistakes/3-may-not-set-tags.patch) | `refused: sns:TagResource on arn:aws:sns:us-east-1:111122223333:shop-orders` |

## Try it

```bash
cd pipeline-rights/04-tags-are-required
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-no-tag.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-no-tag.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
