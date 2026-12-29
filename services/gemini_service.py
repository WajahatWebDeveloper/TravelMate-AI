*(Removes hardcoded `temperature=0.4` so Gemini 3's default works cleanly with tool calling.)*
```python
"""Gemini LLM initialization service for CrewAI."""

from crewai import LLM
from config import AppConfig


class GeminiServiceError(Exception):
    """Raised when Gemini LLM configuration fails."""


def create_gemini_llm(config: AppConfig) -> LLM:
    """Create a CrewAI LLM instance backed by Google Gemini."""
    if not config.has_gemini_key:
        raise GeminiServiceError(
            "GEMINI_API_KEY is missing. Please add it to your .env file or Streamlit Secrets."
        )
    try:
        return LLM(
            model=config.gemini_model,
            api_key=config.gemini_api_key,
        )
    except Exception as exc:
        raise GeminiServiceError(f"Failed to initialize Gemini LLM: {exc}") from exc
