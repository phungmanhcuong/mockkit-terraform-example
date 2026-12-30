# A table for sessions. The next release removes old sessions by itself, and keeps a backup.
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

variable "next" {
  description = "The next release"
  type        = bool
}

resource "aws_dynamodb_table" "sessions" {
  name         = var.name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  point_in_time_recovery {
    enabled = var.next
  }

  dynamic "ttl" {
    for_each = var.next ? ["until"] : []
    content {
      attribute_name = ttl.value
      enabled        = true
    }
  }
}
