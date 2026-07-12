# ==============================================================================
# EKS Stack Component Configuration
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

module "eks" {
  source                        = "../modules/eks"
  vpc_id                        = var.vpc_id
  private_subnet_ids            = var.private_subnet_ids
  environment                   = var.environment
  eks_cluster_name              = var.eks_cluster_name
  eks_node_group_instance_types = var.eks_node_group_instance_types
  cluster_role_arn              = var.cluster_role_arn
  node_role_arn                 = var.node_role_arn
  eks_nodes_sg_id               = var.eks_nodes_sg_id
  eks_cluster_sg_id             = var.eks_cluster_sg_id
}

output "cluster_name" {
  value = module.eks.cluster_name
}

output "cluster_endpoint" {
  value = module.eks.cluster_endpoint
}

output "cluster_certificate_authority" {
  value = module.eks.cluster_certificate_authority
}
