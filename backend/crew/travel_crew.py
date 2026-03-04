from backend.agents.planner_agent import PlannerAgent
from backend.agents.destination_agent import DestinationAgent


class TravelCrew:
    def __init__(self):
        self.planner = PlannerAgent()
        self.destination = DestinationAgent()

    def run(self, user_input: dict):
        destination_data = self.destination.suggest_destination(user_input)

        # Merge original input + destination
        merged_data = {**user_input, **destination_data}

        plan = self.planner.create_plan(merged_data)

        return {
            "destination": destination_data,
            "itinerary": plan
        }