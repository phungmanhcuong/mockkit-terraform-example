# 06 Roles with a limit

The pipeline may make roles, but it must not make one that can do more than itself. So it may create roles only with the limit of the company, and may add only policies of the company.

<!-- file: pipeline-rights/06-roles-with-a-limit/runner-policy.json -->
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "iam:CreateRole",
      "Resource": "arn:aws:iam::111122223333:role/shop-*",
      "Condition": {
        "StringEquals": {
          "iam:PermissionsBoundary": "arn:aws:iam::111122223333:policy/company-limit"
        }
      }
    },
    {
      "Effect": "Allow",
      "Action": [
        "iam:AttachRolePolicy",
        "iam:DetachRolePolicy"
      ],
      "Resource": "arn:aws:iam::111122223333:role/shop-*",
      "Condition": {
        "ArnLike": {
          "iam:PolicyARN": "arn:aws:iam::111122223333:policy/company-*"
        }
      }
    },
    {
      "Effect": "Allow",
      "Action": [
        "iam:DeleteRole",
        "iam:GetRole",
        "iam:ListAttachedRolePolicies",
        "iam:ListInstanceProfilesForRole",
        "iam:ListRolePolicies"
      ],
      "Resource": "arn:aws:iam::111122223333:role/shop-*"
    }
  ]
}
```

## Good to know

- The limit and the policies are made by hand, with the key `admin`.
- Without these conditions, a pipeline that may create roles is an administrator.

## The mistakes

| Mistake | The report says |
|---|---|
| [The module forgets the limit](mistakes/1-no-limit.patch) | `refused: iam:CreateRole on arn:aws:iam::111122223333:role/shop-app` |
| [The module takes a policy that allows everything](mistakes/2-administrator.patch) | `refused: iam:AttachRolePolicy on arn:aws:iam::111122223333:role/shop-app` |

## Try it

```bash
cd pipeline-rights/06-roles-with-a-limit
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-no-limit.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-no-limit.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
