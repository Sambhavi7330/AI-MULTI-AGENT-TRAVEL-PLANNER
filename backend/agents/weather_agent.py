from backend.services.weather_service import WeatherService


class WeatherAgent:
    def __init__(self):
        self.weather_service = WeatherService()

    def analyze_weather(self, destination: str):
        weather = self.weather_service.get_weather(destination)

        if "error" in weather:
            return {"weather_alert": "Weather data unavailable"}

        alerts = []

        if weather["temperature"] > 38:
            alerts.append("Extreme heat detected. Schedule outdoor activities early morning or evening.")

        if weather["condition"].lower() in ["rain", "thunderstorm"]:
            alerts.append("Rain expected. Include indoor attractions.")

        return {
            "weather": weather,
            "weather_alerts": alerts
        }