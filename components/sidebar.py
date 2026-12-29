"""Sidebar component for TravelMate AI."""

import streamlit as st
from config import AppConfig
from utils.memory import clear_memory, get_messages


def render_sidebar(config: AppConfig) -> None:
    with st.sidebar:
        st.markdown("## TravelMate AI")
        st.caption("Your Intelligent Travel Planning Agent")
        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            if st.button("New Chat", use_container_width=True, type="primary"):
                clear_memory()
                st.rerun()
        with col2:
            if st.button("Clear", use_container_width=True):
                clear_memory()
                st.rerun()

        st.markdown("### Session History")
        messages = get_messages()
        user_turns = [m["content"] for m in messages if m["role"] == "user"]
        if not user_turns:
            st.caption("No messages yet in this session.")
        else:
            for idx, prompt in enumerate(reversed(user_turns[-8:]), start=1):
                label = prompt[:42] + ("..." if len(prompt) > 42 else "")
                st.markdown(f"- {label}")

        st.divider()
        st.markdown("### API Status")
        st.markdown(f"- Gemini API: {'Configured' if config.has_gemini_key else 'Missing'}")
        st.markdown(f"- Tavily API: {'Configured' if config.has_tavily_key else 'Missing'}")
        st.markdown("- Open-Meteo API: Public (No key required)")

        st.divider()
        st.markdown("### About TravelMate AI")
        st.caption(
            "Powered by CrewAI, Google Gemini, Tavily Search, Open-Meteo, and Folium "
            "with short-term conversational memory."
        )
