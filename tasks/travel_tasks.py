"""Task builder for TravelPlannerAgent."""

from crewai import Agent, Task


def create_travel_task(agent: Agent, user_message: str, conversation_context: str) -> Task:
    """Create a CrewAI Task combining user intent, memory context, and tool guidance."""
    description = f"""
You are assisting a traveler in an ongoing conversation.

{conversation_context}

Current User Request:
{user_message}

Instructions:
1. Use your registered tools whenever real-time search, destination research, weather forecasts, or itinerary structuring would improve accuracy.
2. Respect follow-up references (such as "there", "add one more day", or "make it cheaper") using the conversation history.
3. Present a clear, well-structured Markdown response with headings, bullet points, budget notes, and practical travel tips.
4. When you include specific attractions or a destination with known coordinates, also append a concise ```json block at the very end with:
   {{"locations": [{{"name": "Place Name", "lat": 0.0, "lon": 0.0, "description": "Short note"}}]}}
   Only include coordinates that were actually retrieved from a tool or are reliably known; omit the JSON block if no coordinates are available.
"""

    return Task(
        description=description,
        expected_output=(
            "A helpful, accurate, context-aware travel response grounded in tool outputs, "
            "formatted in clean Markdown, plus an optional JSON locations block when coordinates exist."
        ),
        agent=agent,
    )
