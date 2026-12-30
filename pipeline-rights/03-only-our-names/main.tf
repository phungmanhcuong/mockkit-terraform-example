# The logs of a shop: what the program says, and who did what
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
  name              = "${var.name}-app"
  retention_in_days = 7
}

resource "aws_cloudwatch_log_group" "audit" {
  name              = "${var.name}-audit"
  retention_in_days = 365
}
