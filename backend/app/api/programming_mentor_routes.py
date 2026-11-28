from fastapi import APIRouter, HTTPException
from app.agents.programming_mentor_agent import ProgrammingMentorAgent

router = APIRouter()
programming_mentor_agent = ProgrammingMentorAgent()

@router.post("/programming-mentor")
def get_code_feedback(request: dict):
    """
    API Endpoint to analyze and optimize student solutions.
    Expects JSON input: { "coding_question": "text", "student_code": "text" }
    """
    try:
        coding_question = request.get("coding_question", "")
        student_code = request.get("student_code", "")

        if not coding_question or not student_code:
            raise HTTPException(status_code=400, detail="Coding question and student code are required.")

        feedback = programming_mentor_agent.evaluate_optimized_solution(coding_question, student_code)
        return {"optimization_feedback": feedback}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
