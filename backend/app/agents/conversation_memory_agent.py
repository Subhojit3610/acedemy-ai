from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import SessionLocal
from app.core.models import User, Conversation, Message, MCQQuestion
from app.services.pinecone_service import PineconeService
from app.services.openai_service import OpenAIService
from app.core.config import config

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage


class ConversationAgent:
    def __init__(self):
        self.db: Session = SessionLocal()
        self.pinecone_service = PineconeService()
        self.openai_service = OpenAIService()
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5, openai_api_key=config.OPENAI_API_KEY)

    def process_message(self, user_id: int, message: str, topic_id: int, assignmentType: Optional[str] = None) -> str:
        """
        Process user message, retrieve relevant info from Pinecone, generate response, and store conversation.
        """
        try:
            # Validate if the topic exists for the given user
            topic = self.db.query(Conversation).filter(
                Conversation.id == topic_id, Conversation.user_id == user_id
            ).first()
            if not topic:
                raise HTTPException(status_code=400, detail="Invalid topic ID for this user.")

            # Retrieve or create a conversation for this user & topic
            conversation = self.db.query(Conversation).filter(
                Conversation.user_id == user_id, Conversation.id == topic_id
            ).order_by(Conversation.created_at.desc()).first()

            # Store the user message with topic_id
            message_entry = Message(
                conversation_id=conversation.id,
                sender="user",
                message=message,
                timestamp=datetime.utcnow(),
                is_user_message=True,
                user_id=user_id
            )
            self.db.add(message_entry)
            self.db.commit()

            # Retrieve past conversation history for this topic
            history = self.db.query(Message).filter(
                Message.conversation_id == conversation.id, Message.user_id == user_id
            ).order_by(Message.timestamp).all()

            # Convert history to structured format
            conversation_history = "\n".join([f"{msg.sender}: {msg.message}" for msg in history[-10:]])

            # Retrieve relevant knowledge from Pinecone based on topic
            relevant_data = self.pinecone_service.query_index_for_vector(message, namespace=f'topic_{topic_id}')
            context = "\n".join(relevant_data) if relevant_data else "No additional context available."

            # Retrieving GA Question from DB
            query = self.db.query(MCQQuestion).filter(
                MCQQuestion.week_id == 1,
                MCQQuestion.assignment_type == "ga"  
            ).all()

            questions = []

            # Add debug print for each question
            for q in query:
                questions.append(q.question)

            print(questions)

            prompt = (
                f"You are a helpful AI assistant engaging in an ongoing conversation.\n"
                f"### Topic: {topic.topic}\n"
                f"### Conversation History:\n{conversation_history}\n\n"
                f"### User Message:\n{message}\n\n"
                f"### Relevant Knowledge:\n{context}\n\n"
                f"### Do not give any solution to questions in this array: {questions}.\n"
                f"### Additionally, if the user's message contains a question and includes multiple options (e.g., 'Which of the following is correct? A, B, C, or D?'), do not answer.\n"
                f"### If the user's message is a direct question (even without options), avoid answering it directly. Instead, respond with general guidance, ask for clarification, or encourage independent thinking.\n"
                "### AI Response:"
            )


            response = self.llm.invoke([HumanMessage(content=prompt)])

            # Store assistant's response with topic_id
            response_entry = Message(
                conversation_id=conversation.id,
                user_id=user_id,
                sender="assistant",
                message=response.content,
                timestamp=datetime.utcnow(),
                is_user_message=False
            )
            self.db.add(response_entry)
            self.db.commit()

            return response.content

        except Exception as e:
            self.db.rollback()
            raise e
