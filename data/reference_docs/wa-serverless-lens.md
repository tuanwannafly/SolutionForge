# Serverless Lens — common architecture patterns

## API + auth + async worker

- **Edge / public layer**: CloudFront in front of API Gateway HTTP API.
- **Auth**: API Gateway Lambda authorizer — verify JWT, populate
  authoriser context with tenant ID and roles.
- **Sync compute**: Lambda Python handler. Cold starts managed with
  Provisioned Concurrency only if p99 is sensitive.
- **Async compute**: SQS standard queue as buffer; Lambda consumer
  with reserved concurrency; DLQ on the queue.
- **Observability**: Powertools for Lambda (logger, tracer, metrics)
  feeding X-Ray + CloudWatch.

## Event-driven data pipeline

- **Ingest**: Kinesis Data Streams or managed Kafka (MSK).
- **Transform**: Lambda or Flink on KDA.
- **Store**: S3 (data lake) + Glue Data Catalog.
- **Query**: Athena on top of the catalog; QuickSight dashboards.
- **Notifications**: SNS fan-out, SQS for back-pressure.

## Web app (SPA + REST)

- **Front-end**: S3 + CloudFront (OAC for private access).
- **Auth**: Cognito User Pool with JWT issued to API Gateway.
- **API**: API Gateway HTTP API + Lambda + DynamoDB single-table.
- **Async**: EventBridge for cross-service events, SQS for back-
  pressure on long tasks.
- **Static assets**: behind CloudFront with Lambda@Edge for auth
  cookies.
