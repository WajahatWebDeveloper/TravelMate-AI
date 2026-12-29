"""Short-term conversational memory backed by Streamlit session state."""

from dataclasses import dataclass, field
from typing import Any
import streamlit as st


@dataclass
class TravelContext:
    destination: str | None = None
    duration_days: int | None = None
    budget: str | None = None
    preferences: list[str] = field(default_factory=list)
    last_coordinates: tuple[float, float] | None = None
    last_locations: list[dict[str, Any]] = field(default_factory=list)


def init_memory() -> None:
    """Initialize session state keys for chat history and travel context."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "travel_context" not in st.session_state:
        st.session_state.travel_context = TravelContext()
    if "session_id" not in st.session_state:
        st.session_state.session_id = 1


def add_message(role: str, content: str, locations: list[dict[str, Any]] | None = None) -> None:
    """Append a chat message to session state."""
    init_memory()
    st.session_state.messages.append({
        "role": role,
        "content": content,
        "locations": locations or [],
    })


def get_messages() -> list[dict[str, Any]]:
    """Return stored conversation messages."""
    init_memory()
    return list(st.session_state.messages)


def clear_memory() -> None:
    """Reset conversation messages and travel context while incrementing session ID."""
    st.session_state.messages = []
    st.session_state.travel_context = TravelContext()
    st.session_state.session_id = st.session_state.get("session_id", 1) + 1


def update_travel_context(
    destination: str | None = None,
    duration_days: int | None = None,
    budget: str | None = None,
    coordinates: tuple[float, float] | None = None,
    locations: list[dict[str, Any]] | None = None,
) -> None:
    """Update extracted short-term travel attributes."""
    init_memory()
    ctx: TravelContext = st.session_state.travel_context
    if destination:
        ctx.destination = destination
    if duration_days:
        ctx.duration_days = duration_days
    if budget:
        ctx.budget = budget
    if coordinates:
        ctx.last_coordinates = coordinates
    if locations:
        ctx.last_locations = locations


def format_history_for_agent(max_turns: int = 8) -> str:
    """Format recent conversation turns and active travel context for CrewAI."""
    init_memory()
    ctx: TravelContext = st.session_state.travel_context
    context_lines = []
    if ctx.destination:
        context_lines.append(f"- Active Destination: {ctx.destination}")
    if ctx.duration_days:
        context_lines.append(f"- Trip Duration: {ctx.duration_days} days")
    if ctx.budget:
        context_lines.append(f"- Budget Preference: {ctx.budget}")

    recent = list(st.session_state.messages[-max_turns:])
    while recent and recent[-1].get("role") == "assistant":
        recent.pop()

    turn_lines = [f"{m['role'].upper()}: {m['content']}" for m in recent]

    parts = []
    if context_lines:
        parts.append("Known Travel Context:\n" + "\n".join(context_lines))
    if turn_lines:
        parts.append("Recent Conversation History:\n" + "\n".join(turn_lines))
    return "\n\n".join(parts) if parts else "No prior conversation history."
