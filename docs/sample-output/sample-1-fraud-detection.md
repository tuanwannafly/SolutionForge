# Sample 1 -- Regional bank fraud detection

## Brief

```
We are a regional bank in Singapore. We need a fraud detection
system that scores transactions in real-time (under 200ms p99) and
lets our risk team review flagged transactions in a dashboard. We
process about 2,000 transactions per second at peak, must store
transaction history for 7 years for MAS-TRM compliance, and have a
hard budget of USD 25,000 per month. Please use AWS. We are open
to managed services to minimise ops. Need to go live by Q4.
```

## Extracted requirements

- Workload type: `api_backend`
- Latency p99: 200 ms
- Availability target: 99.9%
- Compliance: `mas_trm`
- Budget range: USD 20,000 - 25,000 / month
- Expected RPS: 2,000
- Functional:
  - Score transactions under 200ms p99 (must)
  - Risk team review dashboard for flagged transactions (must)
- Non-functional:
  - Latency p99 under 200ms (must)
  - MAS-TRM retention 7 years (must)

## Proposed architecture

- API Gateway HTTP API -- throttles public traffic, JWT auth via
  Cognito.
- Lambda (Python 3.12) -- scoring function. Wraps Bedrock + SageMaker
  endpoint fallback.
- DynamoDB -- risk-scoring results cache + session state for the
  review dashboard.
- Aurora PostgreSQL Serverless v2 -- primary OLTP store for
  transactions and review records.
- S3 + Glacier Deep Archive -- 7-year MAS-TRM cold archive (lifecycle
  policy rotates to Glacier at 90 days).
- CloudWatch + X-Ray -- observability with composite alarms on p99.

### Citations

- Lambda + API Gateway choice grounded in `wa-serverless-lens.md`
- Aurora Serverless v2 + DynamoDB cache grounded in
  `wa-performance.md`
- MAS-TRM compliance notes grounded in `wa-operational-excellence.md`

## Estimated cost

| Service | Component | Low (USD) | High (USD) |
|---|---|---:|---:|
| Lambda | compute_requests | 5.00 | 80.00 |
| Lambda | compute_duration_gb_s | 3.00 | 60.00 |
| API Gateway HTTP API | requests | 1.00 | 25.00 |
| DynamoDB | on_demand_reads_writes | 5.00 | 200.00 |
| DynamoDB | storage | 1.00 | 50.00 |
| Aurora PostgreSQL Serverless v2 | acu_hours | 90.00 | 540.00 |
| Aurora PostgreSQL Serverless v2 | storage | 10.00 | 100.00 |
| Aurora PostgreSQL Serverless v2 | backup | 5.00 | 40.00 |
| S3 | standard_storage | 2.00 | 100.00 |
| Cognito | monthly_active_users | 0.00 | 25.00 |
| CloudWatch | metrics | 3.00 | 50.00 |
| CloudWatch | logs | 5.00 | 80.00 |
| **Total** |  | **130.00** | **1,350.00** |

Volume multiplier: large (RPS ~2000). At higher volumes the
Serverless line items dominate; the request is well within the
USD 25,000 / month budget.

## Architecture diagram

```mermaid
flowchart TD
  subgraph ingress [Edge / Public Surface]
    n0_CloudFront["CloudFront"]
    n1_API_Gateway_HTTP_API["API Gateway HTTP API"]
    n2_Cognito["Cognito"]
  end
  subgraph compute [Compute]
    n3_Lambda["Lambda"]
  end
  subgraph data [Data Stores & Analytics]
    n4_DynamoDB["DynamoDB"]
    n5_Aurora_PostgreSQL_Serverless_v2["Aurora PostgreSQL Serverless v2"]
    n6_S3["S3"]
  end
  subgraph ops [Ops & Security]
    n11_CloudWatch["CloudWatch"]
  end
  n1_API_Gateway_HTTP_API --> n3_Lambda
  n3_Lambda --> n5_Aurora_PostgreSQL_Serverless_v2
  n3_Lambda --> n4_DynamoDB
  n5_Aurora_PostgreSQL_Serverless_v2 --> n6_S3
  n3_Lambda --> n11_CloudWatch
```

## Proposal (Markdown)

```markdown
# Proposed Architecture (api_backend)

## Customer Need (restated)
Real-time fraud scoring + risk review dashboard for a Singapore bank.

## Extracted Requirements
- Latency p99 target: 200 ms
- Availability target: 99.90%
- Budget range: USD 20,000 - USD 25,000 / month
- Compliance: mas_trm
- **(must)** Score transactions under 200ms p99
- **(must)** Risk team review dashboard for flagged txns

## Proposed Architecture
API Gateway -> Lambda for scoring; DynamoDB cache; Aurora primary;
S3+Glacier cold archive; CloudWatch observability.
- **API Gateway HTTP API** -- throttles public traffic, JWT via Cognito.
- **Lambda** -- scoring function. Wraps Bedrock + SageMaker endpoint fallback.
- **DynamoDB** -- risk-scoring results cache + session state for the review dashboard.
- **Aurora PostgreSQL Serverless v2** -- primary OLTP store for transactions.
- **S3** -- 7-year MAS-TRM cold archive via lifecycle policy.
- **CloudWatch** -- observability with composite alarms on p99.
```

## Open questions

1. Confirm RTO / RPO targets before sizing the multi-AZ posture.
2. Confirm signing authority + procurement timeline.
3. Confirm data residency beyond Singapore.
