# AWS Well-Architected Framework — Security Pillar

## Design principles

- **Implement a strong identity foundation** — centralised identity
  via AWS IAM Identity Center; least-privilege IAM roles; never long-
  lived access keys.
- **Enable traceability** — log every API call and operator action.
  CloudTrail (management events), VPC Flow Logs (network events),
  Application Load Balancer access logs (request events), and
  CloudWatch (runtime events).
- **Apply security at all layers** — edge (WAF / Shield / CloudFront),
  VPC (Security Groups + NACLs), instance (immutable AMIs / containers
  / Lambda), application code (encrypted env vars, secret stores).
- **Automate security best practices** — GuardDuty for threats,
  Inspector for vulns, Macie for sensitive data, Security Hub as the
  aggregate dashboard.
- **Protect data in transit and at rest** — TLS 1.2+ everywhere,
  envelope encryption with KMS for sensitive data, S3 default
  encryption plus bucket-key integration.
- **Keep people away from data** — reduce human access to production
  data. Even admins should use break-glass roles with audit trails.
- **Prepare for security events** — run incident-response game-days;
  pre-staged forensics tooling; playbooks in Confluence.

## Typical service map

- Identity: IAM Identity Center, Cognito, STS.
- Detection: GuardDuty, Inspector, Macie, Detective.
- Protection: WAF, Shield Advanced, Network Firewall.
- Data: KMS, Secrets Manager, S3 Object Lock.
- Investigation: CloudTrail Lake, Athena queries.
