# Networking: VPC + subnets + NAT gateway so the backend can reach the
# Qdrant EC2 instance, Bedrock, and Secrets Manager without a public IP.

module "network" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"

  name = var.app_name
  cidr = "10.20.0.0/16"

  azs             = ["${var.aws_region}a", "${var.aws_region}b"]
  public_subnets  = ["10.20.1.0/24", "10.20.2.0/24"]
  private_subnets = ["10.20.10.0/24", "10.20.11.0/24"]

  enable_nat_gateway      = true
  single_nat_gateway      = true
  one_nat_gateway_per_az  = false
  manage_default_route_table = true

  tags = {
    Project = var.app_name
  }
}

output "vpc_id" {
  value = module.network.vpc_id
}

output "public_subnet_ids" {
  value = module.network.public_subnets
}

output "private_subnet_ids" {
  value = module.network.private_subnets
}
