# An order takes a piece from the stock. If nothing is left, the order is refused.
terraform {
  required_version = ">= 1.11"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

variable "name" { type = string }

resource "aws_dynamodb_table" "stock" {
  name         = "${var.name}-stock"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }
}

resource "aws_iam_role" "workflow" {
  name = "${var.name}-workflow"

  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "states.amazonaws.com" } }]
  })
}

resource "aws_iam_role_policy" "stock" {
  name = "stock"
  role = aws_iam_role.workflow.id

  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "dynamodb:UpdateItem", Resource = aws_dynamodb_table.stock.arn }]
  })
}

resource "aws_sfn_state_machine" "order" {
  name     = var.name
  role_arn = aws_iam_role.workflow.arn

  definition = jsonencode({
    StartAt        = "TakeOne"
    TimeoutSeconds = 60
    States = {
      TakeOne = {
        Type     = "Task"
        Resource = "arn:aws:states:::dynamodb:updateItem"
        Parameters = {
          TableName                 = aws_dynamodb_table.stock.name
          Key                       = { id = { "S.$" = "$.item" } }
          UpdateExpression          = "SET amount = amount - :one"
          ConditionExpression       = "amount >= :one"
          ExpressionAttributeValues = { ":one" = { N = "1" } }
        }
        Catch = [{ ErrorEquals = ["DynamoDB.ConditionalCheckFailedException"], Next = "SoldOut" }]
        Next  = "Done"
      }
      SoldOut = { Type = "Fail", Error = "SoldOut" }
      Done    = { Type = "Succeed" }
    }
  })

  depends_on = [aws_iam_role_policy.stock]
}

output "workflow" { value = aws_sfn_state_machine.order.arn }
output "stock" { value = aws_dynamodb_table.stock.name }
