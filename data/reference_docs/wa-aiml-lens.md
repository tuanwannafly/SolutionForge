# AI / ML Lens — applied patterns

## Right-sizing the workload

- **Training vs inference**: training is GPU-heavy, intermittent, and
  tolerant of interruption (Spot). Inference is latency-sensitive and
  more predictable (on-demand or Savings Plan).
- **Managed vs self-managed**: SageMaker for full control + tuning;
  Bedrock for hosted foundation models with no infrastructure;
  Titan Embeddings via Bedrock for vector search.

## Inference options

- **Realtime low-latency**: SageMaker real-time endpoint (or serverless
  inference < ~6GB model), backed by multi-model / multi-container.
- **Asynchronous**: SageMaker async inference, SQS + Lambda wrapper.
- **Batch**: SageMaker Batch Transform or SageMaker Pipelines on a
  schedule.
- **Edge**: SageMaker Edge Manager + Greengrass for disconnected
  inference.

## MLOps

- **Feature store**: SageMaker Feature Store (offline + online) or
  third-party (Feast).
- **Tracking**: SageMaker Experiments or MLflow.
- **Pipelines**: SageMaker Pipelines DAG with model registry and
  conditional approval steps.
- **Monitoring**: SageMaker Model Monitor for data + quality drift,
  CloudWatch for endpoint latency / 5xx.
- **Governance**: SageMaker Role Manager + model cards.

## Retrieval-augmented generation (RAG)

- Ingest documents into OpenSearch, Aurora pgvector, or Qdrant.
- Embed queries with the same model used at index time.
- Pull top-k, prepend to the prompt, and let the foundation model
  answer with citations back to the chunks.
- Bedrock Agents provide this orchestration out-of-the-box when you
  pin the knowledge base to an S3 bucket.
