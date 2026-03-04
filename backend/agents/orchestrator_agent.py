from backend.agents.profile_agent import ProfileAgent
from backend.agents.video_agent import VideoAgent
from backend.agents.ranking_agent import RankingAgent
from backend.agents.multicity_agent import MultiCityAgent
from backend.agents.hotel_agent import HotelAgent
from backend.agents.travel_cost_agent import TravelCostAgent
from backend.services.amadeus_service import AmadeusService
from backend.utils.city_codes import get_city_code


class OrchestratorAgent:
    def __init__(self, memory, weather_agent, alternative_agent, budget_agent, crew):
        self.memory = memory
        self.weather_agent = weather_agent
        self.alternative_agent = alternative_agent
        self.budget_agent = budget_agent
        self.crew = crew

        self.multicity_agent = MultiCityAgent()
        self.profile_agent = ProfileAgent()
        self.video_agent = VideoAgent()
        self.ranking_agent = RankingAgent()
        self.hotel_agent = HotelAgent()
        self.travel_cost_agent = TravelCostAgent()
        self.amadeus_service = AmadeusService()

    def run(self, request: dict, user: str):

        destination = request.get("destination", "Hyderabad")
        days = request.get("duration_days", 2)
        budget = request.get("budget")
        people = request.get("number_of_people", 1)
        video_request = request.get("video_for")

        include_hotels = request.get("include_hotels", True)
        include_flights = request.get("include_flights", True)
        include_local_transport = request.get("include_local_transport", True)
        travel_mode = request.get("travel_mode", "flight")

        # ==================================================
        # 1️⃣ VIDEO ROUTE
        # ==================================================
        if video_request:
            return {
                "type": "video_response",
                "video": self.video_agent.fetch_video(video_request)
            }

        # ==================================================
        # 2️⃣ CONTEXT
        # ==================================================
        weather = self.weather_agent.analyze_weather(destination)
        profile = self.profile_agent.get_profile(user)

        request["weather_context"] = weather
        request["user_profile"] = profile

        # ==================================================
        # 3️⃣ GENERATE BASE PLAN
        # ==================================================
        plan = self.crew.run(request)

        # ==================================================
        # 4️⃣ GET CORRECT CITY CODE
        # ==================================================
        city_code = get_city_code(destination)

        # ==================================================
        # 5️⃣ REAL HOTEL API (OPTIONAL)
        # ==================================================
        if include_hotels:
            try:
                real_hotels = self.amadeus_service.search_hotels(
                    city_code=city_code,
                    check_in="2025-07-01",
                    check_out="2025-07-03"
                )
                plan["real_hotels"] = real_hotels
            except Exception as e:
                plan["real_hotels_error"] = str(e)

        # ==================================================
        # 6️⃣ REAL FLIGHT API (OPTIONAL)
        # ==================================================
        if include_flights and travel_mode == "flight":
            try:
                real_flights = self.amadeus_service.search_flights(
                    origin="HYD",
                    destination=city_code,
                    departure_date="2025-07-01"
                )
                plan["real_flights"] = real_flights
            except Exception as e:
                plan["real_flights_error"] = str(e)

        # ==================================================
        # 7️⃣ COST CALCULATION (REAL DATA)
        # ==================================================
        cost_breakdown = self.travel_cost_agent.calculate_total_cost(
            destination=destination,
            days=days,
            people=people,
            hotel_api_data=plan.get("real_hotels"),
            flight_api_data=plan.get("real_flights"),
            include_flights=include_flights,
            include_hotels=include_hotels,
            include_local_transport=include_local_transport,
            travel_mode=travel_mode
        )

        plan["cost_breakdown"] = cost_breakdown

        # ==================================================
        # 8️⃣ BUDGET CHECK
        # ==================================================
        if budget:
            within_budget = cost_breakdown["total_cost"] <= budget
        else:
            within_budget = True

        plan["within_budget"] = within_budget

        # ==================================================
        # 9️⃣ PLAN RANKING
        # ==================================================
        ranking = self.ranking_agent.rank_plan_level(
            plan,
            {"within_budget": within_budget},
            weather,
            profile
        )

        plan["ranking"] = ranking
        plan["weather_analysis"] = weather
        plan["user_profile_used"] = profile

        # ==================================================
        # 🔟 STORE MEMORY
        # ==================================================
        self.memory.store_plan(user, plan)

        return plan