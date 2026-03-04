import json
import os


class ProfileAgent:
    def __init__(self):
        self.profile_path = os.path.join(
            os.path.dirname(__file__),
            "profile_store.json"
        )

        if not os.path.exists(self.profile_path):
            with open(self.profile_path, "w") as f:
                json.dump({}, f)

    def load_profiles(self):
        with open(self.profile_path, "r") as f:
            return json.load(f)

    def save_profiles(self, profiles):
        with open(self.profile_path, "w") as f:
            json.dump(profiles, f, indent=4)

    def update_profile(self, user: str, feedback: dict):

        profiles = self.load_profiles()

        if user not in profiles:
            profiles[user] = {
                "preferred_places": [],
                "disliked_places": [],
                "avg_budget": 0,
                "preferred_style": "balanced",
                "travel_frequency": 0
            }

        rating = int(feedback.get("rating", 5))

        if rating >= 4:
            profiles[user]["preferred_places"].extend(
                feedback.get("liked_places", [])
            )
        else:
            profiles[user]["disliked_places"].extend(
                feedback.get("disliked_places", [])
            )

        profiles[user]["travel_frequency"] += 1

        self.save_profiles(profiles)

    def get_profile(self, user: str):
        profiles = self.load_profiles()
        return profiles.get(user, {})