"""CSV ingestion, sampling, inference, and output writing."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

from .classifier import TweetRiskClassifier

TEXT_COLUMN_CANDIDATES = ("Tweet", "tweet", "text")
TARGET_COLUMN_CANDIDATES = ("Suicide", "suicide")


def resolve_text_column(columns: Iterable[str]) -> str:
    """Return the first supported tweet-text column name."""
    available = set(columns)
    for candidate in TEXT_COLUMN_CANDIDATES:
        if candidate in available:
            return candidate
    raise ValueError(
        "Input must include one text column named Tweet, tweet, or text"
    )


def prepare_input(
    input_path: str | Path,
    sample_size: int | None = None,
    random_seed: int = 42,
) -> tuple[pd.DataFrame, str]:
    """Read, validate, and optionally sample a CSV without replacement."""

    frame = pd.read_csv(input_path)
    text_column = resolve_text_column(frame.columns)

    if frame.empty:
        raise ValueError("Input CSV contains no rows")

    cleaned_tweet_text = (
        frame[text_column]
        .fillna("")
        .astype("string")
        .str.strip()
    )

    frame = frame.assign(**{text_column: cleaned_tweet_text})

    if (frame[text_column] == "").any():
        empty_count = int((frame[text_column] == "").sum())
        raise ValueError(f"Input contains {empty_count} empty tweet rows")

    if sample_size is not None:
        if sample_size < 1:
            raise ValueError("sample_size must be at least 1")

        if sample_size > len(frame):
            raise ValueError("sample_size cannot exceed the number of rows")

        frame = frame.sample(
            n=sample_size,
            replace=False,
            random_state=random_seed,
        ).reset_index(drop=True)

    return frame, text_column

def process_frame(
    frame: pd.DataFrame,
    text_column: str,
    classifier: TweetRiskClassifier,
) -> pd.DataFrame:
    """Classify every row and append normalized output columns."""
    output_rows: list[dict] = []

    for row_number, row in frame.iterrows():
        original_row = row.to_dict()
        result = classifier.classify(original_row[text_column])
        original_row.update(result.to_mapping())
        original_row["source_row_number"] = int(row_number)
        output_rows.append(original_row)

    return pd.DataFrame(output_rows)


def run_pipeline(
    input_path: str | Path,
    output_path: str | Path,
    classifier: TweetRiskClassifier,
    sample_size: int | None = None,
    random_seed: int = 42,
) -> pd.DataFrame:
    """Execute the complete local CSV pipeline and write enriched results."""
    frame, text_column = prepare_input(
        input_path=input_path,
        sample_size=sample_size,
        random_seed=random_seed,
    )
    result_frame = process_frame(frame, text_column, classifier)

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    result_frame.to_csv(output, index=False)

    return result_frame
