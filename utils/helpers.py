"""Helper utilities for parsing coordinates, sanitizing text, and UI formatting."""

import json
import re
from typing import Any


def sanitize_text(text: str) -> str:
    """Normalize whitespace and strip control characters."""
    if not text:
        return ""
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _extract_location_json_spans(text: str) -> list[tuple[int, int, dict[str, Any]]]:
    """Find valid locations JSON spans (fenced or unfenced) using balanced brace parsing."""
    spans: list[tuple[int, int, dict[str, Any]]] = []
    if not text:
        return spans

    # 1. Check fenced ```json ... ``` blocks first
    fence_pattern = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", flags=re.DOTALL | re.IGNORECASE)
    for match in fence_pattern.finditer(text):
        raw_obj = match.group(1)
        try:
            parsed = json.loads(raw_obj)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict) and isinstance(parsed.get("locations"), list):
            spans.append((match.start(), match.end(), parsed))

    if spans:
        return spans

    # 2. Fallback: scan for unfenced {"locations": [...]} objects with balanced braces
    key_pattern = re.compile(r'\{\s*["\']locations["\']\s*:')
    for match in key_pattern.finditer(text):
        start = match.start()
        depth = 0
        in_string = False
        escape = False
        end = -1

        for idx in range(start, len(text)):
            ch = text[idx]
            if escape:
                escape = False
                continue
            if ch == "\\" and in_string:
                escape = True
                continue
            if ch == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = idx + 1
                    break

        if end != -1:
            candidate = text[start:end]
            try:
                parsed = json.loads(candidate)
            except json.JSONDecodeError:
                continue
            if isinstance(parsed, dict) and isinstance(parsed.get("locations"), list):
                spans.append((start, end, parsed))

    return spans


def strip_location_json_block(text: str) -> str:
    """Remove locations JSON blocks (fenced or unfenced) from Markdown output."""
    if not text:
        return ""

    spans = _extract_location_json_spans(text)
    if not spans:
        return sanitize_text(text)

    cleaned = text
    for start, end, _ in sorted(spans, key=lambda item: item[0], reverse=True):
        cleaned = cleaned[:start] + cleaned[end:]

    return sanitize_text(cleaned)


def extract_map_locations(text: str, default_destination: str | None = None) -> list[dict[str, Any]]:
    """Extract structured location markers (name, lat, lon, description) from agent output."""
    if not text:
        return []

    locations: list[dict[str, Any]] = []
    seen_keys: set[tuple[float, float]] = set()

    for _, _, parsed in _extract_location_json_spans(text):
        for item in parsed.get("locations", []):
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

    if locations:
        return locations

    # Fallback regex for coordinate pairs like "Hagia Sophia (41.0086, 28.9802)"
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
