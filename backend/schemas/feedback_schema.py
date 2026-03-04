from pydantic import BaseModel
from typing import List

class FeedbackRequest(BaseModel):
    destination: str
    rating: int
    liked_places: List[str]
    disliked_places: List[str]