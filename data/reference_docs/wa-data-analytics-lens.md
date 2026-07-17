# Data Analytics Lens — when to reach for which service

## Streaming

- **Kinesis Data Streams** when you need ordered replay + many
  consumers. ~200 MB/s per shard.
- **Kinesis Data Firehose** when you just want to land to S3 / Redshift
  with managed buffering.
- **Managed Streaming for Apache Kafka (MSK)** when you already have
  Kafka producers / consumers and need schema registry, exactly-once,
  or large fan-out.

## Batch

- **S3 + Glue + Athena** for ad-hoc SQL on data lake.
- **EMR (Spark / Hadoop)** for very large transformations (TBs).
- **Glue ETL** is a serverless Spark alternative for periodic jobs.
- **Redshift** for warehousing + BI; Redshift Serverless when usage is
  bursty.

## Orchestration

- **Step Functions** for stateful, dependency-heavy workflows (e.g.
  ingestion -> quality check -> transform -> publish).
- **EventBridge** for event-driven glue between services.
- **MWAA (Managed Airflow)** for cron-ish DAGs expressed in Python.

## Governance

- **Lake Formation** for column-level access control on the data lake.
- **Glue Data Catalog** as the unified metadata store.

## Patterns

- Bronze / Silver / Gold layout in S3.
- Late-arriving data reconciler as Step Function catch + replay.
- DynamoDB Streams -> Lambda -> Kinesis Firehose -> S3 for change-data
  capture.
