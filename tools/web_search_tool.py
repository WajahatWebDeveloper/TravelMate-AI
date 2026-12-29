"""CrewAI tool for real-time web research via Tavily Search API."""

import json
from typing import Type
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from config import load_config
from services.tavily_service import TavilyService, TavilyServiceError


class WebSearchInput(BaseModel):
    query: str = Field(..., description="Search query for attractions, restaurants, transport, or travel tips.")
    max_results: int = Field(default=5, ge=1, le=10, description="Maximum number of search results.")


class WebSearchTool(BaseTool):
    name: str = "WebSearchTool"
    description: str = (
        "Search the web using Tavily for up-to-date travel information, tourist attractions, "
        "restaurants, hotels, transportation options, and practical travel tips."
    )
    args_schema: Type[BaseModel] = WebSearchInput

    def _run(self, query: str, max_results: int = 5) -> str:
        config = load_config()
        service = TavilyService(config)
        try:
            payload = service.search(query=query, max_results=max_results)
            results = [
                {
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "snippet": item.get("content", ""),
                }
                for item in payload.get("results", [])
            ]
            return json.dumps({
                "query": query,
                "answer": payload.get("answer", ""),
                "results": results,
            }, indent=2)
        except TavilyServiceError as exc:
            return json.dumps({"error": str(exc), "query": query, "results": []})
