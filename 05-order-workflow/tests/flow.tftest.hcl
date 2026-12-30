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
}

run "created" {}

run "two_orders_for_the_last_lamp" {
  module {
    source = "./tests/probe"
  }

  variables {
    step = "order_twice"
    with = { workflow = run.created.workflow, stock = run.created.stock }
  }

  assert {
    condition     = output.found.first == "SUCCEEDED"
    error_message = "The first order must work: ${output.found.first}"
  }

  assert {
    condition     = output.found.second == "FAILED SoldOut"
    error_message = "The second order must be refused as sold out: ${output.found.second}"
  }

  assert {
    condition     = output.found.left == "0"
    error_message = "Nothing may be left, and never less than nothing: ${output.found.left}"
  }
}
