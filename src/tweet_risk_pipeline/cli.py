"""Command-line entry point used for local runs and the live interview."""

from __future__ import annotations

import argparse
from pathlib import Path

from dotenv import load_dotenv

from .classifier import TweetRiskClassifier
from .configuration import Settings
from .pipeline import run_pipeline
from .providers import BedrockModelProvider, MockModelProvider
from .rate_limiter import SlidingWindowRateLimiter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Classify tweet behavioral risk using AWS Bedrock."
    )
    parser.add_argument("--input", required=True, help="Input CSV path")
    parser.add_argument("--output", required=True, help="Output CSV path")
    parser.add_argument(
        "--provider",
        choices=("bedrock", "mock"),
        default="bedrock",
        help="Inference provider",
    )
    parser.add_argument("--model-id", help="Override the Bedrock model ID")
    parser.add_argument(
        "--rate",
        type=int,
        help="Maximum model calls per rolling second",
    )
    parser.add_argument(
        "--sample-size",
        type=int,
        help="Random sample size without replacement",
    )
    parser.add_argument("--seed", type=int, default=42)
    return parser


def main() -> None:
    load_dotenv()
    arguments = build_parser().parse_args()
    settings = Settings.from_environment()

    requests_per_second = arguments.rate or settings.requests_per_second
    model_id = arguments.model_id or settings.bedrock_model_id

    if arguments.provider == "bedrock":
        provider = BedrockModelProvider(
            model_id=model_id,
            aws_region=settings.aws_region,
            max_retries=settings.max_retries,
        )
    else:
        provider = MockModelProvider()

    classifier = TweetRiskClassifier(
        provider=provider,
        rate_limiter=SlidingWindowRateLimiter(requests_per_second),
        prompt_version=settings.prompt_version,
    )

    result = run_pipeline(
        input_path=Path(arguments.input),
        output_path=Path(arguments.output),
        classifier=classifier,
        sample_size=arguments.sample_size,
        random_seed=arguments.seed,
    )

    alerts = int(result["alert_of_risk"].sum())
    print(
        f"Processed {len(result)} tweets. "
        f"Generated {alerts} alert(s). "
        f"Output: {arguments.output}"
    )


if __name__ == "__main__":
    main()
