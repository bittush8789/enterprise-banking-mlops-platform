variable "aws_region" {
  type        = string
  description = "AWS region to deploy resources"
  default     = "us-east-1"
}

variable "environment" {
  type        = string
  description = "Deployment environment name (e.g. dev, staging, prod)"
  default     = "production"
}

variable "vpc_cidr" {
  type        = string
  description = "CIDR block for the VPC"
  default     = "10.0.0.0/16"
}

variable "public_subnets" {
  type        = list(string)
  description = "CIDR blocks for public subnets"
  default     = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
}

variable "private_subnets" {
  type        = list(string)
  description = "CIDR blocks for private subnets"
  default     = ["10.0.10.0/24", "10.0.11.0/24", "10.0.12.0/24"]
}

variable "eks_cluster_name" {
  type        = string
  description = "Name of the EKS Cluster"
  default     = "banking-mlops-cluster"
}

variable "eks_node_group_instance_types" {
  type        = list(string)
  description = "Instance types for the managed EKS node groups"
  default     = ["t3.xlarge"]
}

variable "s3_bucket_name_prefix" {
  type        = string
  description = "Prefix for the S3 bucket used for MLflow and DVC storage"
  default     = "banking-mlops-data-store"
}

variable "db_instance_class" {
  type        = string
  description = "RDS DB instance class"
  default     = "db.t3.medium"
}

variable "db_name" {
  type        = string
  description = "RDS Database name"
  default     = "mlopsdb"
}

variable "db_username" {
  type        = string
  description = "RDS admin username"
  default     = "mlopsadmin"
}

variable "db_password" {
  type        = string
  description = "RDS admin password"
  sensitive   = true
  default     = "SuperSecureM10psP4ssw0rd!"
}
