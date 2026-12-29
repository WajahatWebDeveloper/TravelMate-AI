"""Chat interface styled after the Pacera Inbox layout."""

from typing import Any
import streamlit as st
from components.travel_map import render_travel_map
from utils.helpers import strip_location_json_block

SUGGESTED_PROMPTS = [
    "Plan a 5-day trip to Istanbul",
    "Best tourist attractions in Dubai",
    "What's the weather like in London?",
    "Create a budget-friendly travel itinerary",
]


def render_welcome_screen() -> str | None:
    st.markdown(
        """
        <div style="text-align:center;margin:28px 0 22px 0;">
            <div style="font-size:11px;font-weight:700;letter-spacing:0.12em;color:#94a3b8;margin-bottom:8px;">TODAY</div>
            <h3 style="margin:0;color:#0f172a;font-weight:700;">Start a new travel conversation</h3>
            <p style="color:#64748b;font-size:14px;margin-top:6px;">
                Ask about destinations, live weather forecasts, attractions, or multi-day itineraries.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(2)
    selected_prompt: str | None = None
    for idx, prompt in enumerate(SUGGESTED_PROMPTS):
        with cols[idx % 2]:
            if st.button(prompt, key=f"suggested_{idx}", use_container_width=True):
                selected_prompt = prompt
    return selected_prompt


def render_messages(messages: list[dict[str, Any]], session_id: int) -> None:
    st.markdown(
        """
        <div style="display:flex;align-items:center;gap:12px;margin:6px 0 18px 0;">
            <div style="flex:1;height:1px;background:#eef2f7;"></div>
            <span style="font-size:11px;font-weight:700;letter-spacing:0.1em;color:#94a3b8;">TODAY</span>
            <div style="flex:1;height:1px;background:#eef2f7;"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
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
