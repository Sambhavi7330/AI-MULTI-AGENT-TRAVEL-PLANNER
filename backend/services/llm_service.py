from groq import Groq
from backend.config import GROQ_API_KEY
import json


class LLMService:
    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)

    def generate_response(self, prompt: str, model: str = "llama-3.1-8b-instant"):
        structured_prompt = f"""
You are an advanced AI Travel Planning System.

Generate a structured JSON travel plan.

Return ONLY valid JSON.
Do not include explanations.
Do not include markdown.

Required JSON format:

{{
  "destination": "",
  "duration_days": "",
  "itinerary": [
    {{
      "day": 1,
      "activities": [
        {{
          "time": "",
          "place": "",
          "description": ""
        }}
      ]
    }}
  ],
  "estimated_budget": "",
  "travel_tips": [],
  "alerts": []
}}

User request:
{prompt}
"""

        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a structured AI system."},
                {"role": "user", "content": structured_prompt}
            ],
            temperature=0.3,
        )

        raw_output = response.choices[0].message.content

        try:
            return json.loads(raw_output)
        except json.JSONDecodeError:
            return {
                "error": "Invalid JSON returned by LLM",
                "raw_output": raw_output
            }