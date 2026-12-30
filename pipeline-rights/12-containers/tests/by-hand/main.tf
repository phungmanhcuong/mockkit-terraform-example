# What an administrator makes before the pipeline runs
resource "aws_iam_role" "start" {
  name = "shop-start"

  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "ecs-tasks.amazonaws.com" } }]
  })
}

resource "aws_iam_role" "app" {
  name = "shop-app"

  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "ecs-tasks.amazonaws.com" } }]
  })
}

output "roles" {
  value = {
    start = aws_iam_role.start.arn
    app   = aws_iam_role.app.arn
  }
}
