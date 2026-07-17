terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "app_name" {
  type    = string
  default = "solutionforge"
}

variable "container_image" {
  description = "ECR image URI (e.g. 123456789012.dkr.ecr.us-east-1.amazonaws.com/solutionforge-backend:abc123)."
  type        = string
}

variable "db_password" {
  type      = string
  sensitive = true
}

variable "qdrant_api_key" {
  type      = string
  sensitive = true
}

variable "qdrant_instance_type" {
  type    = string
  default = "t3.medium"
}

variable "desired_count" {
  type    = number
  default = 2
}
