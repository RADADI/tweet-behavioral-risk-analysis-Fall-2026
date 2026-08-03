"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    aws_region: str = "us-east-1"
    bedrock_model_id: str = "amazon.nova-lite-v1:0"
    requests_per_second: int = 10
    max_retries: int = 3
    prompt_version: str = "v1.0"

    @classmethod
    def from_environment(cls) -> "Settings":
        settings = cls(
            aws_region=os.getenv("AWS_REGION", cls.aws_region),
            bedrock_model_id=os.getenv(
                "BEDROCK_MODEL_ID", cls.bedrock_model_id
            ),
            requests_per_second=int(
                os.getenv("REQUESTS_PER_SECOND", str(cls.requests_per_second))
            ),
            max_retries=int(os.getenv("MAX_RETRIES", str(cls.max_retries))),
            prompt_version=os.getenv("PROMPT_VERSION", cls.prompt_version),
        )
        if settings.requests_per_second < 1:
            raise ValueError("REQUESTS_PER_SECOND must be at least 1")
        if settings.max_retries < 0:
            raise ValueError("MAX_RETRIES cannot be negative")
        return settings
