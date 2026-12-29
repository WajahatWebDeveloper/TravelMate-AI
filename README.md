# TravelMate AI – Your Intelligent Travel Planning Agent

TravelMate AI is a modular, agentic travel planning application built with **Python 3.12**, **Streamlit**, **CrewAI**, **Google Gemini**, **Tavily Search**, **Open-Meteo**, **Geopy**, and **Folium**.

## Main Features
- Single **CrewAI** agent (`TravelPlannerAgent`) with 4 registered tools: `WebSearchTool`, `WeatherTool`, `DestinationSearchTool`, and `TravelPlanningTool`.
- Real-time web research via Tavily Search API.
- Live weather & multi-day forecasts via Open-Meteo (no API key required) + Geopy geocoding.
- Short-term conversational memory in Streamlit session state for follow-up questions.
- Interactive Folium travel maps rendered contextually when coordinates are available.

## Project Structure
```text
TravelMate-AI/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── agents/
│   ├── __init__.py
│   └── travel_agent.py
├── tasks/
│   ├── __init__.py
│   └── travel_tasks.py
├── tools/
│   ├── __init__.py
│   ├── web_search_tool.py
│   ├── weather_tool.py
│   ├── destination_tool.py
│   └── travel_planning_tool.py
├── services/
│   ├── __init__.py
│   ├── gemini_service.py
│   ├── tavily_service.py
│   └── weather_service.py
├── components/
│   ├── __init__.py
│   ├── chat_interface.py
│   ├── sidebar.py
│   └── travel_map.py
└── utils/
    ├── __init__.py
    ├── memory.py
    └── helpers.py
```

## Setup & Execution
1. Ensure **Python 3.12** is installed.
2. Create and activate a virtual environment:
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables:
   ```bash
   cp .env.example .env
   # Add your GEMINI_API_KEY and TAVILY_API_KEY
   ```
5. Run the application:
   ```bash
   streamlit run app.py
   ```

## How CrewAI Tool Calling & Memory Work
- `TravelPlannerAgent` autonomously selects among its registered `BaseTool` instances during `Crew.kickoff()`.
- `utils/memory.py` stores chat history and active travel context in `st.session_state`, passing recent turns into each `Task` description.

## Troubleshooting
- **Missing API keys**: Check the sidebar API Status and confirm `.env` is in the project root.
- **Rate limits / network errors**: All services wrap HTTP and geocoding failures cleanly without crashing Streamlit.
