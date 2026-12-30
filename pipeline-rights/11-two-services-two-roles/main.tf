# A workflow that starts every night. Two services work with a role: Step Functions, and EventBridge, which starts it.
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

variable "roles" {
  description = "Roles made by hand: one for the workflow, one for its clock"
  type        = object({ workflow = string, clock = string })
}

resource "aws_sfn_state_machine" "clean" {
  name       = var.name
  role_arn   = var.roles.workflow
  definition = jsonencode({ StartAt = "Done", States = { Done = { Type = "Succeed" } } })
}

resource "aws_cloudwatch_event_rule" "night" {
  name                = var.name
  schedule_expression = "cron(0 2 * * ? *)"
}

resource "aws_cloudwatch_event_target" "clean" {
  rule     = aws_cloudwatch_event_rule.night.name
  arn      = aws_sfn_state_machine.clean.arn
  role_arn = var.roles.clock
}
