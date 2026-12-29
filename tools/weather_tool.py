"""CrewAI tool for real-time weather and forecasts via Open-Meteo and Geopy."""

import json
from typing import Type
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from config import load_config
from services.weather_service import WeatherService, WeatherServiceError


class WeatherInput(BaseModel):
    destination: str = Field(..., description="City or destination name to check weather for.")
    days: int = Field(default=5, ge=1, le=14, description="Number of forecast days (1-14).")


class WeatherTool(BaseTool):
    name: str = "WeatherTool"
    description: str = (
        "Retrieve current weather, humidity, wind speed, and multi-day temperature forecasts "
        "for a travel destination using geocoding and the Open-Meteo API."
    )
    args_schema: Type[BaseModel] = WeatherInput

    def _run(self, destination: str, days: int = 5) -> str:
        config = load_config()
        service = WeatherService(config)
        try:
            forecast = service.get_forecast(destination=destination, days=days)
            return json.dumps(forecast, indent=2)
        except WeatherServiceError as exc:
            return json.dumps({"error": str(exc), "destination": destination})
