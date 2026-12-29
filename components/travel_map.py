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

    travel_map = folium.Map(
        location=[avg_lat, avg_lon],
        zoom_start=12 if len(valid_locations) > 1 else 13,
        control_scale=True,
        tiles="OpenStreetMap",
    )

    bounds: list[list[float]] = []
    for loc in valid_locations:
        lat = float(loc["lat"])
        lon = float(loc["lon"])
        bounds.append([lat, lon])

        name = str(loc.get("name", "Destination")).replace("<", "&lt;").replace(">", "&gt;")
        desc = str(loc.get("description", "")).replace("<", "&lt;").replace(">", "&gt;")
        popup_html = f"<strong>{name}</strong><br>{desc}" if desc else f"<strong>{name}</strong>"

        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_html, max_width=280),
            tooltip=name,
            icon=folium.Icon(color="blue", icon="info-sign"),
        ).add_to(travel_map)

    if len(bounds) > 1:
        travel_map.fit_bounds(bounds, padding=(30, 30))

    st_folium(
        travel_map,
        use_container_width=True,
        height=420,
        returned_objects=[],
        key=key,
    )
