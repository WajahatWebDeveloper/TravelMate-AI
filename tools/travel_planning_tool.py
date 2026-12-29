"""CrewAI tool for structuring personalized, geographically grouped travel itineraries."""

import json
from typing import Type
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class TravelPlanningInput(BaseModel):
    destination: str = Field(..., description="Target travel destination.")
    days: int = Field(default=3, ge=1, le=21, description="Trip duration in days.")
    budget: str = Field(default="moderate", description="Budget level: budget, moderate, or luxury.")
    interests: str = Field(default="culture, food, landmarks", description="Traveler preferences.")
    notes: str = Field(default="", description="Additional constraints or previous itinerary context.")


class TravelPlanningTool(BaseTool):
    name: str = "TravelPlanningTool"
    description: str = (
        "Build a structured multi-day travel itinerary blueprint with pacing, budget guidance, "
        "activity duration estimates, and practical tips based on user constraints."
    )
    args_schema: Type[BaseModel] = TravelPlanningInput

    def _run(
        self,
        destination: str,
        days: int = 3,
        budget: str = "moderate",
        interests: str = "culture, food, landmarks",
        notes: str = "",
    ) -> str:
        day_plans = []
        for day in range(1, days + 1):
            day_plans.append({
                "day": day,
                "theme": f"Day {day}: {destination} ({interests.split(',')[0].strip().title() or 'Exploration'})",
                "morning": {"activity": "Signature landmark or museum visit", "estimated_hours": 3},
                "afternoon": {"activity": "Neighborhood walk, local lunch, and scenic viewpoint", "estimated_hours": 3.5},
                "evening": {"activity": "Dining & cultural district stroll", "estimated_hours": 2.5},
            })

        budget_tips = {
            "budget": "Prioritize public transit passes, free museum days, street food, and hostels/guesthouses.",
            "moderate": "Balance mid-range boutique stays, combo attraction tickets, and sit-down local restaurants.",
            "luxury": "Book private transfers, skip-the-line guided tours, fine dining reservations, and full-service hotels.",
        }.get(budget.lower(), "Track daily transit and dining costs and book major tickets in advance.")

        blueprint = {
            "destination": destination,
            "duration_days": days,
            "budget_tier": budget,
            "interests": interests,
            "notes": notes,
            "budget_guidance": budget_tips,
            "days": day_plans,
        }
        return json.dumps(blueprint, indent=2)
