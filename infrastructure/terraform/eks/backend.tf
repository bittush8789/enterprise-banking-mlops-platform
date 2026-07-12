# Backend state configuration for the EKS component.
terraform {
  backend "local" {
    path = "terraform.tfstate"
  }
}
