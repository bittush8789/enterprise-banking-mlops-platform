# ==============================================================================
# Monitoring Stack Component Configuration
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

module "monitoring" {
  source      = "../modules/monitoring"
  vpc_id      = var.vpc_id
  environment = var.environment
}

output "monitoring_sg_id" {
  value = module.monitoring.monitoring_sg_id
}
