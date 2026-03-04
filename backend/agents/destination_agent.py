class DestinationAgent:
    def suggest_destination(self, data: dict):
        return {
            "destination": data.get("destination", "Hyderabad")
        }