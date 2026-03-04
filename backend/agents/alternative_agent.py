from backend.services.llm_service import LLMService

class AlternativeAgent:

    SIMILAR_DESTINATIONS = {
        "goa": ["gokarna", "pondicherry"],
        "manali": ["shimla", "dharamshala"],
        "mumbai": ["hyderabad", "bangalore"],
        "ooty": ["coorg", "munnar"]
    }

    def suggest_alternative(self, destination, weather_info=None, budget=None):

        destination = destination.lower()

        suggestions = self.SIMILAR_DESTINATIONS.get(destination, [])

        if not suggestions:
            return {"alternative_required": False}

        return {
            "alternative_required": True,
            "reason": "Budget or seasonal constraint detected",
            "suggested_destination": suggestions[0],
            "other_options": suggestions
        }