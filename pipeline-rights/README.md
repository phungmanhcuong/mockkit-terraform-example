# May my pipeline do this?

A module is right, the plan is green, and `terraform apply` still fails in CI: the role of the runner lacks a right. These 13
examples show the usual reasons, and how a test finds them without an AWS account.

```mermaid
flowchart LR
  P[/"runner-policy.json"/] --> K{{"the mock"}}
  T["terraform test"] -->|"create, change, delete"| K
  K -->|"all allowed"| OK(["pass"])
  K -->|"one right is missing"| NO(["fail: names the action<br>and the resource"])
```

```bash
cd pipeline-rights/01-hand-over-a-role
uv run mockkit-terraform test --runner-policy runner-policy.json
```

## The examples

| Example | What goes wrong | Mistakes |
|---|---|---|
| [01 hand over a role](01-hand-over-a-role/README.md) | `iam:PassRole` is missing, or for another service | 3 |
| [02 forgotten reads](02-forgotten-reads/README.md) | One read, or the right to delete, is missing | 3 |
| [03 only our names](03-only-our-names/README.md) | A name, a region or a list is outside of the policy | 3 |
| [04 tags are required](04-tags-are-required/README.md) | The module forgets the tag that the company demands | 3 |
| [05 one region](05-one-region/README.md) | Something is made elsewhere; the rule also stops IAM | 2 |
| [06 roles with a limit](06-roles-with-a-limit/README.md) | A role without the limit, or with too much power | 2 |
| [07 the next release](07-the-next-release/README.md) | The change needs a right that creating did not need | 2 |
| [08 a rule above](08-a-rule-above/README.md) | The policy says yes, the rule above says no | 2 |
| [09 a network](09-a-network/README.md) | Tags, lists, and a subnet that needs two rights | 3 |
| [10 an own key](10-an-own-key/README.md) | The name of a key needs the right on the key too | 2 |
| [11 two services, two roles](11-two-services-two-roles/README.md) | Only one role, or only one service, is on the list | 2 |
| [12 containers](12-containers/README.md) | A second role, and a read that cannot be limited | 2 |
| [13 not sure](13-not-sure/README.md) | A condition that the mock cannot know | 1 |

Each policy is the smallest one that works: a test checks that every action in it is used.

## Which rights does my module need?

[`needed.py`](needed.py) runs the test of a module as a pipeline that may do everything, and prints a policy with exactly what
was asked for:

```bash
uv run python pipeline-rights/needed.py pipeline-rights/01-hand-over-a-role
```

It is a good start, not the final policy. Replace single names by a pattern such as `shop-*`, IDs by `*`, and add conditions,
for example to `iam:PassRole`. It only knows what the test does: a change that is not tested is missing.

## In your own pipeline

| Step | How |
|---|---|
| 1. Get the policy of the runner | `aws iam get-role-policy --role-name my-runner --policy-name main > runner-policy.json`, once, by somebody who may read IAM |
| 2. Test with it in each merge request | [`gitlab-ci.yml`](gitlab-ci.yml), job `pipeline-rights`. No AWS login |
| 3. Before the real apply, ask AWS whether the role is still like the file | The same file, job `role-is-like-the-file`, with [`ask_aws.py`](ask_aws.py) |

The CI file was not run in GitLab. What it starts is tested here, except the download of Terraform and the login to AWS.

> [!IMPORTANT]
> These modules were not deployed on real AWS. But AWS's policy simulator was asked about all 344 requests of the good versions and
> the mistakes, on 30 December 2026: it decided the same for 339, and the mock was *not sure* about the other 5
> ([13](13-not-sure/README.md)). What the mock checks, and what it cannot know, stands in its
> [guide](https://github.com/phungmanhcuong/mockkit-terraform/blob/main/docs/pipeline-rights.md).
