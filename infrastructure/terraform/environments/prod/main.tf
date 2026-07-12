# ==============================================================================
# Production Environment Deployment Configuration
# ==============================================================================

module "networking" {
  source           = "../../modules/networking"
  vpc_cidr         = var.vpc_cidr
  environment      = "production"
  public_subnets   = var.public_subnets
  private_subnets  = var.private_subnets
  eks_cluster_name = var.eks_cluster_name
}

module "s3" {
  source                = "../../modules/s3"
  environment           = "production"
  s3_bucket_name_prefix = var.s3_bucket_name_prefix
}

module "iam" {
  source        = "../../modules/iam"
  environment   = "production"
  s3_bucket_arn = module.s3.bucket_arn
}

module "monitoring" {
  source      = "../../modules/monitoring"
  vpc_id      = module.networking.vpc_id
  environment = "production"
}

# Node Security Groups to attach inside EKS configuration
resource "aws_security_group" "eks_nodes" {
  name        = "production-eks-nodes-sg"
  description = "Security group for EKS worker nodes"
  vpc_id      = module.networking.vpc_id

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "eks_cluster" {
  name        = "production-eks-cluster-sg"
  description = "Cluster communication with worker nodes"
  vpc_id      = module.networking.vpc_id

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

module "eks" {
  source                        = "../../modules/eks"
  vpc_id                        = module.networking.vpc_id
  private_subnet_ids            = module.networking.private_subnet_ids
  environment                   = "production"
  eks_cluster_name              = var.eks_cluster_name
  eks_node_group_instance_types = var.eks_node_group_instance_types
  cluster_role_arn              = module.iam.cluster_role_arn
  node_role_arn                 = module.iam.node_role_arn
  eks_nodes_sg_id               = aws_security_group.eks_nodes.id
  eks_cluster_sg_id             = aws_security_group.eks_cluster.id
}

module "rds" {
  source             = "../../modules/rds"
  vpc_id             = module.networking.vpc_id
  private_subnet_ids = module.networking.private_subnet_ids
  environment        = "production"
  db_instance_class  = var.db_instance_class
  db_name            = var.db_name
  db_username        = var.db_username
  db_password        = var.db_password
  eks_nodes_sg_id    = aws_security_group.eks_nodes.id
}
