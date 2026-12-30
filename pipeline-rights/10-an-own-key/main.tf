# A key with a name, renewed by AWS each year. Its policy trusts the account, so the policies of roles decide.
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

resource "aws_kms_key" "files" {
  description         = var.name
  enable_key_rotation = true
}

resource "aws_kms_alias" "files" {
  name          = "alias/${var.name}"
  target_key_id = aws_kms_key.files.key_id
}
