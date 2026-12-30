provider "aws" {
  region                      = "us-east-1"
  access_key                  = "fake"
  secret_key                  = "fake"
  s3_use_path_style           = true
  skip_credentials_validation = true
  skip_metadata_api_check     = true
}

variables {
  name = "orders"
  readers = {
    billing = ["paid"]
    search  = ["paid", "changed"]
  }
}

run "created" {}

run "messages_arrive_in_the_right_queue" {
  module {
    source = "./tests/probe"
  }

  variables {
    step = "send_and_read"
    with = merge({ topic = run.created.topic }, run.created.queues)
  }

  assert {
    condition     = output.found == tomap({ billing = "paid", search = "changed,paid" })
    error_message = "Billing needs paid orders, search needs everything."
  }
}
