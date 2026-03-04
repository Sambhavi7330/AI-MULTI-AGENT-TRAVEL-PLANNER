from fastapi import FastAPI, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from backend.auth.routes import router as auth_router
from backend.auth.utils import get_current_user
from backend.crew.travel_crew import TravelCrew
from backend.agents.master_agent import MasterAgent
from backend.agents.feedback_agent import FeedbackAgent
from backend.agents.multimodal_agent import MultimodalAgent
from backend.schemas.plan_schema import PlanRequest
from backend.schemas.feedback_schema import FeedbackRequest
from backend.schemas.modify_schema import ModifyRequest
from backend.database import SessionLocal, engine, Base
from backend.models.plan_history import PlanHistory
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import shutil
import json
import datetime

app = FastAPI(
    title="AI Multi-Agent Travel Planner",
    version="2.0.0"
)

app.include_router(auth_router, prefix="/auth", tags=["Authentication"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

crew = TravelCrew()
master_agent = MasterAgent(crew)
multimodal_agent = MultimodalAgent()
feedback_agent = FeedbackAgent(master_agent.memory)

# =========================
# BASIC ROUTES
# =========================

@app.get("/")
def root():
    return {"message": "AI Travel Planner Running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

# =========================
# SUGGEST CITIES (Budget Based)
# =========================

@app.post("/suggest-cities")
def suggest_cities(data: dict):

    budget = data.get("budget", 0)

    all_cities = [
        {"name": "Hyderabad", "budget": 8000},
        {"name": "Goa", "budget": 12000},
        {"name": "Jaipur", "budget": 9000},
        {"name": "Delhi", "budget": 10000},
        {"name": "Manali", "budget": 15000}
    ]

    filtered = [c for c in all_cities if c["budget"] <= budget]

    return {"cities": filtered}


# =========================
# PLAN GENERATION
# =========================

@app.post("/plan")
async def generate_plan(
    request: PlanRequest,
    current_user: str = Depends(get_current_user)
):
    response = master_agent.execute(request.dict(), current_user)

    db = SessionLocal()

    history = PlanHistory(
        user_email=current_user,
        destination=request.destination,
        plan_data=json.dumps(response)
    )

    db.add(history)
    db.commit()
    db.close()

    return {
        "user": current_user,
        "result": response
    }


# =========================
# SAVE PLAN
# =========================

@app.post("/save-plan")
def save_plan(data: dict, current_user: str = Depends(get_current_user)):

    destination = data.get("destination")

    db = SessionLocal()

    history = PlanHistory(
        user_email=current_user,
        destination=destination,
        plan_data="Saved manually",
    )

    db.add(history)
    db.commit()
    db.close()

    return {"message": "Plan saved successfully"}


# =========================
# MODIFY PLAN
# =========================

@app.post("/modify")
async def modify_trip(
    request: ModifyRequest,
    current_user: str = Depends(get_current_user)
):
    updated_plan = master_agent.execute(request.dict(), current_user)

    return {
        "user": current_user,
        "modified_result": updated_plan
    }


# =========================
# HISTORY (Improved Format)
# =========================

@app.get("/history")
def get_history(current_user: str = Depends(get_current_user)):

    db = SessionLocal()

    plans = db.query(PlanHistory).filter(
        PlanHistory.user_email == current_user
    ).all()

    db.close()

    formatted = []

    for p in plans:
        try:
            parsed_plan = json.loads(p.plan_data)
        except:
            parsed_plan = p.plan_data

        formatted.append({
            "destination": p.destination,
            "plan_data": parsed_plan,
            "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        })

    return formatted


# =========================
# PDF EXPORT
# =========================

@app.post("/export-pdf")
def export_pdf(plan: dict, current_user: str = Depends(get_current_user)):

    file_path = f"travel_plan_{current_user}.pdf"

    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("<b>AI Travel Planner</b>", styles["Title"]))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph(f"<b>Destination:</b> {plan.get('destination')}", styles["Normal"]))
    elements.append(Spacer(1, 0.2 * inch))

    itinerary = plan.get("itinerary", [])

    if isinstance(itinerary, dict):
        itinerary = itinerary.get("itinerary", [])

    for day in itinerary:
        elements.append(Paragraph(f"<b>Day {day['day']}</b>", styles["Heading2"]))
        elements.append(Spacer(1, 0.1 * inch))

        for act in day["activities"]:
            elements.append(Paragraph(
                f"{act['time']} - {act['place']} ({act.get('description','')})",
                styles["Normal"]
            ))
            elements.append(Spacer(1, 0.1 * inch))

        elements.append(Spacer(1, 0.3 * inch))

    doc.build(elements)

    return FileResponse(file_path, media_type="application/pdf")

# =========================
# IMAGE ANALYSIS
# =========================

@app.post("/analyze-image")
async def analyze_image(file: UploadFile = File(...)):

    file_location = f"temp_{file.filename}"

    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result = multimodal_agent.analyze_image(file_location)

    return result


# =========================
# FEEDBACK (With Rating)
# =========================

@app.post("/feedback")
async def submit_feedback(
    feedback: FeedbackRequest,
    current_user: str = Depends(get_current_user)
):
    feedback_agent.store_feedback(current_user, feedback.dict())

    return {"message": "Feedback stored successfully"}