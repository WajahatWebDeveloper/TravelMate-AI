"""Open-Meteo weather and Geopy geocoding service."""

from typing import Any
import requests
from geopy.exc import GeocoderServiceError, GeocoderTimedOut
from geopy.geocoders import Nominatim
from config import AppConfig


class WeatherServiceError(Exception):
    """Raised when geocoding or weather retrieval fails."""


WEATHER_CODE_MAP = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}


class WeatherService:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.geocoder = Nominatim(user_agent="travelmate_ai_agent/1.0", timeout=10)

    def geocode(self, location_name: str) -> dict[str, Any]:
        cleaned = (location_name or "").strip()
        if not cleaned:
            raise WeatherServiceError("Destination name cannot be empty.")
        try:
            location = self.geocoder.geocode(cleaned)
            if not location:
                raise WeatherServiceError(f"Could not find coordinates for '{cleaned}'.")
            return {
                "name": location.address,
                "latitude": float(location.latitude),
                "longitude": float(location.longitude),
            }
        except WeatherServiceError:
            raise
        except (GeocoderTimedOut, GeocoderServiceError) as exc:
            raise WeatherServiceError(f"Geocoding service error for '{cleaned}': {exc}") from exc
        except Exception as exc:
            raise WeatherServiceError(f"Unexpected geocoding error: {exc}") from exc

    def get_forecast(self, destination: str, days: int = 5) -> dict[str, Any]:
        geo = self.geocode(destination)
        clamped_days = max(1, min(int(days), 14))

        params = {
            "latitude": geo["latitude"],
            "longitude": geo["longitude"],
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "forecast_days": clamped_days,
            "timezone": "auto",
        }

        try:
            response = requests.get(
                self.config.open_meteo_forecast_url,
                params=params,
                timeout=self.config.request_timeout,
            )
            if response.status_code == 429:
                raise WeatherServiceError("Open-Meteo rate limit reached. Please try again shortly.")
            response.raise_for_status()
            data = response.json()
        except WeatherServiceError:
            raise
        except requests.Timeout as exc:
            raise WeatherServiceError("Open-Meteo weather request timed out.") from exc
        except requests.RequestException as exc:
            raise WeatherServiceError(f"Network error contacting Open-Meteo: {exc}") from exc

        current = data.get("current", {})
        daily = data.get("daily", {})
        current_code = current.get("weather_code", -1)

        forecast_days = []
        dates = daily.get("time", [])
        max_temps = daily.get("temperature_2m_max", [])
        min_temps = daily.get("temperature_2m_min", [])
        codes = daily.get("weather_code", [])
        precip = daily.get("precipitation_probability_max", [])

        for idx, date_str in enumerate(dates):
            code = codes[idx] if idx < len(codes) else -1
            forecast_days.append({
                "date": date_str,
                "condition": WEATHER_CODE_MAP.get(code, f"Code {code}"),
                "max_temp_c": max_temps[idx] if idx < len(max_temps) else None,
                "min_temp_c": min_temps[idx] if idx < len(min_temps) else None,
                "precip_prob_pct": precip[idx] if idx < len(precip) else None,
            })

        return {
            "destination": destination,
            "resolved_name": geo["name"],
            "latitude": geo["latitude"],
            "longitude": geo["longitude"],
            "current_temperature_c": current.get("temperature_2m"),
            "humidity_pct": current.get("relative_humidity_2m"),
            "wind_speed_kmh": current.get("wind_speed_10m"),
            "current_condition": WEATHER_CODE_MAP.get(current_code, f"Code {current_code}"),
            "daily_forecast": forecast_days,
        }
