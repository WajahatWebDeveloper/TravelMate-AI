"""Sidebar component styled after the Pacera Inbox layout."""

import streamlit as st
from config import AppConfig
from utils.memory import clear_memory, get_messages


def render_sidebar(config: AppConfig) -> None:
    with st.sidebar:
        st.markdown(
            """
            <div style="display:flex;align-items:center;gap:10px;padding:6px 4px 18px 4px;">
                <span style="font-size:20px;">☰</span>
                <span style="color:#64748b;font-size:14px;">TravelMate</span>
                <span style="color:#cbd5e1;font-size:14px;">></span>
                <span style="color:#0f172a;font-size:14px;font-weight:600;">Inbox</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Active pill mimicking Pacera "MESSAGE" nav item
        st.markdown(
            """
            <div style="display:flex;flex-direction:column;gap:6px;margin-bottom:16px;">
                <div style="display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:14px;color:#64748b;font-size:12px;font-weight:600;letter-spacing:0.06em;">
                    <span>⊞</span><span>DASHBOARD</span>
                </div>
                <div style="display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:14px;background:#e8ebff;color:#3f51f5;font-size:12px;font-weight:700;letter-spacing:0.06em;">
                    <span>💬</span><span>MESSAGE</span>
                </div>
                <div style="display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:14px;color:#64748b;font-size:12px;font-weight:600;letter-spacing:0.06em;">
                    <span>☑</span><span>ITINERARY</span>
                </div>
                <div style="display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:14px;color:#64748b;font-size:12px;font-weight:600;letter-spacing:0.06em;">
                    <span>🌐</span><span>EXPLORE</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("+ New Chat", use_container_width=True, type="primary"):
                clear_memory()
                st.rerun()
        with col2:
            if st.button("Clear", use_container_width=True):
                clear_memory()
                st.rerun()

        st.markdown(
            "<p style='font-size:11px;font-weight:700;letter-spacing:0.06em;color:#94a3b8;margin:18px 0 8px 4px;'>CHANNELS</p>",
            unsafe_allow_html=True,
        )
        messages = get_messages()
        user_turns = [m["content"] for m in messages if m["role"] == "user"]
        if not user_turns:
            st.caption("No conversations yet.")
        else:
            for prompt in reversed(user_turns[-5:]):
                label = prompt[:34] + ("..." if len(prompt) > 34 else "")
                st.markdown(
                    f"""
                    <div style="padding:8px 12px;border-radius:12px;background:#f8fafc;border:1px solid #eef2f7;margin-bottom:6px;font-size:12.5px;color:#334155;">
                        <span style="color:#3f51f5;font-weight:700;margin-right:6px;">#</span>{label}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        # Bottom status card styled like Pacera's "Spring list" progress box
        ready_count = int(config.has_gemini_key) + int(config.has_tavily_key) + 1
        pct = int((ready_count / 3) * 100)
        st.markdown(
            f"""
            <div style="margin-top:26px;padding:14px 16px;border-radius:16px;background:#f8f9fc;border:1px solid #eef2f7;">
                <div style="font-size:13px;font-weight:700;color:#0f172a;">API Status</div>
                <div style="font-size:12px;color:#64748b;margin:4px 0 10px 0;">
                    {ready_count} of 3 services connected
                </div>
                <div style="height:6px;width:100%;background:#e2e8f0;border-radius:999px;overflow:hidden;">
                    <div style="height:100%;width:{pct}%;background:linear-gradient(90deg,#3f51f5,#0ea5e9);border-radius:999px;"></div>
                </div>
                <div style="font-size:11px;color:#64748b;margin-top:8px;">
                    Gemini: {'OK' if config.has_gemini_key else 'Missing'} ·
                    Tavily: {'OK' if config.has_tavily_key else 'Missing'} ·
                    Weather: OK
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
