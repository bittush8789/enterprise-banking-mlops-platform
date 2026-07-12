variable "aws_region" {
  type    = string
  default = "us-east-1"
}
variable "environment" {
  type    = string
  default = "production"
}
variable "s3_bucket_name_prefix" {
  type    = string
  default = "banking-mlops-data-store"
}
