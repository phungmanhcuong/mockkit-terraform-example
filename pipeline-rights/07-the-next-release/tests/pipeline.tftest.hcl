# The pipeline: checked against runner-policy.json
provider "aws" {
  region                      = "us-east-1"
  access_key                  = "fake"
  secret_key                  = "fake"
  s3_use_path_style           = true
  skip_credentials_validation = true
  skip_metadata_api_check     = true
}

variables {
  name = "shop-sessions"
}

run "the_first_release" {
  variables {
    next = false
  }
}

run "the_next_release" {
  variables {
    next = true
  }
}
