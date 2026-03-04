from pydantic import BaseModel
from typing import Optional


class PlanRequest(BaseModel):
    destination: str
    duration_days: int
    budget: Optional[int] = None
    number_of_people: Optional[int] = 1

    # 🔹 Optional travel components
    include_hotels: Optional[bool] = True
    include_flights: Optional[bool] = True
    include_local_transport: Optional[bool] = True

    # 🔹 NEW: Travel mode (flight / train / none)
    travel_mode: Optional[str] = "flight"