from backend.services.embedding_service import EmbeddingService
import numpy as np


class RankingAgent:
    def __init__(self):
        self.embedder = EmbeddingService()

    def cosine_similarity(self, v1, v2):
        v1 = np.array(v1)
        v2 = np.array(v2)
        return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-8)

    def rank_itinerary(self, itinerary: dict, profile: dict):

        preferred = profile.get("preferred_places", [])
        disliked = profile.get("disliked_places", [])

        if not preferred and not disliked:
            return itinerary

        for day in itinerary.get("itinerary", []):
            for activity in day.get("activities", []):

                text = activity["place"] + " " + activity["description"]
                activity_embedding = self.embedder.embed(text)

                score = 0

                # Boost preferred similarity
                for p in preferred:
                    p_emb = self.embedder.embed(p)
                    score += self.cosine_similarity(activity_embedding, p_emb)

                # Penalize disliked similarity
                for d in disliked:
                    d_emb = self.embedder.embed(d)
                    score -= self.cosine_similarity(activity_embedding, d_emb)

                activity["score"] = float(score)

            # Sort activities by score
            day["activities"].sort(key=lambda x: x["score"], reverse=True)

        return itinerary
    
    
    
    def rank_plan_level(
        self,
        itinerary: dict,
        budget_analysis: dict,
        weather_analysis: dict,
        profile: dict
    ):
        score = 0

        # 🔹 1. Budget impact (40%)
        if budget_analysis.get("within_budget"):
            score += 40
        else:
            score += 10

        # 🔹 2. Weather suitability (20%)
        temp = weather_analysis.get("weather", {}).get("temperature", 25)
        if 18 <= temp <= 32:
            score += 20
        else:
            score += 8

        # 🔹 3. Profile alignment (25%)
        preferred = profile.get("preferred_places", [])
        if preferred:
            score += 20
        else:
            score += 10

        # 🔹 4. Structural quality (15%)
        days = len(itinerary.get("itinerary", []))
        if days >= 2:
            score += 15
        else:
            score += 5

        if score >= 85:
            rank = "Highly Recommended"
        elif score >= 65:
            rank = "Recommended"
        else:
            rank = "Consider Alternatives"

        return {
            "plan_score": score,
            "plan_rank": rank
        }