# 11 Two services, two roles

EventBridge starts a workflow every night. The workflow has a role, and its clock has another one. The pipeline hands over both, to two services.

## Good to know

- The right to hand over is checked for each role and each service.
- The roles are made by hand, as in [01](../01-hand-over-a-role/README.md).

## The mistakes

| Mistake | The report says |
|---|---|
| [The role of the clock is not on the list](mistakes/1-only-one-role.patch) | `refused: iam:PassRole on arn:aws:iam::111122223333:role/shop-clock` |
| [Roles may be handed to Step Functions only](mistakes/2-only-one-service.patch) | `refused: iam:PassRole on arn:aws:iam::111122223333:role/shop-clock` |

## Try it

```bash
cd pipeline-rights/11-two-services-two-roles
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-only-one-role.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-only-one-role.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
