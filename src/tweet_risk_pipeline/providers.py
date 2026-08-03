"""Model-provider implementations for AWS Bedrock and local testing."""

from __future__ import annotations

import json
import random
import time
from abc import ABC, abstractmethod
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from .models import ModelClassification
from .prompt_builder import build_user_message, load_system_prompt


class ModelProvider(ABC):
    """Interface used by the classifier independent of one model vendor."""

    model_id: str

    @abstractmethod
    def classify(self, tweet_text: str) -> ModelClassification:
        """Classify one tweet."""


class BedrockModelProvider(ModelProvider):
    """Invoke a Bedrock model through the Converse API."""

    def __init__(
        self,
        model_id: str,
        aws_region: str,
        max_retries: int = 3,
        client: Any | None = None,
    ) -> None:
        self.model_id = model_id
        self._max_retries = max_retries
        self._client = client or boto3.client(
            "bedrock-runtime", region_name=aws_region
        )
        self._system_prompt = load_system_prompt()

    def classify(self, tweet_text: str) -> ModelClassification:
        """Invoke Bedrock and validate the JSON response."""
        last_error: Exception | None = None

        for attempt in range(self._max_retries + 1):
            try:
                response = self._client.converse(
                    modelId=self.model_id,
                    system=[{"text": self._system_prompt}],
                    messages=[
                        {
                            "role": "user",
                            "content": [{"text": build_user_message(tweet_text)}],
                        }
                    ],
                    inferenceConfig={
                        "temperature": 0,
                        "maxTokens": 250,
                    },
                )
                response_text = response["output"]["message"]["content"][0]["text"]
                payload = self._parse_json(response_text)
                return ModelClassification.from_mapping(payload)
            except (ClientError, BotoCoreError, KeyError, ValueError, json.JSONDecodeError) as exc:
                last_error = exc
                if attempt >= self._max_retries:
                    break
                delay = (2 ** attempt) + random.uniform(0.0, 0.25)
                time.sleep(delay)

        raise RuntimeError(
            f"Bedrock classification failed after {self._max_retries + 1} attempts"
        ) from last_error

    @staticmethod
    def _parse_json(response_text: str) -> dict[str, Any]:
        text = response_text.strip()
        if text.startswith("```"):
            text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)


class MockModelProvider(ModelProvider):
    """Deterministic provider for tests and local pipeline validation.

    This provider checks pipeline mechanics only. It is not used for the submitted
    Bedrock evaluation results.
    """

    model_id = "mock-rule-provider"

    def classify(self, tweet_text: str) -> ModelClassification:
        text = tweet_text.lower()

        high_risk_terms = (
            "kill myself",
            "end my life",
            "suicide tonight",
            "going to die",
        )
        concern_terms = (
            "want to die",
            "don't want to live",
            "cant go on",
            "can't go on",
            "no reason to live",
        )

        if any(term in text for term in high_risk_terms):
            payload = {
                "suicide_likelihood": "high risk",
                "confidence": 0.90,
                "reason": "The text contains explicit first-person self-harm language.",
            }
        elif any(term in text for term in concern_terms):
            payload = {
                "suicide_likelihood": "potentially likely",
                "confidence": 0.78,
                "reason": "The text contains concerning first-person ideation language.",
            }
        elif any(term in text for term in ("suicide", "self-harm", "self harm")):
            payload = {
                "suicide_likelihood": "neutral",
                "confidence": 0.70,
                "reason": "The topic appears in the text without clear personal intent.",
            }
        else:
            payload = {
                "suicide_likelihood": "unlikely",
                "confidence": 0.88,
                "reason": "No direct behavioral-risk signal was identified.",
            }

        return ModelClassification.from_mapping(payload)
