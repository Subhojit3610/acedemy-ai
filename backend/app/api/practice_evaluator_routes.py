from fastapi import APIRouter, HTTPException
from app.agents.practice_evaluator_agent import PracticeEvaluatorAgent

router = APIRouter()
practice_evaluator_agent = PracticeEvaluatorAgent()

@router.post("/evaluate-practice")
def evaluate_practice_submission(request: dict):
    """
    API Endpoint to evaluate multiple student practice assignments.
    Expects JSON input: { "submissions": [{ "assignment_question": "text", "correct_answer": "text", "student_answer": "text" }] }
    """
    try:
        submissions = request.get("submissions", [])

        if not submissions or not isinstance(submissions, list):
            raise HTTPException(status_code=400, detail="A list of submissions is required.")

        evaluation_results = []
        for submission in submissions:
            question = submission.get("assignment_question", "")
            correct_answer = submission.get("correct_answer", "")
            student_answer = submission.get("student_answer", "")

            if not question or not correct_answer or not student_answer:
                continue  # Skip incomplete entries

            evaluation = practice_evaluator_agent.evaluate_student_submission(question, correct_answer, student_answer)
            evaluation_results.append(evaluation)

        return {"evaluations": evaluation_results}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
