# ==============================================================================
# Networking Stack Component Configuration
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

module "networking" {
  source           = "../modules/networking"
  vpc_cidr         = var.vpc_cidr
  environment      = var.environment
  public_subnets   = var.public_subnets
  private_subnets  = var.private_subnets
  eks_cluster_name = var.eks_cluster_name
}

output "vpc_id" {
  value = module.networking.vpc_id
}

output "private_subnet_ids" {
  value = module.networking.private_subnet_ids
}

output "public_subnet_ids" {
  value = module.networking.public_subnet_ids
}
