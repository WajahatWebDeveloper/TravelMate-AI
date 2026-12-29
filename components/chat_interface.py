"""Chat interface components for TravelMate AI (Pacera Ai UI)."""

import streamlit as st

WELCOME_PROMPTS = [
    (
        "Plan a 5-day trip to Hunza Valley",
        "Plan a 5-day trip to Hunza Valley covering Karimabad, Baltit Fort, Attabad Lake, and Passu Cones with map coordinates.",
    ),
    (
        "Best tourist attractions in Lahore",
        "What are the best tourist attractions in Lahore covering Badshahi Mosque, Lahore Fort, Wazir Khan Mosque, and Shalimar Gardens with map coordinates?",
    ),
    (
        "What's the weather like in Islamabad?",
        "What's the current weather and 5-day forecast in Islamabad?",
    ),
    (
        "Create a budget-friendly Karachi itinerary",
        "Plan a budget-friendly 3-day trip to Karachi covering Clifton Beach, Mohatta Palace, Mazar-e-Quaid, and local food streets with map coordinates.",
    ),
]


def render_welcome_screen() -> str | None:
    """Render the welcome header and Pakistan quick-start prompt buttons."""
    st.markdown(
        """
        <div style="text-align:center;padding:18px 8px 6px 8px;">
            <div style="font-size:26px;font-weight:700;color:#0f172a;letter-spacing:-0.02em;">
                TravelMate AI
            </div>
            <div style="font-size:14px;color:#64748b;margin-top:6px;">
                Ask about destinations, live weather forecasts, attractions, or multi-day itineraries.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    clicked_prompt: str | None = None
    cols = st.columns(2)
    for idx, (label, full_prompt) in enumerate(WELCOME_PROMPTS):
        with cols[idx % 2]:
            if st.button(
                label,
                key=f"welcome_pk_prompt_{idx}",
                use_container_width=True,
            ):
                clicked_prompt = full_prompt
    return clicked_prompt


def render_messages(messages: list[dict], session_id: int = 1) -> None:
    """Render chat history messages."""
    from components.travel_map import render_travel_map
    from utils.helpers import strip_location_json_block

    for idx, msg in enumerate(messages):
        role = msg.get("role", "user")
        content = msg.get("content", "")
        with st.chat_message(role):
            if role == "assistant":
                st.markdown(strip_location_json_block(content))
                if msg.get("locations"):
                    st.markdown("#### Interactive Map")
                    render_travel_map(msg["locations"], key=f"history_map_{session_id}_{idx}")
            else:
                st.markdown(content)
