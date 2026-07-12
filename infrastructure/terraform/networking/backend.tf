# Backend state configuration for the networking component.
# Customize values to match your centralized remote state parameters.
terraform {
  backend "local" {
    path = "terraform.tfstate"
  }
}
