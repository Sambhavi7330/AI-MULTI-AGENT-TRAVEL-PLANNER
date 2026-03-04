from datetime import datetime


class BudgetAgent:

    STATE_COST_INDEX = {
        "goa": 1.6,
        "mumbai": 1.7,
        "manali": 1.4,
        "ooty": 1.2,
        "hyderabad": 1.0,
        "delhi": 1.1,
        "gokarna": 1.1,
        "pondicherry": 1.2
    }

    FLIGHT_BASE_COST = {
        "goa": 4000,
        "mumbai": 5000,
        "manali": 4500,
        "ooty": 3000,
        "hyderabad": 2000,
        "delhi": 3500,
        "gokarna": 3000,
        "pondicherry": 2800
    }

    def get_season_multiplier(self):
        month = datetime.now().month

        if month in [11, 12, 1]:
            return 1.4  # Peak
        if month in [4, 5]:
            return 1.2  # Summer
        return 0.9  # Off season

    def classify_budget_tier(self, budget_per_person):
        if budget_per_person < 2000:
            return "Budget"
        elif 2000 <= budget_per_person <= 5000:
            return "Standard"
        return "Luxury"

    def optimize_budget(self, itinerary, total_budget, num_people=1, destination="hyderabad"):

        destination = destination.lower()
        days = len(itinerary.get("itinerary", []))

        state_multiplier = self.STATE_COST_INDEX.get(destination, 1.0)
        season_multiplier = self.get_season_multiplier()

        # Base values
        hotel_base = 2000
        food_base = 800
        transport_base = 400

        rooms_needed = (num_people // 2) + (num_people % 2)

        hotel_cost = hotel_base * state_multiplier * season_multiplier * rooms_needed * days
        food_cost = food_base * state_multiplier * num_people * days
        transport_cost = transport_base * num_people * days

        flight_cost = self.FLIGHT_BASE_COST.get(destination, 2500) * num_people

        total_estimated = hotel_cost + food_cost + transport_cost + flight_cost

        budget_per_person = 0
        tier = "Unknown"
        if total_budget:
            budget_per_person = total_budget / num_people
            tier = self.classify_budget_tier(budget_per_person)

        within_budget = True
        if total_budget:
            within_budget = total_estimated <= total_budget

        return {
            "destination": destination,
            "number_of_people": num_people,
            "rooms_required": rooms_needed,
            "season_multiplier": season_multiplier,
            "state_multiplier": state_multiplier,
            "budget_tier": tier,
            "budget_per_person": int(budget_per_person),
            "hotel_estimate": int(hotel_cost),
            "food_estimate": int(food_cost),
            "transport_estimate": int(transport_cost),
            "flight_estimate": int(flight_cost),
            "total_estimated_cost": int(total_estimated),
            "user_budget": total_budget,
            "within_budget": within_budget
        }