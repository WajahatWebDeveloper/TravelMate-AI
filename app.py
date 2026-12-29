"""Main entry point for TravelMate AI Streamlit application (Pacera Inbox UI)."""

import streamlit as st
from agents.travel_agent import TravelAgentError, run_travel_agent
from components.chat_interface import render_messages, render_welcome_screen
from components.sidebar import render_sidebar
from components.travel_map import render_travel_map
from config import load_config
from utils.helpers import extract_map_locations, sanitize_text, strip_location_json_block
from utils.memory import (
    add_message,
    format_history_for_agent,
    get_messages,
    init_memory,
    update_travel_context,
)

st.set_page_config(
    page_title="TravelMate AI — Inbox",
    page_icon="🌍",
    layout="wide",
)

PACERA_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #0f172a;
}

.stApp {
    background-color: #f8f9fc !important;
    color: #0f172a !important;
}

/* Top header bar */
header[data-testid="stHeader"] {
    background-color: #f8f9fc !important;
    color: #0f172a !important;
}

/* Sidebar light theme & readable text */
section[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid #eef2f7;
    color: #0f172a !important;
}

section[data-testid="stSidebar"] * {
    color: #0f172a;
}

section[data-testid="stSidebar"] .stCaption,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] li {
    color: #475569 !important;
}

section[data-testid="stSidebar"] hr {
    border-color: #eef2f7 !important;
}

/* Main white card */
.main .block-container {
    background-color: #ffffff;
    border: 1px solid #eef2f7;
    border-radius: 22px;
    padding: 1.4rem 1.8rem 2rem 1.8rem;
    margin-top: 1.2rem;
    margin-bottom: 1.5rem;
    max-width: 1120px;
    box-shadow: 0 4px 20px rgba(15, 23, 42, 0.03);
}

/* Pacera-style chat bubbles */
div[data-testid="stChatMessage"] {
    background-color: #f4f6fa;
    border: 1px solid #eef2f7;
    border-radius: 16px;
    padding: 0.85rem 1.1rem;
    margin-bottom: 0.65rem;
    color: #0f172a !important;
}

/* Primary buttons */
button[kind="primary"] {
    background-color: #3f51f5 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
}

button[kind="primary"] * {
    color: #ffffff !important;
}

/* Secondary buttons */
button[kind="secondary"] {
    background-color: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 12px !important;
    color: #334155 !important;
    font-weight: 500 !important;
}

button[kind="secondary"]:hover {
    border-color: #3f51f5 !important;
    color: #3f51f5 !important;
    background-color: #f5f7ff !important;
}

/* Bottom chat input area */
div[data-testid="stBottom"],
div[data-testid="stBottom"] > div {
    background-color: #f8f9fc !important;
}

div[data-testid="stChatInput"] {
    background-color: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 16px !important;
}

div[data-testid="stChatInput"] textarea {
    color: #0f172a !important;
    background-color: #ffffff !important;
}

div[data-testid="stChatInput"] button {
    background-color: #3f51f5 !important;
    color: #ffffff !important;
    border-radius: 50% !important;
}
</style>
"""


def main() -> None:
    init_memory()
    config = load_config()
    st.markdown(PACERA_CSS, unsafe_allow_html=True)
    render_sidebar(config)

    # Top Pacera-style channel header bar
    st.markdown(
        """
        <div style="display:flex;align-items:center;justify-content:space-between;padding-bottom:14px;border-bottom:1px solid #eef2f7;margin-bottom:12px;">
            <div style="display:flex;align-items:baseline;gap:10px;">
                <span style="font-size:17px;font-weight:700;color:#0f172a;">#travel-planner</span>
                <span style="font-size:13px;color:#64748b;">TravelMate AI — Your Intelligent Travel Planning Agent</span>
            </div>
            <span style="font-size:13px;font-weight:600;color:#3f51f5;">Live Agent →</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not config.is_ready:
        missing = ", ".join(config.missing_keys())
        st.warning(
            f"Missing required API key(s): **{missing}**. "
            "Add them to `.env` or Streamlit Cloud **Secrets** to enable full agent research."
        )

    messages = get_messages()
    session_id = st.session_state.get("session_id", 1)

    pending_prompt: str | None = None
    if not messages:
        pending_prompt = render_welcome_screen()
    else:
        render_messages(messages, session_id=session_id)

    chat_input = st.chat_input("Message #travel-planner")
    user_prompt = chat_input or pending_prompt

    if user_prompt:
        clean_prompt = sanitize_text(user_prompt)
        add_message("user", clean_prompt)

        with st.chat_message("user"):
            st.markdown(clean_prompt)

        with st.chat_message("assistant"):
            with st.spinner("TravelPlannerAgent is researching and planning..."):
                context = format_history_for_agent()
                try:
                    raw_reply = run_travel_agent(config, clean_prompt, context)
                    reply = sanitize_text(raw_reply)
                    locations = extract_map_locations(reply)
                    display_reply = strip_location_json_block(reply)
                    if locations:
                        update_travel_context(
                            coordinates=(locations[0]["lat"], locations[0]["lon"]),
                            locations=locations,
                        )
                    st.markdown(display_reply)
                    add_message("assistant", reply, locations=locations)
                    if locations:
                        msg_index = len(get_messages()) - 1
                        st.markdown("#### Interactive Map")
                        render_travel_map(locations, key=f"map_{session_id}_{msg_index}")
                except TravelAgentError as exc:
                    error_msg = (
                        f"I encountered an issue while processing your request: {exc}\n\n"
                        "Please verify your `.env` API keys and network connection, then try again."
                    )
                    st.error(error_msg)
                    add_message("assistant", error_msg)


if __name__ == "__main__":
    main()
