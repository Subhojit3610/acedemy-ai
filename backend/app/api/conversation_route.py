from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.models import Message
from app.core.schemas import ConversationResponse
from typing import List

router = APIRouter()

@router.get("/conversations/{user_id}/{topic_id}", response_model=List[ConversationResponse])
def get_conversations_by_user_and_topic(user_id: int, topic_id: int, db: Session = Depends(get_db)):
    """
    API Endcccpoint to fetch all conversations for a specific user and topic.
    """
    try:
        messages = (
            db.query(Message)
            .filter(Message.user_id == user_id, Message.conversation_id == topic_id)
            .order_by(Message.timestamp)
            .all()
        )
    
        if not messages:
            raise HTTPException(status_code=404, detail="No messages found for the given user and conversation.")

        response = [
            ConversationResponse(
                id=msg.id,
                sender=msg.sender,
                message=msg.message,
                timestamp=msg.timestamp.isoformat(),  
                is_user_message=msg.is_user_message,
                conversation_id=msg.conversation_id,
                user_id=msg.user_id,
            )
            for msg in messages
        ]

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

