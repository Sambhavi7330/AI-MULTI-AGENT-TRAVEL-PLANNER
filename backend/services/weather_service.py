import requests
from backend.config import OPENWEATHER_API_KEY


class WeatherService:
    def get_weather(self, city: str):
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"

        response = requests.get(url)

        if response.status_code != 200:
            return {"error": "Unable to fetch weather"}

        data = response.json()

        return {
            "temperature": data["main"]["temp"],
            "condition": data["weather"][0]["main"],
            "description": data["weather"][0]["description"]
        }