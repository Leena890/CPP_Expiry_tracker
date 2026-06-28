terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

# DynamoDB Table Resource
resource "aws_dynamodb_table" "household_inventory" {
  name           = "HouseholdInventory"
  billing_mode   = "PROVISIONED"
  read_capacity  = 5
  write_capacity = 5
  hash_key       = "UserId"
  range_key      = "ProductId"

  attribute {
    name = "UserId"
    type = "S"
  }

  attribute {
    name = "ProductId"
    type = "S"
  }
}

# S3 Bucket for Media/Images
resource "aws_s3_bucket" "image_bucket" {
  bucket        = "expiry-tracker-media-${random_id.bucket_suffix.hex}"
  force_destroy = true
}

# Random suffix provider to ensure unique S3 naming
resource "random_id" "bucket_suffix" {
  byte_length = 4
}

# 1. First, explicitly unblock public access settings on the bucket
resource "aws_s3_bucket_public_access_block" "public_allow" {
  bucket = aws_s3_bucket.image_bucket.id

  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

# 2. Second, apply the read policy (Only after the block above is applied)
resource "aws_s3_bucket_policy" "public_read_policy" {
  bucket = aws_s3_bucket.image_bucket.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "PublicReadGetObject"
        Effect    = "Allow"
        Principal = "*"
        Action    = "s3:GetObject"
        Resource  = "${aws_s3_bucket.image_bucket.arn}/*"
      }
    ]
  })

  depends_on = [aws_s3_bucket_public_access_block.public_allow]
}