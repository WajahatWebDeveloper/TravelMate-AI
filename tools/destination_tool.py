"""CrewAI tool for researching tourist attractions, landmarks, and coordinates."""

import json
from typing import Type
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from config import load_config
from services.tavily_service import TavilyService, TavilyServiceError
from services.weather_service import WeatherService, WeatherServiceError


class DestinationSearchInput(BaseModel):
    destination: str = Field(..., description="Destination city or region to research.")
    focus: str = Field(
        default="landmarks, museums, parks, and sightseeing",
        description="Category focus such as historical landmarks, museums, beaches, or family attractions.",
    )


class DestinationSearchTool(BaseTool):
    name: str = "DestinationSearchTool"
    description: str = (
        "Research tourist attractions, historical landmarks, museums, parks, natural sights, "
        "and geographical coordinates for a travel destination."
    )
    args_schema: Type[BaseModel] = DestinationSearchInput

    def _run(self, destination: str, focus: str = "landmarks, museums, parks, and sightseeing") -> str:
        config = load_config()
        tavily = TavilyService(config)
        weather = WeatherService(config)

        coords: dict[str, object] = {}
        try:
            geo = weather.geocode(destination)
            coords = {
                "resolved_name": geo["name"],
                "latitude": geo["latitude"],
                "longitude": geo["longitude"],
            }
        except WeatherServiceError as exc:
            coords = {"geocoding_warning": str(exc)}

        query = f"best tourist attractions in {destination} focusing on {focus}"
        try:
            search_data = tavily.search(query=query, max_results=6, search_depth="advanced")
            attractions = [
                {
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "summary": r.get("content", ""),
                }
                for r in search_data.get("results", [])
            ]
            return json.dumps({
                "destination": destination,
                "focus": focus,
                "coordinates": coords,
                "overview": search_data.get("answer", ""),
                "attractions": attractions,
            }, indent=2)
        except TavilyServiceError as exc:
            return json.dumps({
                "destination": destination,
                "focus": focus,
                "coordinates": coords,
                "error": str(exc),
                "attractions": [],
            }, indent=2)
