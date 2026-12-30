# 02 Forgotten reads

Terraform reads back everything that it made. For one private bucket the pipeline needs 15 rights only to read, also for settings that the module never mentions, such as logging. Without one of these rights the bucket exists, and the pipeline is red.

<!-- file: pipeline-rights/02-forgotten-reads/runner-policy.json -->
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:CreateBucket",
        "s3:DeleteBucket",
        "s3:GetAccelerateConfiguration",
        "s3:GetBucketAcl",
        "s3:GetBucketCORS",
        "s3:GetBucketLogging",
        "s3:GetBucketObjectLockConfiguration",
        "s3:GetBucketPolicy",
        "s3:GetBucketPublicAccessBlock",
        "s3:GetBucketRequestPayment",
        "s3:GetBucketVersioning",
        "s3:GetBucketWebsite",
        "s3:GetEncryptionConfiguration",
        "s3:GetLifecycleConfiguration",
        "s3:GetReplicationConfiguration",
        "s3:ListBucket",
        "s3:ListTagsForResource",
        "s3:PutBucketPublicAccessBlock",
        "s3:PutBucketVersioning"
      ],
      "Resource": "arn:aws:s3:::shop-*"
    }
  ]
}
```

## Good to know

- `arn:aws:s3:::shop-*` is the bucket. `arn:aws:s3:::shop-*/*` are the files in it. This module needs only the first.
- The third mistake shows up at the very end. With `--fast` nothing is deleted, and nobody would see it.

## The mistakes

| Mistake | The report says |
|---|---|
| [The policy names the files in the bucket, not the bucket](mistakes/1-only-the-files.patch) | `refused: s3:CreateBucket on arn:aws:s3:::shop-files` |
| [Terraform reads a setting that the module does not even mention](mistakes/2-one-read-is-missing.patch) | `refused: s3:GetEncryptionConfiguration on arn:aws:s3:::shop-files` |
| [Creating works, removing does not](mistakes/3-may-not-delete.patch) | `refused: s3:DeleteBucket on arn:aws:s3:::shop-files` |

## Try it

```bash
cd pipeline-rights/02-forgotten-reads
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -i mistakes/1-only-the-files.patch        # now it must fail
uv run mockkit-terraform test --runner-policy runner-policy.json
patch -p0 -R -i mistakes/1-only-the-files.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../../README.md#your-first-test).
