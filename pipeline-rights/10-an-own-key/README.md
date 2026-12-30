# 10 An own key

A key gets a name (an alias). That is one request about two things, so the policy has to allow both.

<!-- file: pipeline-rights/10-an-own-key/runner-policy.json -->
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "kms:CreateKey",
        "kms:ListAliases"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "kms:DescribeKey",
        "kms:EnableKeyRotation",
        "kms:GetKeyPolicy",
        "kms:GetKeyRotationStatus",
        "kms:ListResourceTags",
        "kms:ScheduleKeyDeletion"
      ],
      "Resource": "arn:aws:kms:us-east-1:111122223333:key/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "kms:CreateAlias",
        "kms:DeleteAlias"
      ],
      "Resource": [
        "arn:aws:kms:us-east-1:111122223333:alias/shop-*",
        "arn:aws:kms:us-east-1:111122223333:key/*"
      ]
    }
  ]
}
```

## Good to know

- The policy of the key trusts the account. Then the policies of the roles decide.
- `kms:CreateKey` needs `"Resource": "*"`: the key does not exist yet.

## The mistakes

| Mistake | The report says |
|---|---|
| [A name for a key needs the right on the name and on the key](mistakes/1-only-the-name.patch) | `refused: kms:CreateAlias on arn:aws:kms:us-east-1:111122223333:key/` |
| [Terraform wants to see whether the key is renewed](mistakes/2-may-not-look.patch) | `refused: kms:GetKeyRotationStatus on arn:aws:kms:us-east-1:111122223333:key/` |

## Try it

```bash
cd pipeline-rights/10-an-own-key
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-only-the-name.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-only-the-name.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
