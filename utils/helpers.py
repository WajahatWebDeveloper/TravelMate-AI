"""Helper utilities for parsing coordinates, sanitizing text, and UI formatting."""

import json
import re
from typing import Any


def sanitize_text(text: str) -> str:
    """Normalize whitespace and strip control characters."""
    if not text:
        return ""
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def strip_location_json_block(text: str) -> str:
    """Remove trailing JSON locations block from Markdown so only the map shows it."""
    if not text:
        return ""
    cleaned = re.sub(
        r"```json\s*\{[\"']locations[\"']\s*:\s*\[.*?\]\s*\}\s*```",
        "",
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )
    return sanitize_text(cleaned)


def extract_map_locations(text: str, default_destination: str | None = None) -> list[dict[str, Any]]:
    """Extract structured location markers (name, lat, lon, description) from agent output."""
    if not text:
        return []

    locations: list[dict[str, Any]] = []
    seen_keys: set[tuple[float, float]] = set()

    # 1. Try JSON block (fenced or unfenced)
    json_blocks = re.findall(r"```json\s*(\{.*?\}|\[.*?\])\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    if not json_blocks:
        unfenced = re.findall(r"(\{\s*[\"']locations[\"']\s*:\s*\[.*?\]\s*\})", text, flags=re.DOTALL)
        json_blocks.extend(unfenced)

    for block in json_blocks:
        try:
            parsed = json.loads(block)
            items = parsed.get("locations", []) if isinstance(parsed, dict) else parsed
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict) and "lat" in item and "lon" in item:
                        try:
                            lat = float(item["lat"])
                            lon = float(item["lon"])
                            if -90 <= lat <= 90 and -180 <= lon <= 180:
                                key = (round(lat, 4), round(lon, 4))
                                if key not in seen_keys:
                                    seen_keys.add(key)
                                    locations.append({
                                        "name": str(item.get("name", default_destination or "Location")),
                                        "lat": lat,
                                        "lon": lon,
                                        "description": str(item.get("description", "")),
                                    })
                        except (TypeError, ValueError):
                            continue
        except json.JSONDecodeError:
            continue

    # 2. Fallback regex for coordinate pairs like "Hagia Sophia (41.0086, 28.9802)"
    coord_pattern = re.compile(
        r"([A-Za-z0-9 '&\-]{3,60})\s*[\(\[]\s*(-?\d{1,2}\.\d{2,6})\s*,\s*(-?\d{1,3}\.\d{2,6})\s*[\)\]]"
    )
    for match in coord_pattern.finditer(text):
        name = match.group(1).strip(" :-*")
        try:
            lat = float(match.group(2))
            lon = float(match.group(3))
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                key = (round(lat, 4), round(lon, 4))
                if key not in seen_keys:
                    seen_keys.add(key)
                    locations.append({
                        "name": name,
                        "lat": lat,
                        "lon": lon,
                        "description": f"Coordinates: {lat:.4f}, {lon:.4f}",
                    })
        except ValueError:
            continue

    return locations
