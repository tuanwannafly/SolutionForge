output "cluster_name" { value = aws_ecs_cluster.this.name }
output "service_name" { value = aws_ecs_service.backend.name }
output "task_definition_arn" { value = aws_ecs_task_definition.backend.arn }
output "alb_dns_name" { value = aws_lb.this.dns_name }
