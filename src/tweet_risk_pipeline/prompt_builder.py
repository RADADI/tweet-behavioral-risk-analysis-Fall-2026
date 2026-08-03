"""Prompt construction for Bedrock inference."""

from __future__ import annotations

import json
from pathlib import Path


def load_system_prompt() -> str:
    """Load the version-controlled system prompt from the repository."""
    repository_root = Path(__file__).resolve().parents[2]
    prompt_path = repository_root / "prompts" / "SYSTEM_PROMPT.md"
    return prompt_path.read_text(encoding="utf-8")


def build_user_message(tweet_text: str) -> str:
    """Serialize tweet text so it remains clearly separated from instructions."""
    normalized_text = tweet_text.strip()
    if not normalized_text:
        raise ValueError("tweet text must not be empty")
    return json.dumps({"tweet_text": normalized_text}, ensure_ascii=False)
