variable "aws_region" {
  type    = string
  default = "us-east-1"
}
variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}
variable "public_subnets" {
  type    = list(string)
  default = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
}
variable "private_subnets" {
  type    = list(string)
  default = ["10.0.10.0/24", "10.0.11.0/24", "10.0.12.0/24"]
}
variable "eks_cluster_name" {
  type    = string
  default = "banking-mlops-cluster"
}
variable "eks_node_group_instance_types" {
  type    = list(string)
  default = ["t3.xlarge"]
}
variable "s3_bucket_name_prefix" {
  type    = string
  default = "banking-mlops-data-store"
}
variable "db_instance_class" {
  type    = string
  default = "db.t3.medium"
}
variable "db_name" {
  type    = string
  default = "mlopsdb"
}
variable "db_username" {
  type    = string
  default = "mlopsadmin"
}
variable "db_password" {
  type      = string
  default   = "SuperSecureM10psP4ssw0rd!"
  sensitive = true
}
