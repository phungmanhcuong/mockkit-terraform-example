# The pipeline: checked against runner-policy.json
provider "aws" {
  region                      = "us-east-1"
  access_key                  = "fake"
  secret_key                  = "fake"
  s3_use_path_style           = true
  skip_credentials_validation = true
  skip_metadata_api_check     = true
}

run "the_pipeline_can_deploy" {
  variables {
    name = "shop-orders"
  }
}
