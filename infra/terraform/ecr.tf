# Backend + frontend ECR repositories.
# The CI workflow pushes images here; ECS service references them via
# var.container_image.

resource "aws_ecr_repository" "backend" {
  name                 = "${var.app_name}-backend"
  image_tag_mutability = "MUTABLE"
  image_scanning_configuration { scan_on_push = true }
}

resource "aws_ecr_repository" "frontend" {
  name                 = "${var.app_name}-frontend"
  image_tag_mutability = "MUTABLE"
  image_scanning_configuration { scan_on_push = true }
}

output "backend_repo" {
  value = aws_ecr_repository.backend.repository_url
}

output "frontend_repo" {
  value = aws_ecr_repository.frontend.repository_url
}
