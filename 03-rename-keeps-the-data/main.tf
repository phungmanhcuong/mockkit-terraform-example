# Version 2 of the module: the table has a better name in the code. The data must stay.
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

moved {
  from = aws_dynamodb_table.table
  to   = aws_dynamodb_table.orders
}

resource "aws_dynamodb_table" "orders" {
  name         = var.name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }
}

output "table" { value = aws_dynamodb_table.orders.name }
