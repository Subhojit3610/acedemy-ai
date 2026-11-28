from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.models import MCQQuestion, MCQOption, UserResponse
from app.core.database import get_db
from app.core.schemas import MCQQuestionResponse, UserResponseCreate
from typing import List, Optional

router = APIRouter()

@router.get("/mcq-questions/week/{week_id}", response_model=List[MCQQuestionResponse])
def get_mcq_questions_by_week(
    week_id: int, 
    assignmentType: Optional[str] = Query(None, description="Filter by 'pa' or 'ga'"),
    db: Session = Depends(get_db)
):
    # Base query
    query = db.query(MCQQuestion).filter(MCQQuestion.week_id == week_id)
    
    # Add assignment type filter if provided
    if assignmentType:
        print(f"Filtering by assignment type: {assignmentType}")  # Debug print
        query = query.filter(MCQQuestion.assignment_type == assignmentType)
    
    questions = query.all()
    print(f"Found {len(questions)} questions")  # Debug print
    
    if not questions:
        raise HTTPException(
            status_code=404, 
            detail=f"No MCQ questions found for week {week_id} with type {assignmentType if assignmentType else 'any'}"
        )

    # Add debug print for each question
    for q in questions:
        print(f"Question {q.id}: Type={q.assignment_type}, Week={q.week_id}")

    response = []
    for question in questions:
        # Get options for this question without week_id filter
        options = db.query(MCQOption).filter(
            MCQOption.question_id == question.id
        ).all()
        
        response.append({
            "id": question.id,
            "question": question.question,
            "correct_option": question.correct_option,
            "week_id": question.week_id,
            "lecture_id": question.lecture_id,
            "assignment_type": question.assignment_type,
            "mcq_options": [
                {
                    "id": opt.id,
                    "option": opt.option,
                    "week_id": opt.week_id,
                    "question_id": opt.question_id
                } for opt in options
            ]
        })
    
    return response

@router.post("/student_responses/{user_id}/{week_id}")
async def create_user_responses(
    user_id: int,
    week_id: int,
    responses: List[UserResponseCreate],
    db: Session = Depends(get_db)
):
    print(f"Received request - user_id: {user_id}, week_id: {week_id}")
    print(f"Responses: {responses}")
    
    try:
        # Delete existing responses
        db.query(UserResponse).filter(
            UserResponse.user_id == user_id,
            UserResponse.week_id == week_id
        ).delete(synchronize_session=False)
        
        # Create new responses
        for response in responses:
            new_response = UserResponse(
                question_id=response.question_id,
                response_id=response.response_id,
                user_id=user_id,
                week_id=week_id
            )
            db.add(new_response)
        
        db.commit()
        return {"status": "success", "message": "Responses saved successfully"}
        
    except Exception as e:
        db.rollback()
        print(f"Error processing request: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.get("/responses/{week_id}")
def get_responses_by_week(week_id: int, db: Session = Depends(get_db)):
    try:
        # Get all questions for this week first
        questions = db.query(MCQQuestion).filter(MCQQuestion.week_id == week_id).all()
        
        if not questions:
            raise HTTPException(
                status_code=404,
                detail=f"No questions found for week {week_id}"
            )
            
        # Get responses for this week
        responses = db.query(UserResponse).filter(UserResponse.week_id == week_id).all()
        
        result = {
            "week_id": week_id,
            "questions": []
        }
        
        # Organize data by questions with full option details
        for question in questions:
            options = db.query(MCQOption).filter(MCQOption.question_id == question.id).all()
            
            question_data = {
                "question_id": question.id,
                "question": question.question,
                "correct_option": question.correct_option,
                "options": [{"id": opt.id, "option": opt.option} for opt in options],
                "student_responses": []
            }
            
            # Add all responses for this question
            for response in responses:
                if response.question_id == question.id:
                    question_data["student_responses"].append({
                        "user_id": response.user_id,
                        "selected_option_id": response.response_id,
                        "option_index": next((i for i, opt in enumerate(options) if opt.id == response.response_id), None)
                    })
            
            result["questions"].append(question_data)
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving responses: {str(e)}"
        )

@router.get("/wrong-answers/{week_id}")
def get_wrong_answers_by_question(week_id: int, db: Session = Depends(get_db)):
    """
    Get the count of wrong answers for each question in a specific week,
    aggregated across all students.
    """
    # Get all questions for this week
    questions = db.query(MCQQuestion).filter(MCQQuestion.week_id == week_id).all()
    
    if not questions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No questions found for week {week_id}"
        )
    
    result = {
        "week_id": week_id,
        "questions": []
    }
    
    # Get all responses for this week
    responses = db.query(UserResponse).filter(UserResponse.week_id == week_id).all()
    
    # For each question, calculate the total number of wrong responses from all students
    for question in questions:
        # Generate a more descriptive question label for x-axis 
        question_label = f"Q{question.id}"
        
        # Initialize counters
        wrong_answer_count = 0
        total_response_count = 0
        
        # Count wrong answers for this question across all students
        for response in responses:
            if response.question_id == question.id:
                total_response_count += 1
                if response.response_id != question.correct_option:
                    wrong_answer_count += 1
        
        question_data = {
            "question_id": question.id,
            "question_text": question_label,
            "correct_option_id": question.correct_option,
            "wrong_answers": wrong_answer_count,
            "total_responses": total_response_count
        }
        
        result["questions"].append(question_data)
    
    return result
