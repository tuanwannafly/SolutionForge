"""Bedrock client wrapper.

Lazy-initialises a boto3 Bedrock Runtime client so the rest of the app
can call `invoke_claude`, `invoke_embed`, etc. without worrying about
credentials or region. Credentials are resolved by the standard boto3
chain (env vars -> shared config -> IAM role) -- that makes local dev
with ``aws sso login`` and ECS task roles both work without code
changes.

The boto3 import is deferred so unit tests for the agent pipeline can
run without boto3 installed (the project ships boto3 in the prod
image, but the test suite mocks the Bedrock surface).
"""
from __future__ import annotations

import json
import logging
from functools import lru_cache
from typing import Any

from app.config import get_settings

logger = logging.getLogger(__name__)


@lru_cache
def get_bedrock_runtime():
    """Return a cached Bedrock Runtime client. Boto3 is imported lazily
    so unit tests do not require it."""
    import boto3  # deferred
    from botocore.config import Config

    settings = get_settings()
    return boto3.client(
        "bedrock-runtime",
        region_name=settings.aws_region,
        config=Config(retries={"max_attempts": 5, "mode": "adaptive"}),
    )


def invoke_claude(
    *,
    system: str,
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None = None,
    tool_choice: dict[str, str] | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> dict[str, Any]:
    """Invoke a Claude model on Bedrock and return the parsed body."""
    settings = get_settings()
    body: dict[str, Any] = {
        "anthropic_version": "bedrock-2023-05-31",
        "system": system,
        "messages": messages,
        "max_tokens": max_tokens or settings.bedrock_max_tokens,
        "temperature": temperature if temperature is not None else settings.bedrock_temperature,
    }
    if tools:
        body["tools"] = tools
    if tool_choice:
        body["tool_choice"] = tool_choice

    client = get_bedrock_runtime()
    response = client.invoke_model(
        modelId=settings.bedrock_model_id,
        body=json.dumps(body),
        contentType="application/json",
        accept="application/json",
    )
    return json.loads(response["body"].read())


def invoke_embed(text: str) -> list[float]:
    """Embed a single string with Titan Embeddings v2."""
    settings = get_settings()
    payload = {"inputText": text}
    client = get_bedrock_runtime()
    response = client.invoke_model(
        modelId=settings.bedrock_embed_model_id,
        body=json.dumps(payload),
        contentType="application/json",
        accept="application/json",
    )
    body = json.loads(response["body"].read())
    return body["embedding"]


def invoke_embed_batch(texts: list[str]) -> list[list[float]]:
    """Embed a batch; Titan does not support batching natively so we
    serialise. With ~800 tokens per chunk and short bursts this is
    fast enough for index-size corpora (a few hundred docs)."""

    return [invoke_embed(t) for t in texts]
