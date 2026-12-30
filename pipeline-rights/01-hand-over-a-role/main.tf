# A Lambda function. Its role is made by hand, before Terraform: the pipeline only hands it over.
terraform {
  required_version = ">= 1.11"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.7"
    }
  }
}

variable "name" { type = string }
variable "role_arn" { type = string }

data "archive_file" "code" {
  type        = "zip"
  output_path = "${path.module}/code.zip"

  source {
    filename = "app.py"
    content  = "def handler(event, context):\n    return 1\n"
  }
}

resource "aws_lambda_function" "app" {
  function_name    = var.name
  role             = var.role_arn
  runtime          = "python3.13"
  handler          = "app.handler"
  filename         = data.archive_file.code.output_path
  source_code_hash = data.archive_file.code.output_base64sha256
}
