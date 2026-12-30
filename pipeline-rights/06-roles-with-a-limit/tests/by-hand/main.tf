# What an administrator makes before the pipeline runs: the limit of all roles, and a policy that programs may use
resource "aws_iam_policy" "limit" {
  name = "company-limit"

  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = ["dynamodb:*", "logs:*", "s3:*"], Resource = "*" }]
  })
}

resource "aws_iam_policy" "logs" {
  name = "company-write-logs"

  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = "*" }]
  })
}

output "limit" { value = aws_iam_policy.limit.arn }
output "logs" { value = aws_iam_policy.logs.arn }
