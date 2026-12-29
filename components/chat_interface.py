"""Chat interface, suggested prompts, and response display components."""

from typing import Any
import streamlit as st
from components.travel_map import render_travel_map
from utils.helpers import strip_location_json_block

SUGGESTED_PROMPTS = [
    "Plan my next vacation",
    "Explore the best destinations in Europe",
    "Check weather at my destination",
    "Create a budget-friendly travel itinerary",
]


def render_welcome_screen() -> str | None:
    st.markdown("### Welcome to TravelMate AI")
    st.write(
        "Ask me about destinations, live weather forecasts, attractions, restaurants, "
        "or personalized multi-day itineraries with interactive maps."
    )
    cols = st.columns(2)
    selected_prompt: str | None = None
    for idx, prompt in enumerate(SUGGESTED_PROMPTS):
        with cols[idx % 2]:
            if st.button(prompt, key=f"suggested_{idx}", use_container_width=True):
                selected_prompt = prompt
    return selected_prompt


def render_messages(messages: list[dict[str, Any]], session_id: int) -> None:
    for idx, msg in enumerate(messages):
        role = msg.get("role", "assistant")
        content = msg.get("content", "")
        locations = msg.get("locations", [])

        with st.chat_message(role):
            display_text = strip_location_json_block(content) if role == "assistant" else content
            st.markdown(display_text)
            if role == "assistant" and locations:
                st.markdown("#### Interactive Map")
                render_travel_map(locations, key=f"map_{session_id}_{idx}")
