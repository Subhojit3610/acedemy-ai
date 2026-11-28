from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
from app.core.models import Message

class UserCreate(BaseModel):
    username: str
    role: str
    email: EmailStr
    password: str


class UserVerify(BaseModel):
    username: str
    password: str


class LectureCreate(BaseModel):
    week_id: int
    lecture_name: str
    transcript_content: Optional[str] = None
    video_url: Optional[str] = None

class LectureResponse(LectureCreate):
    id: int
    week_id: int
    lecture_name: str
    transcript_content: Optional[str] = None
    video_url: Optional[str] = None

    class Config:
        orm_mode = True


class MCQOptionSchema(BaseModel):
    id: int
    week_id: int
    question_id: int
    option: str

    class Config:
        from_attributes = True  
        
class MCQOptionResponse(BaseModel):
    id: int
    option: str

class OptionModel(BaseModel):
    id: int
    text: str

class MCQQuestionResponse(BaseModel):
    id: int
    question: str
    correct_option: int
    week_id: int
    lecture_id: Optional[int]
    assignment_type: Optional[str]  # This will be populated from assignment_type
    mcq_options: List[MCQOptionResponse]

    class Config:
        from_attributes = True

class TestCaseResponse(BaseModel):
    id: int
    sample_input: str
    sample_output: str

class QuestionResponse(BaseModel):
    id: int
    question: str
    test_cases: List[TestCaseResponse]

class CourseResponseSchema(BaseModel):
    id: int
    course_name: str
    user_id: int

    class Config:
        from_attributes = True


class SupportTicketCreate(BaseModel): 
    description: str
    priority: str
    status: str
    category: str
    subject: str    

class TopicCreate(BaseModel):
    user_id: int
    topic_name: str


class ConversationResponse(BaseModel):
    id: int
    sender: str
    message: str
    timestamp: str  
    is_user_message: bool
    conversation_id: int
    user_id: int

    @classmethod
    def from_orm(cls, message: Message):
        return cls(
            id=message.id,
            sender=message.sender,
            message=message.message,
            timestamp=message.timestamp.isoformat(),
            is_user_message=message.is_user_message,
            conversation_id=message.conversation_id,
            user_id=message.user_id,
        )

    class Config:
        orm_mode = True

class TopicResponse(BaseModel):
    id: int
    topic: str  
    created_at: datetime

    class Config:
        from_attributes = True  

class UserResponseCreate(BaseModel):
    question_id: int
    response_id: int
    
class ConceptRequest(BaseModel):
    assignment_question: str
    correct_answer: str

class ConceptResponse(BaseModel):
    core_concept: str