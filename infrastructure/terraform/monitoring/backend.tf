# Backend state configuration for the monitoring component.
terraform {
  backend "local" {
    path = "terraform.tfstate"
  }
}
