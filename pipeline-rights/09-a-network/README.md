# 09 A network

EC2 has rules of its own: a subnet needs the right on the subnet **and** on its network, a name is a tag, and lists cannot be limited.

## Good to know

- New things have no ID yet, so the policy says `subnet/*`.
- The policy is long: [`runner-policy.json`](runner-policy.json).

## The mistakes

| Mistake | The report says |
|---|---|
| [A name in the console is a tag, and tags need their own right](mistakes/1-may-not-set-tags.patch) | `refused: ec2:CreateTags on arn:aws:ec2:us-east-1:111122223333:vpc/*` |
| [A subnet is made in a network: both need the right](mistakes/2-a-subnet-needs-two.patch) | `refused: ec2:CreateSubnet on arn:aws:ec2:us-east-1:111122223333:vpc/vpc-` |
| [EC2 cannot limit a list to some networks](mistakes/3-lists-need-a-star.patch) | `refused: ec2:DescribeVpcs on *` |

## Try it

```bash
cd pipeline-rights/09-a-network
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-may-not-set-tags.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-may-not-set-tags.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
