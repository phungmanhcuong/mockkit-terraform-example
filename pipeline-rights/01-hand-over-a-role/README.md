# 01 Hand over a role

A Lambda function works with a role that somebody made by hand. The pipeline does not create the role, but it needs a right of its own to **hand it over**: `iam:PassRole`. It is the most forgotten one, because no line of the module mentions it.

<!-- file: pipeline-rights/01-hand-over-a-role/runner-policy.json -->
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "lambda:CreateFunction",
        "lambda:DeleteFunction",
        "lambda:GetFunction",
        "lambda:GetFunctionCodeSigningConfig",
        "lambda:ListVersionsByFunction"
      ],
      "Resource": "arn:aws:lambda:us-east-1:111122223333:function:shop-*"
    },
    {
      "Effect": "Allow",
      "Action": "iam:PassRole",
      "Resource": "arn:aws:iam::111122223333:role/shop-app",
      "Condition": {
        "StringEquals": {
          "iam:PassedToService": "lambda.amazonaws.com"
        }
      }
    }
  ]
}
```

## Good to know

- The provider with the key `admin` makes the role. It is not checked, because the pipeline does not do this.
- `iam:PassedToService` limits to which service the role may go. The mock knows this condition.

## The mistakes

| Mistake | The report says |
|---|---|
| [The right to hand over the role is missing](mistakes/1-may-not-hand-it-over.patch) | `refused: iam:PassRole on arn:aws:iam::111122223333:role/shop-app` |
| [The role may be handed to servers, not to Lambda](mistakes/2-for-another-service.patch) | `refused: iam:PassRole on arn:aws:iam::111122223333:role/shop-app` |
| [The function is created, but Terraform may not read it completely](mistakes/3-a-forgotten-read.patch) | `refused: lambda:GetFunctionCodeSigningConfig on arn:aws:lambda:us-east-1:111122223333:function:shop-orders` |

## Try it

```bash
cd pipeline-rights/01-hand-over-a-role
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-may-not-hand-it-over.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-may-not-hand-it-over.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
