"""Gemini LLM initialization service for CrewAI."""

from crewai import LLM
from config import AppConfig


class GeminiServiceError(Exception):
    """Raised when Gemini LLM configuration fails."""


def create_gemini_llm(config: AppConfig) -> LLM:
    """Create a CrewAI LLM instance backed by Google Gemini."""
    if not config.has_gemini_key:
        raise GeminiServiceError(
            "GEMINI_API_KEY is missing. Please add it to your .env file before starting TravelMate AI."
        )
    try:
        return LLM(
            model=config.gemini_model,
            api_key=config.gemini_api_key,
            temperature=0.4,
        )
    except Exception as exc:
        raise GeminiServiceError(f"Failed to initialize Gemini LLM: {exc}") from exc
