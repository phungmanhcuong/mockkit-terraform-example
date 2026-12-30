# The logs of a program. The pipeline may only change what carries the tag of its team.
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

resource "aws_cloudwatch_log_group" "app" {
  name              = var.name
  retention_in_days = 7
  tags              = { team = "shop" }
}
