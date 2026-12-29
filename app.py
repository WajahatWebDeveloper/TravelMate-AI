"""Main entry point for TravelMate AI Streamlit application."""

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
    page_title="TravelMate AI",
    page_icon="🌍",
    layout="wide",
)


def main() -> None:
    init_memory()
    config = load_config()
    render_sidebar(config)

    st.title("TravelMate AI")
    st.caption("Your Intelligent Travel Planning Agent")

    if not config.is_ready:
        missing = ", ".join(config.missing_keys())
        st.warning(
            f"Missing required API key(s): **{missing}**. "
            "Copy `.env.example` to `.env` and add your keys to enable full agent research."
        )

    messages = get_messages()
    session_id = st.session_state.get("session_id", 1)

    pending_prompt: str | None = None
    if not messages:
        pending_prompt = render_welcome_screen()
    else:
        render_messages(messages, session_id=session_id)

    chat_input = st.chat_input("Where would you like to travel next?")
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
