# Backend configuration for production-grade Terraform state management.
# Replace bucket and dynamodb_table values with your actual values if utilizing S3 remote backend.
terraform {
  backend "s3" {
    bucket         = "banking-mlops-tfstate-bucket"
    key            = "state/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "banking-mlops-tflocks"
  }
}
