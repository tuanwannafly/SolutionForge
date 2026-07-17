"""Three hand-written customer briefs used as Extractor fixtures.

These are deliberately varied across workload type, detail level,
and writing style so unit tests exercise the extractor across the
real input distribution, not just one phrasing.
"""

BRIEF_FRUD_DETECTION = (
    "We are a regional bank in Singapore. We need a fraud detection system that "
    "scores transactions in real-time (under 200ms p99) and lets our risk team "
    "review flagged transactions in a dashboard. We process about 2,000 transactions "
    "per second at peak, must store transaction history for 7 years for MAS-TRM "
    "compliance, and have a hard budget of USD 25,000 per month. Please use AWS. "
    "We are open to managed services to minimise ops. Need to go live by Q4."
)

BRIEF_STREAMING_IOT = (
    "Customer wants a serverless ingestion platform for ~50,000 IoT sensors "
    "emitting telemetry every 30 seconds. They want a dashboard that updates in "
    "near-real-time. Not much detail on compliance, just standard corporate. "
    "They mentioned 'no servers to manage' and asked about per-event pricing."
)

BRIEF_INTERNAL_TOOL = (
    "Internal rewrite of our 12-year-old employee directory. About 8,000 staff. "
    "Mostly internal traffic over our VPN. No strict SLA; we want something cheap "
    "and easy to maintain. Will accept eventual consistency. We do have HIPAA-tagged "
    "data because some employees are on our clinic plan. AWS preferred but not required."
)

BRIEF_DATA_PIPELINE = (
    "Migrate our nightly ETL pipeline (~2 TB compressed) from on-prem Hadoop to AWS. "
    "Output feeds our existing Redshift warehouse. ETL currently takes 6 hours — we "
    "want to cut that to under 90 minutes. Window is 02:00-08:00 SGT. Strict "
    "budget: USD 5k/month infra. Pipeline failures must page the data team via email."
)

FIXTURES = [
    BRIEF_FRUD_DETECTION,
    BRIEF_STREAMING_IOT,
    BRIEF_INTERNAL_TOOL,
    BRIEF_DATA_PIPELINE,
]
