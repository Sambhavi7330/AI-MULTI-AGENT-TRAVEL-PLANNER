class HotelAgent:

    city_hotel_cost = {
        "goa": 4000,
        "hyderabad": 2500,
        "gokarna": 2000,
        "kerala": 3500
    }

    def estimate_hotel_cost(self, destination, days, people):

        base = self.city_hotel_cost.get(destination.lower(), 2500)

        # Assume 2 people per room
        rooms = max(1, people // 2)

        total_cost = base * rooms * days

        return {
            "hotel_cost": total_cost,
            "rooms_required": rooms,
            "cost_per_night": base
        }