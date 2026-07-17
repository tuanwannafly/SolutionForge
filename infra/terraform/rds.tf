# Aurora-Postgres-compatible state store. Single-instance Postgres
# would be cheaper for a portfolio demo; Aurora is kept here so the
# design carries over to production.

resource "aws_db_subnet_group" "this" {
  name       = "${var.app_name}-db-subnets"
  subnet_ids = module.network.private_subnets

  tags = {
    Project = var.app_name
  }
}

resource "aws_security_group" "rds" {
  name        = "${var.app_name}-rds"
  description = "Allow postgres from ECS tasks."
  vpc_id      = module.network.vpc_id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.backend_tasks.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_rds_cluster" "this" {
  cluster_identifier     = "${var.app_name}-cluster"
  engine                 = "aurora-postgresql"
  engine_mode            = "provisioned"
  engine_version         = "15.4"
  database_name          = "solutionforge"
  master_username        = "solutionforge"
  master_password        = var.db_password
  db_subnet_group_name   = aws_db_subnet_group.this.name
  vpc_security_group_ids = [aws_security_group.rds.id]
  skip_final_snapshot    = true
  storage_encrypted      = true

  tags = {
    Project = var.app_name
  }
}

resource "aws_rds_cluster_instance" "this" {
  identifier         = "${var.app_name}-primary"
  cluster_identifier = aws_rds_cluster.this.id
  instance_class     = "db.serverless"
  engine             = aws_rds_cluster.this.engine
  engine_version     = aws_rds_cluster.this.engine_version
}

output "db_endpoint" {
  value     = aws_rds_cluster.this.endpoint
  sensitive = true
}
