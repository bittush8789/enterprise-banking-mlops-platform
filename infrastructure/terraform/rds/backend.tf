# Backend state configuration for the RDS component.
terraform {
  backend "local" {
    path = "terraform.tfstate"
  }
}
