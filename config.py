"""Configuration and environment validation for TravelMate AI."""

from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    gemini_api_key: str
    tavily_api_key: str
    gemini_model: str
    open_meteo_forecast_url: str = "https://api.open-meteo.com/v1/forecast"
    tavily_search_url: str = "https://api.tavily.com/search"
    request_timeout: int = 20

    @property
    def has_gemini_key(self) -> bool:
        return bool(self.gemini_api_key and self.gemini_api_key != "your_gemini_api_key")

    @property
    def has_tavily_key(self) -> bool:
        return bool(self.tavily_api_key and self.tavily_api_key != "your_tavily_api_key")

    @property
    def is_ready(self) -> bool:
        return self.has_gemini_key and self.has_tavily_key

    def missing_keys(self) -> list[str]:
        missing = []
        if not self.has_gemini_key:
            missing.append("GEMINI_API_KEY")
        if not self.has_tavily_key:
            missing.append("TAVILY_API_KEY")
        return missing


def load_config() -> AppConfig:
    """Load configuration from environment variables without hardcoding secrets."""
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    tavily_key = os.getenv("TAVILY_API_KEY", "").strip()
    raw_model = os.getenv("GEMINI_MODEL", "gemini/gemini-3.5-flash-lite").strip()
    model = raw_model if "/" in raw_model else f"gemini/{raw_model}"

    return AppConfig(
        gemini_api_key=gemini_key,
        tavily_api_key=tavily_key,
        gemini_model=model,
    )
