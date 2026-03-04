import uuid
from backend.agents.profile_agent import ProfileAgent


class FeedbackAgent:
    def __init__(self, memory):
        self.memory = memory
        self.profile_agent = ProfileAgent()

    def store_feedback(self, user: str, feedback: dict):

        destination = feedback.get("destination", "unknown")

        feedback_text = f"""
USER_FEEDBACK for {user} and {destination}

Rating: {feedback.get("rating")}
Liked: {feedback.get("liked_places")}
Disliked: {feedback.get("disliked_places")}
"""

        # 🔹 Generate embedding
        embedding = self.memory.embedder.embed(feedback_text)

        # 🔹 Store in vector DB
        self.memory.vector_store.add(
            id=str(uuid.uuid4()),
            embedding=embedding,
            metadata={
                "type": "feedback",
                "user": user,
                "destination": destination,
                "content": feedback_text
            }
        )

        # 🔹 Update Long-Term Profile
        self.profile_agent.update_profile(user, feedback)