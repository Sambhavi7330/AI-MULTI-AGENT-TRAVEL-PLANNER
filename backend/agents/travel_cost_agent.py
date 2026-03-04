class TravelCostAgent:

    def __init__(self):

        # City price multiplier (can expand later)
        self.city_multiplier = {
            "Goa": 1.4,
            "Mumbai": 1.5,
            "Bangalore": 1.3,
            "Hyderabad": 1.1,
            "Hampi": 0.8,
            "Varanasi": 0.9
        }

    # ==================================================
    # 🔹 Extract Real Flight Price
    # ==================================================
    def extract_flight_price(self, flight_data, people):

        try:
            offers = flight_data.get("data", [])
            if not offers:
                return 0

            # Take first offer
            price = float(offers[0]["price"]["grandTotal"])
            return price * people

        except Exception:
            return 0

    # ==================================================
    # 🔹 Extract Real Hotel Avg Price
    # ==================================================
    def extract_hotel_price(self, hotel_data, days):

        try:
            hotels = hotel_data.get("data", [])
            if not hotels:
                return 0

            total = 0
            count = 0

            for hotel in hotels[:3]:  # average first 3 offers
                price = float(hotel["offers"][0]["price"]["total"])
                total += price
                count += 1

            if count == 0:
                return 0

            avg_per_stay = total / count
            return avg_per_stay

        except Exception:
            return 0

    # ==================================================
    # 🔹 MAIN COST CALCULATION
    # ==================================================
    def calculate_total_cost(
        self,
        destination,
        days,
        people,
        hotel_api_data=None,
        flight_api_data=None,
        include_flights=True,
        include_hotels=True,
        include_local_transport=True,
        travel_mode="flight"
    ):

        # ------------------------------------------------
        # Base Costs
        # ------------------------------------------------
        food_cost = 800 * people * days
        local_transport = 400 * people * days if include_local_transport else 0

        # ------------------------------------------------
        # Real Flight Cost
        # ------------------------------------------------
        if include_flights and travel_mode == "flight":
            flight_cost = self.extract_flight_price(flight_api_data, people)
            if flight_cost == 0:
                flight_cost = 3500 * people  # fallback
        else:
            flight_cost = 0

        # ------------------------------------------------
        # Train Option
        # ------------------------------------------------
        if travel_mode == "train":
            flight_cost = 1200 * people  # Approx train pricing

        # ------------------------------------------------
        # Real Hotel Cost
        # ------------------------------------------------
        if include_hotels:
            hotel_cost = self.extract_hotel_price(hotel_api_data, days)
            if hotel_cost == 0:
                hotel_cost = 2500 * days  # fallback
        else:
            hotel_cost = 0

        # ------------------------------------------------
        # City Multiplier
        # ------------------------------------------------
        multiplier = self.city_multiplier.get(destination, 1.0)

        total_cost = (
            (food_cost + local_transport + flight_cost + hotel_cost)
            * multiplier
        )

        per_person = total_cost / max(people, 1)

        # ------------------------------------------------
        # Budget Tier
        # ------------------------------------------------
        if per_person < 2000:
            tier = "Budget"
        elif per_person <= 5000:
            tier = "Standard"
        else:
            tier = "Luxury"

        return {
            "destination": destination,
            "days": days,
            "people": people,
            "food_cost": food_cost,
            "local_transport": local_transport,
            "flight_or_train_cost": flight_cost,
            "hotel_cost": hotel_cost,
            "city_multiplier": multiplier,
            "total_cost": round(total_cost, 2),
            "per_person_cost": round(per_person, 2),
            "budget_tier": tier
        }