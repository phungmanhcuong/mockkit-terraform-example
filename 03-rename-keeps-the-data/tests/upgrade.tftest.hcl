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

run "version_1_runs" {
  state_key = "shop"

  module {
    source = "./tests/version-1"
  }
}

run "an_order_is_stored" {
  state_key = "write"

  module {
    source = "./tests/probe"
  }

  variables {
    step = "write"
    with = { table = run.version_1_runs.table }
  }
}

# The same state as version 1: this is the upgrade.
run "version_2_is_applied" {
  state_key = "shop"
}

run "the_order_is_still_there" {
  state_key = "read"

  module {
    source = "./tests/probe"
  }

  variables {
    step = "read"
    with = { table = run.version_2_is_applied.table }
  }

  assert {
    condition     = output.found.order == "o-1"
    error_message = "The upgrade lost the order."
  }
}
