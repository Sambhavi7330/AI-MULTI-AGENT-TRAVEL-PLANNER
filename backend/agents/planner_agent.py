from backend.services.llm_service import LLMService


class PlannerAgent:
    def __init__(self):
        self.llm_service = LLMService()

    def create_plan(self, data: dict):
        destination = data.get("destination", "Hyderabad")
        duration = data.get("duration_days", 2)
        memory_context = data.get("memory_context", {})
        weather_context = data.get("weather_context", {})
        feedback_context = data.get("feedback_context", {})

        previous_plans = ""
        feedback_text = ""

        # Extract previous plans
        try:
            metadatas = memory_context.get("metadatas", [[]])[0]
            for item in metadatas:
                previous_plans += item.get("content", "") + "\n"
        except:
            previous_plans = ""

        # Extract feedback properly
        try:
            metadatas = feedback_context.get("metadatas", [[]])[0]
            for item in metadatas:
                feedback_text += item.get("content", "") + "\n"
        except:
            feedback_text = ""

        prompt = f"""
You are an advanced AI Travel Planning System.

User previously generated plans:
{previous_plans}

Previous user feedback for this destination:
{feedback_text}

STRICT RULES:
- Do NOT suggest places listed under Disliked.
- Prefer places similar to Liked.
- If rating < 3, improve variety significantly.

Current weather analysis:
{weather_context}

Create a NEW {duration}-day itinerary for {destination}.

Rules:
- Adapt activities based on weather conditions.
- If hot → schedule outdoor early morning/evening.
- If rain → include indoor attractions.
- Avoid repeating identical activities from previous plans.
- Improve variety and optimize daily flow.

Return ONLY valid JSON.
"""

        return self.llm_service.generate_response(prompt)