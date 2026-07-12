# Backend state configuration for the IAM component.
terraform {
  backend "local" {
    path = "terraform.tfstate"
  }
}
