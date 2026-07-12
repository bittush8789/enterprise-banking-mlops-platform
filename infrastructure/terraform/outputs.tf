output "vpc_id" {
  description = "The ID of the VPC"
  value       = aws_vpc.main.id
}

output "eks_cluster_name" {
  description = "The name of the EKS Cluster"
  value       = aws_eks_cluster.main.name
}

output "eks_cluster_endpoint" {
  description = "The endpoint of the EKS Cluster API server"
  value       = aws_eks_cluster.main.endpoint
}

output "eks_cluster_security_group_id" {
  description = "The security group ID of the EKS Cluster"
  value       = aws_eks_cluster.main.vpc_config[0].cluster_security_group_id
}

output "s3_bucket_name" {
  description = "The name of the S3 bucket for MLflow artifacts and DVC data"
  value       = aws_s3_bucket.ml_artifacts.id
}

output "rds_endpoint" {
  description = "The database endpoint of the RDS instance"
  value       = aws_db_instance.mlops_metadata.endpoint
}

output "rds_address" {
  description = "The database address of the RDS instance"
  value       = aws_db_instance.mlops_metadata.address
}

output "ecr_repository_url" {
  description = "The URL of the ECR repository for the fraud detection application"
  value       = aws_ecr_repository.fraud_app.repository_url
}
