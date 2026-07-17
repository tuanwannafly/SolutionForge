# Sample 3 -- Internal directory rewrite

## Brief

```
Internal rewrite of our 12-year-old employee directory. About 8,000
staff. Mostly internal traffic over our VPN. No strict SLA; we want
something cheap and easy to maintain. Will accept eventual
consistency. We do have HIPAA-tagged data because some employees
are on our clinic plan. AWS preferred but not required.
```

## Extracted requirements

- Workload type: `web_app`
- Compliance: `hipaa`
- Functional:
  - Browse employee directory (must)
  - Edit profile fields (must)
  - Search by name / department (should)
- Non-functional:
  - 8,000 staff (informational)
  - Cheapest viable option (must)

## Proposed architecture

- S3 + CloudFront -- static SPA hosting.
- Cognito -- user pool for SSO + MFA.
- API Gateway HTTP API + Lambda -- CRUD endpoints.
- DynamoDB -- single-table employee records.
- KMS -- encryption of PII columns at rest.
- CloudWatch Logs -- audit trail (HIPAA requires 6-year retention).

## Estimated cost

| Service | Component | Low (USD) | High (USD) |
|---|---|---:|---:|
| Lambda | compute_requests | 5.00 | 80.00 |
| API Gateway HTTP API | requests | 1.00 | 25.00 |
| DynamoDB | on_demand_reads_writes | 5.00 | 200.00 |
| DynamoDB | storage | 1.00 | 50.00 |
| Cognito | monthly_active_users | 0.00 | 25.00 |
| KMS | key | 1.00 | 5.00 |
| KMS | api_calls | 1.00 | 25.00 |
| CloudWatch | logs | 5.00 | 80.00 |
| **Total** |  | **19.00** | **490.00** |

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
  end
  subgraph ops [Ops & Security]
    n5_KMS["KMS"]
  end
  n1_API_Gateway_HTTP_API --> n3_Lambda
  n3_Lambda --> n4_DynamoDB
  n3_Lambda --> n5_KMS
```

## Proposal excerpt

```markdown
# Proposed Architecture (web_app)

## Customer Need (restated)
Internal rewrite of legacy app. Cheapest viable option. HIPAA-tagged
PII columns encrypted at rest.

## Proposed Architecture
SPA -> CloudFront -> S3; API -> Cognito + Lambda + DynamoDB;
KMS for PII column encryption.
```

## Open questions

1. Confirm retention requirement for audit logs (HIPAA = 6 years).
2. Confirm MFA enforcement (mandatory vs optional).
3. Confirm SSO identity source.
