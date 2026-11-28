from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.models import Lecture
from app.core.database import get_db
from app.core.schemas import LectureCreate, LectureResponse
from typing import List

router = APIRouter()

# Insert a new lecture
@router.post("/create-lecture", response_model=LectureResponse)
def create_lecture(lecture: LectureCreate, db: Session = Depends(get_db)):
    new_lecture = Lecture(**lecture.dict())
    db.add(new_lecture)
    db.commit()
    db.refresh(new_lecture)
    return new_lecture

# Fetch all lectures
@router.get("/get-lectures", response_model=List[LectureResponse])
def get_all_lectures(db: Session = Depends(get_db)):
    return db.query(Lecture).all()

# Fetch a lecture by ID
@router.get("/get-lecture/{lecture_id}", response_model=LectureResponse)
def get_lecture(lecture_id: int, db: Session = Depends(get_db)):
    lecture = db.query(Lecture).filter(Lecture.id == lecture_id).first()
    if not lecture:
        raise HTTPException(status_code=404, detail="Lecture not found")
    return lecture

# Fetch lectures by week_id
@router.get("/get-lecture/week/{week_id}", response_model=List[LectureResponse])
def get_lectures_by_week(week_id: int, db: Session = Depends(get_db)):
    lectures = db.query(Lecture).filter(Lecture.week_id == week_id).all()
    return lectures
