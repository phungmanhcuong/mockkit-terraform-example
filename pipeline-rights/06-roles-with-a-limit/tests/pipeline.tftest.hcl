# The pipeline: checked against runner-policy.json
provider "aws" {
  region                      = "us-east-1"
  access_key                  = "fake"
  secret_key                  = "fake"
  s3_use_path_style           = true
  skip_credentials_validation = true
  skip_metadata_api_check     = true
}

# An administrator: may do everything
provider "aws" {
  alias                       = "by_hand"
  region                      = "us-east-1"
  access_key                  = "admin"
  secret_key                  = "fake"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
}

run "made_by_hand" {
  module {
    source = "./tests/by-hand"
  }

  providers = {
    aws = aws.by_hand
  }
}

run "the_pipeline_can_deploy" {
  variables {
    name       = "shop-app"
    limit_arn  = run.made_by_hand.limit
    policy_arn = run.made_by_hand.logs
  }
}
