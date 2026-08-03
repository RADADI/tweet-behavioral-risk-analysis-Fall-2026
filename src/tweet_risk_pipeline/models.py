"""Domain models and validation rules."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

ALLOWED_LIKELIHOODS = {
    "high risk",
    "potentially likely",
    "neutral",
    "unlikely",
}
ALERT_LABELS = {"high risk", "potentially likely"}


@dataclass(frozen=True)
class ModelClassification:
    """Validated output returned by a model provider."""

    suicide_likelihood: str
    confidence: float
    reason: str

    @classmethod
    def from_mapping(cls, payload: dict[str, Any]) -> "ModelClassification":
        """Validate and normalize a provider response."""
        likelihood = str(payload.get("suicide_likelihood", "")).strip().lower()
        if likelihood not in ALLOWED_LIKELIHOODS:
            raise ValueError(f"Unsupported suicide_likelihood: {likelihood!r}")

        try:
            confidence = float(payload.get("confidence"))
        except (TypeError, ValueError) as exc:
            raise ValueError("confidence must be numeric") from exc

        if not 0.0 <= confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")

        reason = str(payload.get("reason", "")).strip()
        if not reason:
            raise ValueError("reason must not be empty")

        return cls(
            suicide_likelihood=likelihood,
            confidence=confidence,
            reason=reason,
        )


@dataclass(frozen=True)
class TweetResult:
    """Enriched classification result for one tweet."""

    tweet_text: str
    classification: ModelClassification
    model_id: str
    prompt_version: str

    def to_mapping(self) -> dict[str, Any]:
        """Convert the result to a flat output dictionary."""
        return {
            "suicide_likelihood": self.classification.suicide_likelihood,
            "alert_of_risk": int(
                self.classification.suicide_likelihood in ALERT_LABELS
            ),
            "model_confidence": self.classification.confidence,
            "model_reason": self.classification.reason,
            "processed_at_utc": datetime.now(timezone.utc).isoformat(),
            "model_id": self.model_id,
            "prompt_version": self.prompt_version,
        }
