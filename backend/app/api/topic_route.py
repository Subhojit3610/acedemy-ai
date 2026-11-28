from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.models import Conversation
from app.core.schemas import TopicCreate, TopicResponse
from typing import List


router = APIRouter()

@router.post("/topics")
def create_topic(topic_data: TopicCreate, db: Session = Depends(get_db)):
    """
    API Endpoint to create a new topic.
    Expects JSON input: { "user_id": int, "message": "str", "topic_id": "int" }
    """
    try:
        # Check if topic already exists for the user
        existing_topic = db.query(Conversation).filter(
            Conversation.user_id == topic_data.user_id,
            Conversation.topic == topic_data.topic_name
        ).first()
        if existing_topic:
            raise HTTPException(status_code=400, detail="Topic already exists for this user.")

        # Create new topic
        new_topic = Conversation(user_id=topic_data.user_id, topic=topic_data.topic_name)
        db.add(new_topic)
        db.commit()
        db.refresh(new_topic)

        return {"message": "Topic created successfully", "topic_id": new_topic.id, "topic_name": new_topic.topic}
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/topics/{user_id}", response_model=List[TopicResponse])
def get_topics(user_id: int, db: Session = Depends(get_db)):
    """
    Fetch all topic names with their creation dates for a specific user.
    """
    try:
        topics = db.query(Conversation).filter(
            Conversation.user_id == user_id
        ).order_by(Conversation.created_at.desc()).all()

        if not topics:
            raise HTTPException(status_code=404, detail="No topics found for this user.")

        return topics  
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


