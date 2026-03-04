import uuid
import json
from backend.services.embedding_service import EmbeddingService
from backend.memory.vector_store import VectorStore


class MemoryAgent:
    def __init__(self):
        self.embedder = EmbeddingService()
        self.vector_store = VectorStore()

    # ---------------------------------------------------
    # 🔹 Store Travel Plan
    # ---------------------------------------------------
    def store_plan(self, user: str, plan: dict):
        text_representation = json.dumps(plan)

        embedding = self.embedder.embed(text_representation)

        self.vector_store.add(
            id=str(uuid.uuid4()),
            embedding=embedding,
            metadata={
                "user": user,
                "type": "travel_plan",
                "content": text_representation
            }
        )

    # ---------------------------------------------------
    # 🔹 Retrieve Similar Context
    # ---------------------------------------------------
    def retrieve_similar(self, query: str):
        embedding = self.embedder.embed(query)
        results = self.vector_store.search(embedding)
        return results

    # ---------------------------------------------------
    # 🔹 Get Last Plan for Real-Time Modification
    # ---------------------------------------------------
    def get_last_plan(self, user: str):
        """
        Retrieves the most recent stored travel plan
        for modification purposes.
        """

        results = self.retrieve_similar(f"travel_plan for {user}")

        try:
            # Get first result
            metadata = results["metadatas"][0][0]
            content = metadata.get("content")
            return content
        except Exception:
            return None