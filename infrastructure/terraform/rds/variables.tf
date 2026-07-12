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
  sensitive = true
}
variable "eks_nodes_sg_id" {
  type = string
}
