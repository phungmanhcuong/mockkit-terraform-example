# What an administrator makes before the pipeline runs
resource "aws_iam_role" "workflow" {
  name = "shop-workflow"

  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "states.amazonaws.com" } }]
  })
}

resource "aws_iam_role" "clock" {
  name = "shop-clock"

  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "events.amazonaws.com" } }]
  })
}

output "roles" {
  value = {
    workflow = aws_iam_role.workflow.arn
    clock    = aws_iam_role.clock.arn
  }
}
