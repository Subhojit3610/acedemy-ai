from datetime import date
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.agents.study_planner_agent import StudyPlan, StudyPlannerAgent
from app.core.database import get_db
from app.services.study_planner_service import StudyPlannerService

router = APIRouter()
_agent: Optional[StudyPlannerAgent] = None
service = StudyPlannerService()


def get_agent() -> StudyPlannerAgent:
    global _agent
    if _agent is None:
        _agent = StudyPlannerAgent()
    return _agent


class StudyPlanRequest(BaseModel):
    subject: str = Field(..., min_length=1)
    difficulty: Literal["beginner", "intermediate", "advanced"] = "intermediate"
    priority: Literal["low", "medium", "high"] = "medium"
    due_date: date
    hours_per_day: float = Field(2, gt=0, le=12)
    week_id: Optional[int] = None


@router.post("/study-planner", response_model=StudyPlan)
def create_study_plan(request: StudyPlanRequest, db: Session = Depends(get_db)):
    """Generate a day-by-day study plan from the student's inputs and course content."""
    if request.due_date < date.today():
        raise HTTPException(status_code=400, detail="Due date cannot be in the past.")

    lecture_titles = service.get_lecture_titles(db, request.week_id)
    related_content = service.get_related_content(request.subject)

    try:
        return get_agent().create_plan(
            subject=request.subject,
            difficulty=request.difficulty,
            priority=request.priority,
            due_date=request.due_date,
            hours_per_day=request.hours_per_day,
            lecture_titles=lecture_titles,
            related_content=related_content,
        )
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not create study plan: {e}")
