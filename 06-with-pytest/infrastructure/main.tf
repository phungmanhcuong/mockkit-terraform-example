# What the program app.py needs: a bucket, and a parameter that names it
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

resource "aws_s3_bucket" "reports" {
  bucket = "${var.name}-reports"
}

resource "aws_ssm_parameter" "bucket" {
  name  = "/${var.name}/reports-bucket"
  type  = "String"
  value = aws_s3_bucket.reports.id
}

output "parameter" { value = aws_ssm_parameter.bucket.name }
