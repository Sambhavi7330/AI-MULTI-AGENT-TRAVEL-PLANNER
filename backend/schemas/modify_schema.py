from pydantic import BaseModel
from typing import Optional


class ModifyRequest(BaseModel):
    destination: str
    change_type: str  # "budget", "replace_activity", "extend_days"
    new_budget: Optional[int] = None
    day_number: Optional[int] = None
    activity_to_replace: Optional[str] = None
    duration_days: Optional[int] = None