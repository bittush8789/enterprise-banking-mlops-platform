variable "environment" { type = string }
variable "s3_bucket_name_prefix" { type = string }

resource "aws_s3_bucket" "ml_artifacts" {
  bucket_prefix = var.s3_bucket_name_prefix
  force_destroy = true
  tags = {
    Name = "${var.environment}-mlops-artifacts"
  }
}

resource "aws_s3_bucket_ownership_controls" "ml_artifacts" {
  bucket = aws_s3_bucket.ml_artifacts.id
  rule {
    object_ownership = "BucketOwnerPreferred"
  }
}

resource "aws_s3_bucket_acl" "ml_artifacts" {
  depends_on = [aws_s3_bucket_ownership_controls.ml_artifacts]
  bucket     = aws_s3_bucket.ml_artifacts.id
  acl        = "private"
}

output "bucket_name" {
  value = aws_s3_bucket.ml_artifacts.id
}

output "bucket_arn" {
  value = aws_s3_bucket.ml_artifacts.arn
}
