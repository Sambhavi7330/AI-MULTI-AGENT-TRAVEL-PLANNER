from backend.agents.memory_agent import MemoryAgent
from backend.agents.weather_agent import WeatherAgent
from backend.agents.alternative_agent import AlternativeAgent
from backend.agents.budget_agent import BudgetAgent
from backend.agents.orchestrator_agent import OrchestratorAgent


class MasterAgent:
    def __init__(self, crew):
        self.memory = MemoryAgent()
        self.weather_agent = WeatherAgent()
        self.alternative_agent = AlternativeAgent()
        self.budget_agent = BudgetAgent()
        self.crew = crew

        # Central Router
        self.orchestrator = OrchestratorAgent(
            self.memory,
            self.weather_agent,
            self.alternative_agent,
            self.budget_agent,
            self.crew
        )

    def execute(self, request: dict, user: str):
        return self.orchestrator.run(request, user)