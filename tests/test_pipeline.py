from pathlib import Path

import pandas as pd
import pytest

from src.tweet_risk_pipeline.classifier import TweetRiskClassifier
from src.tweet_risk_pipeline.pipeline import prepare_input, run_pipeline
from src.tweet_risk_pipeline.providers import MockModelProvider
from src.tweet_risk_pipeline.rate_limiter import SlidingWindowRateLimiter


def build_classifier() -> TweetRiskClassifier:
    return TweetRiskClassifier(
        provider=MockModelProvider(),
        rate_limiter=SlidingWindowRateLimiter(1000),
        prompt_version="test",
    )


def test_target_column_is_preserved_but_not_required(tmp_path: Path):
    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "output.csv"

    pd.DataFrame(
        {
            "Tweet": ["Making lunch", "I cannot go on"],
            "Suicide": ["Not Suicide post", "Potential Suicide post"],
        }
    ).to_csv(input_path, index=False)

    result = run_pipeline(
        input_path=input_path,
        output_path=output_path,
        classifier=build_classifier(),
    )

    assert "Suicide" in result.columns
    assert "suicide_likelihood" in result.columns
    assert "alert_of_risk" in result.columns
    assert output_path.exists()


def test_random_sample_has_no_duplicate_source_rows(tmp_path: Path):
    input_path = tmp_path / "input.csv"
    pd.DataFrame({"Tweet": [f"tweet {index}" for index in range(20)]}).to_csv(
        input_path, index=False
    )

    sampled, _ = prepare_input(input_path, sample_size=10, random_seed=7)
    assert len(sampled) == 10
    assert sampled["Tweet"].nunique() == 10


def test_missing_text_column_is_rejected(tmp_path: Path):
    input_path = tmp_path / "input.csv"
    pd.DataFrame({"message": ["hello"]}).to_csv(input_path, index=False)

    with pytest.raises(ValueError, match="text column"):
        prepare_input(input_path)
