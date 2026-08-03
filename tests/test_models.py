import pytest

from src.tweet_risk_pipeline.models import ModelClassification, TweetResult


def test_valid_classification_and_alert_mapping():
    classification = ModelClassification.from_mapping(
        {
            "suicide_likelihood": "potentially likely",
            "confidence": 0.82,
            "reason": "Concerning first-person language.",
        }
    )
    result = TweetResult(
        tweet_text="sample",
        classification=classification,
        model_id="test-model",
        prompt_version="v1.0",
    )

    assert result.to_mapping()["alert_of_risk"] == 1


def test_invalid_label_is_rejected():
    with pytest.raises(ValueError, match="Unsupported"):
        ModelClassification.from_mapping(
            {
                "suicide_likelihood": "maybe",
                "confidence": 0.5,
                "reason": "Invalid label.",
            }
        )
