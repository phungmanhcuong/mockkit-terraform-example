provider "aws" {
  region                      = "us-east-1"
  access_key                  = "fake"
  secret_key                  = "fake"
  s3_use_path_style           = true
  skip_credentials_validation = true
  skip_metadata_api_check     = true
}

variables {
  name = "shop-files"
}

run "created" {}

run "a_file_can_be_stored_and_read" {
  module {
    source = "./tests/probe"
  }

  variables {
    step = "store_and_read"
    with = { bucket = run.created.bucket, key = run.created.key }
  }

  assert {
    condition     = output.found.file == "hello"
    error_message = "A file must come back as it was stored, not: ${output.found.file}"
  }

  assert {
    condition     = output.found.key == "our key"
    error_message = "The file must be encrypted with our key."
  }
}
