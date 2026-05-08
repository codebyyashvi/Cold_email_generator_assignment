"""LLM operations and API client management."""

import json
import os
from typing import Any, Dict

from fastapi import HTTPException
from openai import OpenAI


def get_client() -> OpenAI:
    """Initialize and return OpenAI client configured for Groq API."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="Missing GROQ_API_KEY. Add it in your environment or .env file.",
        )

    base_url = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1").strip()
    return OpenAI(api_key=api_key, base_url=base_url)


def parse_json_from_text(text: str) -> Dict[str, Any]:
    """Extract and parse JSON from model response, handling markdown code blocks."""
    cleaned = text.strip().replace("```json", "").replace("```", "").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(cleaned[start : end + 1])
        raise


def groq_json_call(
    client: OpenAI, model: str, system_prompt: str, user_prompt: str
) -> Dict[str, Any]:
    """Call Groq API and return parsed JSON response."""
    try:
        completion = client.chat.completions.create(
            model=model,
            temperature=0.5,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Groq API call failed: {exc}")

    raw = completion.choices[0].message.content or ""
    try:
        parsed = parse_json_from_text(raw)
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Model response could not be parsed as JSON. Please retry.",
        )

    parsed["_raw"] = raw
    return parsed
