output "vpc_id" {
  value = module.networking.vpc_id
}
output "eks_cluster_endpoint" {
  value = module.eks.cluster_endpoint
}
output "s3_bucket_name" {
  value = module.s3.bucket_name
}
output "rds_endpoint" {
  value = module.rds.endpoint
}
