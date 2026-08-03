"""Core tweet classification service."""

from __future__ import annotations

from .models import TweetResult
from .providers import ModelProvider
from .rate_limiter import SlidingWindowRateLimiter


class TweetRiskClassifier:
    """Coordinate rate limiting and model inference for one tweet."""

    def __init__(
        self,
        provider: ModelProvider,
        rate_limiter: SlidingWindowRateLimiter,
        prompt_version: str,
    ) -> None:
        self._provider = provider
        self._rate_limiter = rate_limiter
        self._prompt_version = prompt_version

    def classify(self, tweet_text: str) -> TweetResult:
        """Classify a non-empty tweet after acquiring a rate-limit permit."""
        normalized_text = str(tweet_text).strip()
        if not normalized_text:
            raise ValueError("tweet text must not be empty")

        self._rate_limiter.acquire()
        classification = self._provider.classify(normalized_text)

        return TweetResult(
            tweet_text=normalized_text,
            classification=classification,
            model_id=self._provider.model_id,
            prompt_version=self._prompt_version,
        )
