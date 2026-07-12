# ==============================================================================
# RDS Stack Component Configuration
# ==============================================================================

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

module "rds" {
  source             = "../modules/rds"
  vpc_id             = var.vpc_id
  private_subnet_ids = var.private_subnet_ids
  environment        = var.environment
  db_instance_class  = var.db_instance_class
  db_name            = var.db_name
  db_username        = var.db_username
  db_password        = var.db_password
  eks_nodes_sg_id    = var.eks_nodes_sg_id
}

output "endpoint" {
  value = module.rds.endpoint
}

output "address" {
  value = module.rds.address
}
