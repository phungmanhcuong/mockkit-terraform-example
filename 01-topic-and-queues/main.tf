# One topic, several queues. Each queue gets only the messages it asked for.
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

variable "readers" {
  description = "Queue, and the types of messages it wants"
  type        = map(list(string))
}

resource "aws_sns_topic" "this" {
  name = var.name
}

resource "aws_sqs_queue" "this" {
  for_each = var.readers
  name     = "${var.name}-${each.key}"
}

resource "aws_sqs_queue_policy" "topic_may_send" {
  for_each  = var.readers
  queue_url = aws_sqs_queue.this[each.key].id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sqs:SendMessage"
      Resource  = aws_sqs_queue.this[each.key].arn
      Principal = { Service = "sns.amazonaws.com" }
      Condition = { ArnEquals = { "aws:SourceArn" = aws_sns_topic.this.arn } }
    }]
  })
}

resource "aws_sns_topic_subscription" "this" {
  for_each             = var.readers
  topic_arn            = aws_sns_topic.this.arn
  protocol             = "sqs"
  endpoint             = aws_sqs_queue.this[each.key].arn
  raw_message_delivery = true
  filter_policy        = jsonencode({ type = each.value })

  depends_on = [aws_sqs_queue_policy.topic_may_send]
}

output "topic" { value = aws_sns_topic.this.arn }
output "queues" { value = { for k, q in aws_sqs_queue.this : k => q.url } }
