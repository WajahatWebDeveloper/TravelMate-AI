"""Tavily Search API client with error handling."""

from typing import Any
import requests
from config import AppConfig


class TavilyServiceError(Exception):
    """Raised when Tavily API requests fail."""


class TavilyService:
    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def search(self, query: str, max_results: int = 5, search_depth: str = "basic") -> dict[str, Any]:
        if not self.config.has_tavily_key:
            raise TavilyServiceError(
                "TAVILY_API_KEY is missing. Please set it in your .env file to enable live web search."
            )

        payload = {
            "api_key": self.config.tavily_api_key,
            "query": query,
            "max_results": max_results,
            "search_depth": search_depth,
            "include_answer": True,
        }

        try:
            response = requests.post(
                self.config.tavily_search_url,
                json=payload,
                timeout=self.config.request_timeout,
            )
            if response.status_code == 401:
                raise TavilyServiceError("Invalid TAVILY_API_KEY credentials.")
            if response.status_code == 429:
                raise TavilyServiceError("Tavily API rate limit exceeded. Please try again shortly.")
            response.raise_for_status()
            return response.json()
        except TavilyServiceError:
            raise
        except requests.Timeout as exc:
            raise TavilyServiceError("Tavily search request timed out.") from exc
        except requests.RequestException as exc:
            raise TavilyServiceError(f"Network error contacting Tavily API: {exc}") from exc
