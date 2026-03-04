class MultiCityAgent:

    def split_plan(
        self,
        primary_destination: str,
        secondary_destination: str,
        duration_days: int
    ):

        if duration_days <= 2:
            return {
                "use_split": False
            }

        primary_days = duration_days // 2
        secondary_days = duration_days - primary_days

        return {
            "use_split": True,
            "primary_destination": primary_destination,
            "primary_days": primary_days,
            "secondary_destination": secondary_destination,
            "secondary_days": secondary_days
        }