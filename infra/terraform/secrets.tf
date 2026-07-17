# Secrets Manager: database password and Qdrant API key, both pulled
# out of code. Production should mount them as task-level environment
# variable overrides via `aws_ecs_task_definition.container_definitions`
# `secrets` block; the terraform keeps the values in Secrets Manager
# and the operator pipes them into the task at task-update time.

resource "aws_secretsmanager_secret" "db_password" {
  name = "${var.app_name}/db_password"
}

resource "aws_secretsmanager_secret_version" "db_password" {
  secret_id     = aws_secretsmanager_secret.db_password.id
  secret_string = var.db_password
}

resource "aws_secretsmanager_secret" "qdrant_api_key" {
  name = "${var.app_name}/qdrant_api_key"
}

resource "aws_secretsmanager_secret_version" "qdrant_api_key" {
  secret_id     = aws_secretsmanager_secret.qdrant_api_key.id
  secret_string = var.qdrant_api_key
}
