from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.core.schemas import QuestionResponse
from app.core.models import CodingQuestion, CodingTestCase
from app.core.database import get_db  
import subprocess
import tempfile
import os
import json
import re
from app.agents.programming_mentor_agent import ProgrammingMentorAgent

router = APIRouter()

@router.get("/coding-questions/{week_id}", response_model=List[QuestionResponse])
def get_questions_with_test_cases(week_id: int, db: Session = Depends(get_db)):
    questions = (
        db.query(CodingQuestion)
        .filter(CodingQuestion.week_id == week_id)
        .all()
    )

    response_data = []
    for question in questions:
        test_cases = (
            db.query(CodingTestCase)
            .filter(CodingTestCase.coding_id == question.id)
            .all()
        )

        response_data.append({
            "id": question.id,
            "question": question.question,
            "test_cases": [
                {"id": tc.id, "sample_input": tc.sample_input, "sample_output": tc.sample_output}
                for tc in test_cases
            ]
        })

    return response_data

@router.post("/evaluate-code")
async def evaluate_code(
    data: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db)
):
    """
    Evaluate submitted Python code against test cases.
    
    - data.code: The Python code submitted by the student
    - data.questionId: The ID of the coding question
    - data.testOnly: If True, only run public test cases. If False, run all test cases.
    """
    try:
        code = data.get("code", "")
        question_id = data.get("questionId")
        test_only = data.get("testOnly", True)
        
        # Validate inputs
        if not code:
            raise HTTPException(status_code=400, detail="No code provided")
        if not question_id:
            raise HTTPException(status_code=400, detail="No question ID provided")
        
        # Get the question and its test cases
        question = db.query(CodingQuestion).filter(CodingQuestion.id == question_id).first()
        if not question:
            raise HTTPException(status_code=404, detail=f"Question with ID {question_id} not found")
        
        test_cases = db.query(CodingTestCase).filter(CodingTestCase.coding_id == question_id).all()
        if not test_cases:
            raise HTTPException(status_code=404, detail="No test cases found for this question")
        
        # For test mode, use only public test cases (first 2 for demonstration)
        # In a real application, you would have a field in the database to mark public test cases
        public_test_cases = test_cases[:2]  # Consider first 2 as public
        private_test_cases = test_cases[2:] if not test_only else []
        
        # Process test cases
        results = {
            "public": [],
            "private": []
        }
        
        for test_case_type, test_cases_list in [("public", public_test_cases), ("private", private_test_cases)]:
            if test_cases_list:
                for tc in test_cases_list:
                    try:
                        # Create a temporary file with the code
                        with tempfile.NamedTemporaryFile(suffix='.py', delete=False) as f:
                            # Add test code to call the solution function with the test input
                            test_code = f"""
{code}

# Test with the provided input
if __name__ == "__main__":
    # Convert input string to the appropriate Python object
    try:
        test_input = {tc.sample_input}
        result = solution(test_input)
        print(result)
    except Exception as e:
        print(f"Error during execution: {{e}}")
"""
                            f.write(test_code.encode())
                            temp_file_name = f.name
                        
                        # Execute the code using subprocess with a timeout
                        result = subprocess.run(
                            ["python", temp_file_name],
                            capture_output=True,
                            text=True,
                            timeout=5  # 5 second timeout
                        )
                        
                        # Get the output (strip to remove leading/trailing whitespace)
                        output = result.stdout.strip()
                        
                        # If there was an error, include stderr in the output
                        if result.returncode != 0:
                            output = f"Error: {result.stderr}"
                        
                        # Determine if the test passed by comparing with expected output
                        # Convert expected output to string for comparison
                        expected = str(eval(tc.sample_output)) if tc.sample_output.startswith("[") or tc.sample_output.isdigit() else tc.sample_output
                        print(expected)
                        print(str(output).lower())
                        passed = str(output).lower() == str(expected).lower()
                        
                        results[test_case_type].append({
                            "input": tc.sample_input,
                            "expected": expected,
                            "result": output,
                            "passed": passed
                        })
                        
                        # Clean up the temporary file
                        os.unlink(temp_file_name)
                        
                    except subprocess.TimeoutExpired:
                        results[test_case_type].append({
                            "input": tc.sample_input,
                            "expected": tc.sample_output,
                            "result": "Execution timed out",
                            "passed": False
                        })
                    except Exception as e:
                        results[test_case_type].append({
                            "input": tc.sample_input,
                            "expected": tc.sample_output,
                            "result": f"Error: {str(e)}",
                            "passed": False
                        })
        
        # Generate output message
        output = "Code executed successfully."
        if results["public"] and any(not tc["passed"] for tc in results["public"]):
            output = "Some public test cases failed."
        
        if not test_only and results["private"] and any(not tc["passed"] for tc in results["private"]):
            output += " Some private test cases failed."
            
        return {
            "output": output,
            "testCases": results
        }
        
    except Exception as e:
        # Handle any unexpected errors
        return {"output": f"Error: {str(e)}", "testCases": {"public": [], "private": []}}

@router.post("/ai/code-tips")
async def get_ai_code_tips(
    data: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db)
):
    """
    Generate AI tips for code improvement using the ProgrammingMentorAgent.
    
    - data.code: The Python code to analyze
    - data.questionId: The ID of the coding question
    """
    try:
        code = data.get("code", "")
        question_id = data.get("questionId")
        
        # Validate inputs
        if not code:
            raise HTTPException(status_code=400, detail="No code provided")
        if not question_id:
            raise HTTPException(status_code=400, detail="No question ID provided")
        
        # Get the question details
        question = db.query(CodingQuestion).filter(CodingQuestion.id == question_id).first()
        if not question:
            raise HTTPException(status_code=404, detail=f"Question with ID {question_id} not found")
        
        # Initialize the Programming Mentor Agent
        mentor = ProgrammingMentorAgent()
        
        # Get AI-generated feedback using the mentor agent
        feedback = mentor.evaluate_optimized_solution(
            coding_question=question.question,
            student_code=code
        )
        
        # Convert the feedback into a list of tips by splitting on newlines or bullet points
        tips = []
        for line in feedback.split('\n'):
            line = line.strip()
            if line and (line.startswith('-') or line.startswith('*')):
                tips.append(line[1:].strip())
            elif line and len(line) > 10:  # Avoid very short lines
                tips.append(line)
        
        # Filter out empty tips and limit to a reasonable number
        tips = [tip for tip in tips if tip][:10]
        
        # If no specific tips were extracted, use the entire feedback as one tip
        if not tips and feedback.strip():
            tips = [feedback.strip()]
        
        # If still no tips, provide a generic response
        if not tips:
            tips = ["Your code looks good! No specific improvements needed."]
            
        return {
            "tips": tips
        }
        
    except Exception as e:
        # Handle any unexpected errors
        return {"tips": [f"Error analyzing code: {str(e)}"]}