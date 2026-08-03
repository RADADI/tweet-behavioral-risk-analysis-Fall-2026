"""Validate a candidate interview CSV before model inference."""

from __future__ import annotations

import argparse

from src.tweet_risk_pipeline.pipeline import prepare_input


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    arguments = parser.parse_args()

    frame, text_column = prepare_input(arguments.input)
    print(f"Valid input: {len(frame)} rows; text column: {text_column}")


if __name__ == "__main__":
    main()
