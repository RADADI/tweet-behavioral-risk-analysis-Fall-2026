"""AWS Lambda entry point for S3-triggered inference jobs."""

from __future__ import annotations

import json
import os
import tempfile
import urllib.parse
from pathlib import Path
from typing import Any

import boto3

from .classifier import TweetRiskClassifier
from .configuration import Settings
from .pipeline import run_pipeline
from .providers import BedrockModelProvider
from .rate_limiter import SlidingWindowRateLimiter

s3_client = boto3.client("s3")


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """Process one S3 ObjectCreated event and upload enriched output."""
    settings = Settings.from_environment()
    record = event["Records"][0]["s3"]
    bucket_name = record["bucket"]["name"]
    input_key = urllib.parse.unquote_plus(record["object"]["key"])

    if not input_key.startswith("input/") or not input_key.lower().endswith(".csv"):
        return {"statusCode": 200, "body": "Ignored non-input CSV object"}

    provider = BedrockModelProvider(
        model_id=settings.bedrock_model_id,
        aws_region=settings.aws_region,
        max_retries=settings.max_retries,
    )
    classifier = TweetRiskClassifier(
        provider=provider,
        rate_limiter=SlidingWindowRateLimiter(settings.requests_per_second),
        prompt_version=settings.prompt_version,
    )

    with tempfile.TemporaryDirectory() as temp_directory:
        local_input = Path(temp_directory) / "input.csv"
        local_output = Path(temp_directory) / "output.csv"

        s3_client.download_file(bucket_name, input_key, str(local_input))
        result = run_pipeline(
            input_path=local_input,
            output_path=local_output,
            classifier=classifier,
        )

        output_key = input_key.replace("input/", "output/", 1)
        output_key = output_key.rsplit(".", 1)[0] + "_classified.csv"
        s3_client.upload_file(str(local_output), bucket_name, output_key)

    return {
        "statusCode": 200,
        "body": json.dumps(
            {
                "input_key": input_key,
                "output_key": output_key,
                "processed_rows": len(result),
                "alerts": int(result["alert_of_risk"].sum()),
            }
        ),
    }
