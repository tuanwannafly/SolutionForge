# Sample 2 -- Serverless IoT ingestion

## Brief

```
Customer wants a serverless ingestion platform for ~50,000 IoT
sensors emitting telemetry every 30 seconds. They want a dashboard
that updates in near-real-time. Not much detail on compliance, just
standard corporate. They mentioned 'no servers to manage' and asked
about per-event pricing.
```

## Extracted requirements

- Workload type: `streaming`
- Compliance: `none`
- Functional:
  - Ingest telemetry from 50,000 IoT sensors (must)
  - Near-real-time dashboard (should)
  - Serverless / managed (must)
  - Per-event pricing model (must)
- Non-functional:
  - Telemetry cadence: one sample every 30s per sensor (should)

## Proposed architecture

- AWS IoT Core -- MQTT broker + device registry.
- Kinesis Data Streams -- fan-out to multiple consumers.
- Lambda -- consumer that normalises and writes to the data lake.
- S3 -- data lake (JSON + Parquet partitions by date).
- Glue Data Catalog + Athena -- ad-hoc SQL layer.
- CloudWatch -- per-stream shard throughput alarms.
- QuickSight -- near-real-time dashboard on top of Athena / Glue.

## Estimated cost

At 50,000 sensors emitting every 30 seconds -> ~1,700 events/sec
peak. Volume multiplier: bursty.

| Service | Component | Low (USD) | High (USD) |
|---|---|---:|---:|
| Lambda | compute_requests | 5.00 | 80.00 |
| Lambda | compute_duration_gb_s | 3.00 | 60.00 |
| Kinesis Data Streams | shard_hours | 15.00 | 200.00 |
| Kinesis Data Streams | put_payload_units | 5.00 | 80.00 |
| S3 | standard_storage | 2.00 | 100.00 |
| Glue (ETL) | dpu_hours | 40.00 | 350.00 |
| Athena | terabytes_scanned | 5.00 | 100.00 |
| CloudWatch | metrics | 3.00 | 50.00 |
| CloudWatch | logs | 5.00 | 80.00 |
| **Total** |  | **83.00** | **1,100.00** |

## Architecture diagram

```mermaid
flowchart TD
  subgraph ingress [Edge / Public Surface]
  end
  subgraph compute [Compute]
    n0_Lambda["Lambda"]
  end
  subgraph data [Data Stores & Analytics]
    n1_Kinesis_Data_Streams["Kinesis Data Streams"]
    n2_S3["S3"]
    n3_Glue__ETL_["Glue (ETL)"]
    n4_Athena["Athena"]
  end
  subgraph async [Async / Fan-out]
  end
  subgraph ops [Ops & Security]
    n5_CloudWatch["CloudWatch"]
  end
  n1_Kinesis_Data_Streams --> n0_Lambda
  n0_Lambda --> n2_S3
  n0_Lambda --> n5_CloudWatch
```

## Proposal excerpt

```markdown
# Proposed Architecture (streaming)

## Customer Need (restated)
Serverless IoT ingestion with per-event pricing and a near-real-
time dashboard.

## Proposed Architecture
IoT sensor -> AWS IoT Core -> Kinesis Data Streams -> Lambda ->
S3 data lake -> Glue Data Catalog -> Athena -> QuickSight.
```

## Open questions

1. Confirm exact pricing model (per-event vs provisioned throughput).
2. Confirm dashboard latency target (seconds vs minutes).
3. Confirm data retention policy in S3.
