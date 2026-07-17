# Qdrant EC2 instance. ECS Fargate cannot mount a persistent host
# volume to run a managed Qdrant; EC2 gives us a long-lived root
# volume that survives container restarts.

data "aws_ami" "al2023" {
  most_recent = true
  owners      = ["137112412989"]

  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-x86_64"]
  }
}

resource "aws_security_group" "qdrant" {
  name        = "${var.app_name}-qdrant"
  description = "Allow ECS tasks -> qdrant:6333."
  vpc_id      = module.network.vpc_id

  ingress {
    from_port       = 6333
    to_port         = 6333
    protocol        = "tcp"
    security_groups = [aws_security_group.backend_tasks.id]
  }

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/8"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_iam_role" "qdrant" {
  name = "${var.app_name}-qdrant"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "qdrant_ssm" {
  role       = aws_iam_role.qdrant.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_instance" "qdrant" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = var.qdrant_instance_type
  subnet_id              = module.network.private_subnets[0]
  vpc_security_group_ids = [aws_security_group.qdrant.id]
  iam_instance_profile   = aws_iam_instance_profile.qdrant.name

  user_data = <<-EOF
    #!/bin/bash
    dnf update -y
    dnf install -y docker
    systemctl enable --now docker
    docker run -d --restart always --name qdrant \
      -p 6333:6333 \
      -v /var/lib/qdrant:/qdrant/storage \
      -e QDRANT_API_KEY="${var.qdrant_api_key}" \
      qdrant/qdrant:v1.13.0
  EOF

  tags = {
    Name = "${var.app_name}-qdrant"
    Project = var.app_name
  }
}

resource "aws_iam_instance_profile" "qdrant" {
  name = "${var.app_name}-qdrant"
  role = aws_iam_role.qdrant.name
}

output "qdrant_endpoint" {
  value     = "http://${aws_instance.qdrant.private_dns}:6333"
  sensitive = true
}
