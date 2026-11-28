from typing import Optional
from sqlalchemy import Boolean, Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime
from pydantic import BaseModel


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    role = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    
    conversations = relationship("Conversation", back_populates="user") 
    messages = relationship("Message", back_populates="user")

class Conversation(Base):
    __tablename__ = "conversation"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    topic = Column(String, nullable=False)
    user = relationship("User", back_populates="conversations")  
    messages = relationship("Message", back_populates="conversation")

    def __repr__(self):
        return f"<Conversation(id={self.id}, topic={self.topic}, created_at={self.created_at})>"

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversation.id"))
    sender = Column(String, nullable=False) 
    message = Column(String, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    is_user_message = Column(Boolean, nullable=False, default=True)
    user_id = Column(Integer, ForeignKey("users.id"))

    user = relationship("User", back_populates="messages")
    conversation = relationship("Conversation", back_populates="messages")

    def __repr__(self):
        return f"<Message(id={self.id}, sender={self.sender}, message={self.message}, timestamp={self.timestamp})>"

class Lecture(Base):
    __tablename__ = "lectures"

    id = Column(Integer, primary_key=True, index=True)
    week_id = Column(Integer, ForeignKey("week.id"), nullable=False)
    lecture_name = Column(String, nullable=False)
    transcript_content = Column(Text, nullable=True)
    video_url = Column(String, nullable=True)

class Week(Base):
    __tablename__ = "week"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("course.id"), nullable=False)
    coding_questions = relationship("CodingQuestion", back_populates="week")

class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    course_name = Column(String, nullable=False)
    user_id = Column(Integer, nullable=False)

class MCQQuestion(Base):
    __tablename__ = "mcq_questions"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    correct_option = Column(Integer)
    lecture_id = Column(Integer, ForeignKey("lectures.id", ondelete="CASCADE"))
    week_id = Column(Integer)
    assignment_type = Column(String(255))  # Changed from 'ga/pa' to match new column name
    
    options = relationship("MCQOption", back_populates="question")

class MCQOption(Base):
    __tablename__ = "mcq_options"

    id = Column(Integer, primary_key=True)
    week_id = Column(Integer, nullable=False)
    option = Column(String(255))
    question_id = Column(Integer, ForeignKey("mcq_questions.id", ondelete="CASCADE"))
    
    question = relationship("MCQQuestion", back_populates="options")

class CodingQuestion(Base):
    __tablename__ = "coding_questions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    question = Column(String, nullable=False)
    week_id = Column(Integer, ForeignKey("week.id"), nullable=False)

    week = relationship("Week", back_populates="coding_questions")

    test_cases = relationship("CodingTestCase", back_populates="question", cascade="all, delete")


class CodingTestCase(Base):
    __tablename__ = "coding_test_cases"

    id = Column(Integer, primary_key=True, index=True)
    coding_id = Column(Integer, ForeignKey("coding_questions.id", ondelete="CASCADE"), nullable=False)
    sample_input = Column(String, nullable=False)
    sample_output = Column(String, nullable=False)

    question = relationship("CodingQuestion", back_populates="test_cases")

class SupportTicket(Base):
    __tablename__ = "bugs" 
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    subject = Column(String, nullable=False)
    description = Column(String)
    priority = Column(String)
    status = Column(String)
    category = Column(String)

class UserResponse(Base):
    __tablename__ = "student_response" 

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    question_id = Column(Integer, ForeignKey("mcq_questions.id", ondelete="CASCADE"), nullable=False)
    response_id = Column(Integer, ForeignKey("mcq_options.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, nullable=False) 
    week_id = Column(Integer, nullable=False)


class SupportTicketResponse(BaseModel):
    id: int
    subject: str
    description: str
    priority: str
    status: str
    category: str

    class Config:
        orm_mode = True  # This ensures compatibility with SQLAlchemy models