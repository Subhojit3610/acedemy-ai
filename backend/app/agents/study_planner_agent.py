import json
from datetime import date
from typing import List

from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, ValidationError

from app.core.config import config


class StudySession(BaseModel):
    time: str
    activity: str


class StudyDay(BaseModel):
    day: str
    sessions: List[StudySession]


class StudyPlan(BaseModel):
    schedule: List[StudyDay]
    recommendations: List[str]


class StudyPlannerAgent:
    """Builds a day-by-day study plan from the student's constraints and course content."""

    def __init__(self, llm=None):
        self.llm = llm or ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.3,
            openai_api_key=config.OPENAI_API_KEY,
            model_kwargs={"response_format": {"type": "json_object"}},
        )

    @staticmethod
    def build_prompt(subject, difficulty, priority, due_date, hours_per_day,
                     lecture_titles, related_content, today=None):
        today = today or date.today()
        days_left = max((due_date - today).days, 1)
        plan_days = min(days_left, 7)  # plan at most one week ahead

        lectures = "\n".join(f"- {t}" for t in lecture_titles) or "- (none listed)"
        context = "\n\n".join(related_content[:3]) or "(no textbook passages found)"

        return (
            "You are a study planner for an online degree course. "
            "Make a realistic study plan using only the course material below.\n\n"
            f"Subject / goal: {subject}\n"
            f"Student's level: {difficulty}\n"
            f"Priority: {priority}\n"
            f"Today: {today.isoformat()} | Due date: {due_date.isoformat()} ({days_left} days left)\n"
            f"Study time available: {hours_per_day} hours per day\n\n"
            f"Course lectures:\n{lectures}\n\n"
            f"Relevant textbook passages:\n{context}\n\n"
            "Rules:\n"
            f"- Plan exactly {plan_days} days, starting today. Name days like 'Day 1 (Mon)'.\n"
            f"- Total session time per day must not exceed {hours_per_day} hours.\n"
            "- Order topics from foundations to harder ones; put revision and practice before the due date.\n"
            "- Higher priority or advanced level means more practice sessions.\n"
            "- Give 3-5 short, specific recommendations.\n\n"
            'Return JSON only: {"schedule": [{"day": str, "sessions": '
            '[{"time": "e.g. 1h or 7-8 PM", "activity": str}]}], "recommendations": [str]}'
        )

    def create_plan(self, **kwargs) -> StudyPlan:
        prompt = self.build_prompt(**kwargs)
        response = self.llm.invoke([HumanMessage(content=prompt)])
        try:
            return StudyPlan(**json.loads(response.content))
        except (json.JSONDecodeError, ValidationError, TypeError) as e:
            raise ValueError(f"Study planner returned an invalid plan: {e}")
