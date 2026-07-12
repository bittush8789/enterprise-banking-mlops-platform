# Backend state configuration for the S3 component.
terraform {
  backend "local" {
    path = "terraform.tfstate"
  }
}
