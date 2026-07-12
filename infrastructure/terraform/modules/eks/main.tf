variable "vpc_id" { type = string }
variable "private_subnet_ids" { type = list(string) }
variable "environment" { type = string }
variable "eks_cluster_name" { type = string }
variable "eks_node_group_instance_types" { type = list(string) }
variable "cluster_role_arn" { type = string }
variable "node_role_arn" { type = string }
variable "eks_nodes_sg_id" { type = string }
variable "eks_cluster_sg_id" { type = string }

resource "aws_eks_cluster" "main" {
  name     = var.eks_cluster_name
  role_arn = var.cluster_role_arn

  vpc_config {
    security_group_ids = [var.eks_cluster_sg_id]
    subnet_ids         = var.private_subnet_ids
  }
}

resource "aws_eks_node_group" "main" {
  cluster_name    = aws_eks_cluster.main.name
  node_group_name = "${var.environment}-node-group"
  node_role_arn   = var.node_role_arn
  subnet_ids      = var.private_subnet_ids

  scaling_config {
    desired_size = 3
    max_size     = 5
    min_size     = 2
  }

  update_config {
    max_unavailable = 1
  }

  instance_types = var.eks_node_group_instance_types
}

output "cluster_name" {
  value = aws_eks_cluster.main.name
}

output "cluster_endpoint" {
  value = aws_eks_cluster.main.endpoint
}

output "cluster_certificate_authority" {
  value = aws_eks_cluster.main.certificate_authority[0].data
}
