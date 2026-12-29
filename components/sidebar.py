"""Sidebar component styled after the Pacera Ai layout with interactive tabs."""

import streamlit as st
from config import AppConfig
from utils.memory import clear_memory, get_messages

NAV_ITEMS = [
    ("Chat", ":material/chat:", "CHAT"),
    ("Dashboard", ":material/grid_view:", "DASHBOARD"),
    ("Itinerary", ":material/check_box:", "ITINERARY"),
    ("Explore", ":material/public:", "EXPLORE"),
]


def render_sidebar(config: AppConfig) -> str:
    """Render the sidebar and return the active navigation tab."""
    if "active_tab" not in st.session_state:
        st.session_state.active_tab = "Chat"

    with st.sidebar:
        top_left, top_right = st.columns([0.22, 0.78], vertical_alignment="center")
        with top_left:
            st.button(
                "☰",
                key="sidebar_toggle_btn",
                help="Toggle sidebar",
            )
        with top_right:
            st.markdown(
                """
                <div style="display:flex;align-items:center;gap:8px;padding-left:2px;">
                    <i class="fa-solid fa-paper-plane" style="color:#3f51f5;font-size:13px;"></i>
                    <span style="color:#64748b;font-size:14px;">TravelMate</span>
                    <span style="color:#cbd5e1;font-size:14px;">&gt;</span>
                    <span style="color:#0f172a;font-size:14px;font-weight:600;">Ai</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

        for tab_key, icon_name, label in NAV_ITEMS:
            is_active = st.session_state.active_tab == tab_key
            btn_type = "primary" if is_active else "secondary"
            if st.button(
                label,
                key=f"nav_{tab_key.lower()}",
                icon=icon_name,
                use_container_width=True,
                type=btn_type,
            ):
                st.session_state.active_tab = tab_key
                st.rerun()

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("+ New Chat", icon=":material/add:", use_container_width=True, type="primary"):
                clear_memory()
                st.session_state.active_tab = "Chat"
                st.rerun()
        with col2:
            if st.button("Clear", icon=":material/delete:", use_container_width=True):
                clear_memory()
                st.rerun()

        st.markdown(
            "<p style='font-size:11px;font-weight:700;letter-spacing:0.06em;color:#94a3b8;margin:20px 0 8px 4px;'><i class='fa-solid fa-layer-group' style='margin-right:6px;'></i>CHANNELS</p>",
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
                        <i class="fa-solid fa-hashtag" style="color:#3f51f5;margin-right:6px;font-size:11px;"></i>{label}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        ready_count = int(config.has_gemini_key) + int(config.has_tavily_key) + 1
        pct = int((ready_count / 3) * 100)
        st.markdown(
            f"""
            <div style="margin-top:26px;padding:14px 16px;border-radius:16px;background:#f8f9fc;border:1px solid #eef2f7;">
                <div style="font-size:13px;font-weight:700;color:#0f172a;">
                    <i class="fa-solid fa-plug" style="color:#3f51f5;margin-right:6px;"></i>API Status
                </div>
                <div style="font-size:12px;color:#64748b;margin:4px 0 10px 0;">
                    {ready_count} of 3 services connected
                </div>
                <div style="height:6px;width:100%;background:#e2e8f0;border-radius:999px;overflow:hidden;">
                    <div style="height:100%;width:{pct}%;background:linear-gradient(90deg,#3f51f5,#0ea5e9);border-radius:999px;"></div>
                </div>
                <div style="font-size:11px;color:#64748b;margin-top:8px;">
                    Gemini: {'OK' if config.has_gemini_key else 'Missing'} &middot;
                    Tavily: {'OK' if config.has_tavily_key else 'Missing'} &middot;
                    Weather: OK
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return st.session_state.active_tab
