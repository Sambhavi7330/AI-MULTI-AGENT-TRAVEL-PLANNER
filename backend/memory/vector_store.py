import chromadb
from chromadb.config import Settings


class VectorStore:
    def __init__(self):
        self.client = chromadb.Client(
            Settings(persist_directory="./chroma_db", anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection("travel_memory")

    def add(self, id: str, embedding: list, metadata: dict):
        self.collection.add(
            ids=[id],
            embeddings=[embedding],
            metadatas=[metadata]
        )

    def search(self, embedding: list, top_k: int = 3):
        return self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k
        )