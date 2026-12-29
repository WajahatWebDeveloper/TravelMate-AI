"""Main entry point for TravelMate AI Streamlit application (Pacera Ai UI)."""

import streamlit as st
import streamlit.components.v1 as components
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
    page_title="TravelMate AI — Ai",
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

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #f8f9fc !important;
    color: #0f172a !important;
}

/* Keep header clickable for sidebar controls while hiding toolbar chrome */
header[data-testid="stHeader"] {
    background-color: transparent !important;
    height: 3.5rem !important;
    z-index: 999990 !important;
    pointer-events: none !important;
}

header[data-testid="stHeader"] * {
    pointer-events: auto !important;
}

# [data-testid="stToolbar"],
# [data-testid="stActionButton"],
# [data-testid="stStatusWidget"],
# .stAppDeployButton,
# .viewerBadge_container__r5tak,
# .styles_viewerBadge__1yB5_ {
#     display: none !important;
#     visibility: hidden !important;
# }

/* Open sidebar (>>) & Close sidebar (<<) — unified indigo pill */
[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarCollapsedControl"] > button,
[data-testid="stExpandSidebarButton"],
[data-testid="stExpandSidebarButton"] > button,
[data-testid="stSidebarCollapseButton"] > button,
[data-testid="stSidebarHeader"] button,
[data-testid="stBaseButton-headerNoPadding"] {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    visibility: visible !important;
    opacity: 1 !important;
    position: fixed !important;
    top: 0.75rem !important;
    left: 0.75rem !important;
    width: 2.35rem !important;
    height: 2.35rem !important;
    background-color: #3f51f5 !important;
    border: 1px solid #3f51f5 !important;
    border-radius: 10px !important;
    color: #ffffff !important;
    box-shadow: 0 2px 8px rgba(63, 81, 245, 0.28) !important;
    z-index: 1000001 !important;
}

/* Keep close button (<<) anchored in the sidebar header when open */
section[data-testid="stSidebar"][aria-expanded="true"] [data-testid="stSidebarCollapseButton"] > button,
section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] > button {
    position: static !important;
    margin-left: auto !important;
}

[data-testid="stSidebarCollapsedControl"] *,
[data-testid="stExpandSidebarButton"] *,
[data-testid="stSidebarCollapseButton"] *,
[data-testid="stSidebarHeader"] button *,
[data-testid="stBaseButton-headerNoPadding"] * {
    color: #ffffff !important;
    fill: #ffffff !important;
    stroke: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
}

[data-testid="stSidebarCollapsedControl"] button:hover,
[data-testid="stExpandSidebarButton"]:hover,
[data-testid="stExpandSidebarButton"] > button:hover,
[data-testid="stSidebarCollapseButton"] > button:hover,
[data-testid="stSidebarHeader"] button:hover,
[data-testid="stBaseButton-headerNoPadding"]:hover {
    background-color: #303f9f !important;
    border-color: #303f9f !important;
}

section[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid #eef2f7;
    color: #0f172a !important;
}

section[data-testid="stSidebar"] .stCaption,
section[data-testid="stSidebar"] li {
    color: #475569 !important;
}

section[data-testid="stSidebar"] hr {
    border-color: #eef2f7 !important;
}

/* Left-align sidebar navigation buttons */
section[data-testid="stSidebar"] .stButton > button {
    justify-content: flex-start !important;
    text-align: left !important;
    padding-left: 16px !important;
    gap: 10px !important;
}

.main .block-container {
    background-color: #ffffff;
    border: 1px solid #eef2f7;
    border-radius: 22px;
    padding: 1.4rem 1.8rem 2.2rem 1.8rem;
    margin-top: 1.2rem;
    margin-bottom: 5.5rem;
    max-width: 1120px;
    box-shadow: 0 4px 20px rgba(15, 23, 42, 0.03);
}

[data-testid="stMetric"] {
    background-color: #f8f9fc !important;
    border: 1px solid #e6ebf2 !important;
    border-radius: 16px !important;
    padding: 14px 16px !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] * {
    color: #64748b !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
    color: #0f172a !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}

div[data-testid="stChatMessage"] {
    background-color: #f4f6fa !important;
    border: 1px solid #e6ebf2 !important;
    border-radius: 16px !important;
    padding: 0.9rem 1.15rem !important;
    margin-bottom: 0.75rem !important;
    opacity: 1 !important;
}

div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
div[data-testid="stChatMessage"] [data-testid="stChatMessageContent"],
div[data-testid="stChatMessage"] span,
div[data-testid="stChatMessage"] li {
    color: #0f172a !important;
    opacity: 1 !important;
}

/* Primary buttons (active nav tab & + New Chat) */
button[kind="primary"],
section[data-testid="stSidebar"] button[kind="primary"],
button[data-testid="stBaseButton-primary"],
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {
    background-color: #3f51f5 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
}

button[kind="primary"] p,
button[kind="primary"] span,
button[kind="primary"] div,
section[data-testid="stSidebar"] button[kind="primary"] p,
section[data-testid="stSidebar"] button[kind="primary"] span,
button[data-testid="stBaseButton-primary"] p,
button[data-testid="stBaseButton-primary"] span {
    color: #ffffff !important;
}

/* Secondary buttons */
button[kind="secondary"],
button[data-testid="stBaseButton-secondary"] {
    background-color: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 12px !important;
    color: #334155 !important;
    font-weight: 500 !important;
}

button[kind="secondary"] p,
button[data-testid="stBaseButton-secondary"] p {
    color: #334155 !important;
}

button[kind="secondary"]:hover,
button[data-testid="stBaseButton-secondary"]:hover {
    border-color: #3f51f5 !important;
    color: #3f51f5 !important;
    background-color: #f5f7ff !important;
}

button[kind="secondary"]:hover p,
button[data-testid="stBaseButton-secondary"]:hover p {
    color: #3f51f5 !important;
}

div[data-testid="stBottom"],
div[data-testid="stBottom"] > div,
div[data-testid="stBottom"] > div > div {
    background-color: #f8f9fc !important;
    border-top: 1px solid #eef2f7 !important;
}

[data-testid="stChatInput"],
[data-testid="stChatInput"] > div {
    background-color: #ffffff !important;
    border: 1px solid #dbe2ec !important;
    border-radius: 16px !important;
    color: #0f172a !important;
}

[data-testid="stChatInput"] textarea {
    color: #0f172a !important;
    background-color: #ffffff !important;
    -webkit-text-fill-color: #0f172a !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #64748b !important;
    -webkit-text-fill-color: #64748b !important;
    opacity: 1 !important;
}

[data-testid="stChatInput"] button {
    background-color: #3f51f5 !important;
    color: #ffffff !important;
    border-radius: 50% !important;
}
</style>
"""


def _inject_font_awesome() -> None:
    components.html(
        """
        <script>
        (function() {
            const doc = window.parent.document;
            if (!doc.getElementById("fa-6-cdn")) {
                const link = doc.createElement("link");
                link.id = "fa-6-cdn";
                link.rel = "stylesheet";
                link.href = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css";
                doc.head.appendChild(link);
            }
        })();
        </script>
        """,
        height=0,
    )


def _render_dashboard_tab(config, messages) -> None:
    ctx = st.session_state.get("travel_context")
    user_count = sum(1 for m in messages if m.get("role") == "user")
    ai_count = sum(1 for m in messages if m.get("role") == "assistant")
    locations = getattr(ctx, "last_locations", []) if ctx else []

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("User Prompts", user_count)
    c2.metric("Agent Replies", ai_count)
    c3.metric("Mapped Places", len(locations))
    c4.metric("API Ready", "Yes" if config.is_ready else "No")

    st.markdown(
        "<h4 style='margin-top:18px;'><i class='fa-solid fa-compass' style='color:#3f51f5;margin-right:8px;'></i>Active Travel Context</h4>",
        unsafe_allow_html=True,
    )

    def _fmt(val, fallback="Not set yet"):
        if val is None or val == "":
            return fallback
        return str(val)

    coords = getattr(ctx, "last_coordinates", None) if ctx else None
    coords_text = (
        f"{coords[0]:.4f}, {coords[1]:.4f}"
        if isinstance(coords, (list, tuple)) and len(coords) == 2
        else "Not set yet"
    )

    items = [
        ("Destination", "fa-solid fa-location-dot", _fmt(getattr(ctx, "destination", None) if ctx else None)),
        ("Duration (Days)", "fa-regular fa-calendar", _fmt(getattr(ctx, "duration_days", None) if ctx else None)),
        ("Budget", "fa-solid fa-wallet", _fmt(getattr(ctx, "budget", None) if ctx else None)),
        ("Last Coordinates", "fa-solid fa-map-pin", coords_text),
    ]

    row1 = st.columns(2)
    row2 = st.columns(2)
    for col, (label, icon_cls, value) in zip(row1 + row2, items):
        with col:
            st.markdown(
                f"""
                <div style="background:#f4f6fa;border:1px solid #e6ebf2;border-radius:14px;padding:14px 16px;margin-bottom:10px;">
                    <div style="font-size:11px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:#64748b;">
                        <i class="{icon_cls}" style="color:#3f51f5;margin-right:6px;"></i>{label}
                    </div>
                    <div style="font-size:15px;font-weight:600;color:#0f172a;margin-top:4px;">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def _render_itinerary_tab(messages) -> None:
    st.markdown(
        "<h4><i class='fa-regular fa-square-check' style='color:#3f51f5;margin-right:8px;'></i>Saved Itineraries & Agent Plans</h4>",
        unsafe_allow_html=True,
    )
    assistant_msgs = [m for m in messages if m.get("role") == "assistant"]
    if not assistant_msgs:
        st.info("No itineraries generated yet. Switch to **Chat** and ask for a multi-day trip.")
        return
    for idx, msg in enumerate(reversed(assistant_msgs), start=1):
        with st.expander(f"Plan #{idx}", expanded=(idx == 1)):
            st.markdown(strip_location_json_block(msg.get("content", "")))
            if msg.get("locations"):
                render_travel_map(msg["locations"], key=f"itinerary_map_{idx}")


def _render_explore_tab() -> str | None:
    st.markdown(
        "<h4><i class='fa-solid fa-globe' style='color:#3f51f5;margin-right:8px;'></i>Explore Top Cities in Pakistan</h4>",
        unsafe_allow_html=True,
    )
    pakistan_cities = [
        ("Karachi", "Plan a 3-day trip to Karachi covering Clifton Beach, Mohatta Palace, Mazar-e-Quaid, and food streets with map coordinates."),
        ("Lahore", "Plan a 3-day cultural trip to Lahore covering Badshahi Mosque, Lahore Fort, Wazir Khan Mosque, and Shalimar Gardens with map coordinates."),
        ("Islamabad", "Plan a 3-day trip to Islamabad covering Faisal Mosque, Margalla Hills, Daman-e-Koh, and Rawal Lake with map coordinates."),
        ("Hunza Valley", "Plan a 5-day trip to Hunza Valley covering Karimabad, Baltit Fort, Attabad Lake, and Passu Cones with map coordinates."),
        ("Skardu", "Plan a 5-day trip to Skardu covering Shangrila Resort, Deosai Plains, Shigar Fort, and Satpara Lake with map coordinates."),
        ("Swat Valley", "Plan a 4-day trip to Swat Valley covering Kalam, Malam Jabba, Bahrain, and Mahodand Lake with map coordinates."),
        ("Murree", "Plan a 2-day weekend trip to Murree covering Mall Road, Patriata Chairlift, Pindi Point, and Bhurban with map coordinates."),
        ("Multan", "Plan a 2-day heritage trip to Multan covering Shah Rukn-e-Alam Shrine, Ghanta Ghar, and Hussain Agahi Bazaar with map coordinates."),
    ]
    pk_cols = st.columns(2)
    for idx, (city, prompt) in enumerate(pakistan_cities):
        with pk_cols[idx % 2]:
            st.markdown(
                f"<strong><i class='fa-solid fa-location-dot' style='color:#3f51f5;margin-right:6px;'></i>{city}</strong>",
                unsafe_allow_html=True,
            )
            st.caption(prompt)
            if st.button("Send to Chat", key=f"explore_pk_{idx}", use_container_width=True):
                st.session_state.active_tab = "Chat"
                return prompt

    ctx = st.session_state.get("travel_context")
    locations = getattr(ctx, "last_locations", []) if ctx else []
    if locations:
        st.markdown(
            "<h4><i class='fa-solid fa-map-location-dot' style='color:#3f51f5;margin-right:8px;'></i>Latest Discovered Map</h4>",
            unsafe_allow_html=True,
        )
        render_travel_map(locations, key="explore_latest_map")
    return None


def main() -> None:
    init_memory()
    config = load_config()
    st.markdown(PACERA_CSS, unsafe_allow_html=True)
    _inject_font_awesome()
    active_tab = render_sidebar(config)

    st.markdown(
        f"""
        <div style="display:flex;align-items:center;justify-content:space-between;padding-bottom:14px;border-bottom:1px solid #eef2f7;margin-bottom:12px;">
            <div style="display:flex;align-items:baseline;gap:10px;">
                <span style="font-size:17px;font-weight:700;color:#0f172a;">#travel-{active_tab.lower()}</span>
                <span style="font-size:13px;color:#64748b;">TravelMate AI — Your Intelligent Travel Planning Agent</span>
            </div>
            <span style="font-size:13px;font-weight:600;color:#3f51f5;">Live Agent <i class="fa-solid fa-arrow-right" style="margin-left:4px;"></i></span>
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

    chat_input = st.chat_input("Ask Travel Chat...")
    queued_prompt = st.session_state.pop("queued_prompt", None)
    clicked_prompt: str | None = None

    if active_tab == "Dashboard":
        _render_dashboard_tab(config, messages)
        return
    if active_tab == "Itinerary":
        _render_itinerary_tab(messages)
        return
    if active_tab == "Explore":
        explore_prompt = _render_explore_tab()
        if explore_prompt:
            st.session_state.queued_prompt = explore_prompt
            st.rerun()
        return

    if not messages and not chat_input and not queued_prompt:
        clicked_prompt = render_welcome_screen()
    elif messages:
        render_messages(messages, session_id=session_id)

    user_prompt = chat_input or queued_prompt or clicked_prompt

    if user_prompt:
        clean_prompt = sanitize_text(user_prompt)
        add_message("user", clean_prompt)

        with st.chat_message("user"):
            st.markdown(clean_prompt)

        with st.chat_message("assistant"):
            status_placeholder = st.empty()
            status_placeholder.markdown(
                "<div style='color:#334155;font-weight:500;'><i class='fa-solid fa-spinner fa-spin' style='margin-right:8px;color:#3f51f5;'></i>TravelPlannerAgent is researching and planning...</div>",
                unsafe_allow_html=True,
            )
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
                status_placeholder.markdown(display_reply)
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
                status_placeholder.empty()
                st.error(error_msg)
                add_message("assistant", error_msg)


if __name__ == "__main__":
    main()
