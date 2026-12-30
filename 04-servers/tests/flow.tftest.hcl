provider "aws" {
  region                      = "us-east-1"
  access_key                  = "fake"
  secret_key                  = "fake"
  s3_use_path_style           = true
  skip_credentials_validation = true
  skip_metadata_api_check     = true
}

variables {
  name = "shop"
}

run "network" {
  state_key = "network"

  module {
    source = "./tests/network"
  }
}

run "servers" {
  state_key = "servers"

  variables {
    subnets = run.network.subnets
  }
}

run "servers_are_as_wanted" {
  state_key = "look"

  module {
    source = "./tests/probe"
  }

  variables {
    step = "look"
    with = { group = run.servers.group }
  }

  assert {
    condition     = output.found.servers == "2 in 2 zones"
    error_message = "Two servers in two zones must run, not ${output.found.servers}."
  }

  assert {
    condition     = output.found.disks == "1 encrypted"
    error_message = "Every server needs one disk, and it must be encrypted: ${output.found.disks}."
  }
}

run "one_server_dies" {
  state_key = "kill"

  module {
    source = "./tests/probe"
  }

  variables {
    step = "kill"
    with = { group = run.servers.group }
  }

  assert {
    condition     = output.found.servers == "2 in 2 zones"
    error_message = "The group must replace the server."
  }
}
