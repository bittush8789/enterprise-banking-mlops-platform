variable "aws_region" {
  type    = string
  default = "us-east-1"
}
variable "environment" {
  type    = string
  default = "production"
}
variable "vpc_id" {
  type = string
}
variable "private_subnet_ids" {
  type = list(string)
}
variable "eks_cluster_name" {
  type    = string
  default = "banking-mlops-cluster"
}
variable "eks_node_group_instance_types" {
  type    = list(string)
  default = ["t3.xlarge"]
}
variable "cluster_role_arn" {
  type = string
}
variable "node_role_arn" {
  type = string
}
variable "eks_nodes_sg_id" {
  type = string
}
variable "eks_cluster_sg_id" {
  type = string
}
