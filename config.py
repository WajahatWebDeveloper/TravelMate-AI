*(Updates default model to `gemini/gemini-3.5-flash-lite` and adds `st.secrets` fallback for Streamlit Cloud.)*
```python
"""Configuration and environment validation for TravelMate AI."""

from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


def _get_secret(key: str, default: str = "") -> str:
    """Read key from environment variables, falling back to Streamlit secrets."""
    value = os.getenv(key)
    if value is not None and value.strip():
        return value.strip()
    try:
        import streamlit as st

        if key in st.secrets:
            secret_val = str(st.secrets[key]).strip()
            if secret_val:
                os.environ[key] = secret_val
                return secret_val
    except Exception:
        pass
    return default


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
    """Load configuration from env vars or Streamlit secrets without hardcoding secrets."""
    gemini_key = _get_secret("GEMINI_API_KEY", "")
    tavily_key = _get_secret("TAVILY_API_KEY", "")
    raw_model = _get_secret("GEMINI_MODEL", "gemini/gemini-3.5-flash-lite")
    model = raw_model if "/" in raw_model else f"gemini/{raw_model}"

    return AppConfig(
        gemini_api_key=gemini_key,
        tavily_api_key=tavily_key,
        gemini_model=model,
    )
