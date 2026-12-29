"""Interactive Folium map renderer for Streamlit."""

from typing import Any
import folium
from streamlit_folium import st_folium


def render_travel_map(locations: list[dict[str, Any]], key: str = "travel_map") -> None:
    """Render an interactive Folium map only when valid coordinates exist."""
    valid_locations = [
        loc for loc in locations
        if isinstance(loc.get("lat"), (int, float)) and isinstance(loc.get("lon"), (int, float))
    ]
    if not valid_locations:
        return

    avg_lat = sum(float(loc["lat"]) for loc in valid_locations) / len(valid_locations)
    avg_lon = sum(float(loc["lon"]) for loc in valid_locations) / len(valid_locations)

    travel_map = folium.Map(location=[avg_lat, avg_lon], zoom_start=12, control_scale=True)

    for loc in valid_locations:
        name = str(loc.get("name", "Destination"))
        desc = str(loc.get("description", ""))
        popup_html = f"<strong>{name}</strong><br>{desc}" if desc else f"<strong>{name}</strong>"
        folium.Marker(
            location=[float(loc["lat"]), float(loc["lon"])],
            popup=folium.Popup(popup_html, max_width=280),
            tooltip=name,
            icon=folium.Icon(color="blue", icon="info-sign"),
        ).add_to(travel_map)

    st_folium(travel_map, width=None, height=400, key=key)
