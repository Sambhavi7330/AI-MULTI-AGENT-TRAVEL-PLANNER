from sqlalchemy import Column, Integer, String, Text
from backend.database import Base

class PlanHistory(Base):
    __tablename__ = "plan_history"

    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String, index=True)
    destination = Column(String)
    plan_data = Column(Text)