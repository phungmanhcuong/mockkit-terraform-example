# A topic. The company wants to know which team owns it.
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

resource "aws_sns_topic" "orders" {
  name = var.name
  tags = { team = "shop" }
}
