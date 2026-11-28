from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.models import Course
from app.core.schemas import CourseResponseSchema
from typing import List, Optional

router = APIRouter()

@router.get("/courses/{user_id}", response_model=list[CourseResponseSchema])
def get_courses_by_user(user_id: int, db: Session = Depends(get_db)):
    courses = db.query(Course).filter(Course.user_id == user_id).all()
    if not courses:
        raise HTTPException(status_code=404, detail="No courses found for this user.")
    return courses

@router.get("/courses/{course_id}")
def get_course_by_id(course_id: int, db: Session = Depends(get_db)):
    """
    Get a specific course by its ID.
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    
    if not course:
        raise HTTPException(status_code=404, detail=f"Course with ID {course_id} not found")
    
    return {
        "id": course.id,
        "course_name": course.course_name,
        "user_id": course.user_id
    }

@router.get("/courses")
def get_all_courses(db: Session = Depends(get_db)):
    """
    Get all courses
    """
    courses = db.query(Course).all()
    
    if not courses:
        return []
    
    return [{"id": course.id, "course_name": course.course_name} for course in courses]