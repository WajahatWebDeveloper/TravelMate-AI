"""Single CrewAI agent definition and execution runner for TravelMate AI."""

from crewai import Agent, Crew, Process
from config import AppConfig
from services.gemini_service import create_gemini_llm, GeminiServiceError
from tasks.travel_tasks import create_travel_task
from tools import (
    DestinationSearchTool,
    TravelPlanningTool,
    WeatherTool,
    WebSearchTool,
)


class TravelAgentError(Exception):
    """Raised when CrewAI agent creation or execution fails."""


def create_travel_planner_agent(config: AppConfig) -> Agent:
    """Create the single CrewAI agent (TravelPlannerAgent) with all 4 registered tools."""
    llm = create_gemini_llm(config)
    tools = [
        WebSearchTool(),
        WeatherTool(),
        DestinationSearchTool(),
        TravelPlanningTool(),
    ]

    return Agent(
        role="Intelligent Travel Planning Assistant",
        goal=(
            "Understand users' travel requirements, determine which tools are necessary, "
            "retrieve relevant information, analyze the results, and generate accurate, "
            "personalized travel recommendations and itineraries."
        ),
        backstory=(
            "You are an experienced AI travel planning assistant specializing in international "
            "and local tourism, destination research, weather analysis, tourist attractions, "
            "travel recommendations, and itinerary creation. You use external tools whenever "
            "real-world information is required and provide helpful, structured, and "
            "context-aware travel recommendations."
        ),
        llm=llm,
        tools=tools,
        max_iter=5,
        verbose=False,
        allow_delegation=False,
    )


def run_travel_agent(config: AppConfig, user_message: str, conversation_context: str) -> str:
    """Execute TravelPlannerAgent inside a single-agent CrewAI Crew."""
    try:
        agent = create_travel_planner_agent(config)
        task = create_travel_task(agent, user_message=user_message, conversation_context=conversation_context)
        crew = Crew(
            agents=[agent],
            tasks=[task],
            process=Process.sequential,
            verbose=False,
        )
        result = crew.kickoff()
        output = getattr(result, "raw", None) or str(result)
        return output.strip()
    except GeminiServiceError as exc:
        raise TravelAgentError(str(exc)) from exc
    except Exception as exc:
        raise TravelAgentError(f"CrewAI execution failed: {exc}") from exc
