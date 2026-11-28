from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

from app.core.config import config
from app.core.database import SessionLocal
from app.core.models import Conversation, Message
from app.services.pinecone_service import PineconeService
from app.services.resource_recommender_service import ResourceRecommenderService
from app.services.logger_service import LoggerService

class ResourceRecommenderAgent:
    def __init__(self):
        self.db: Session = SessionLocal()
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5, openai_api_key=config.OPENAI_API_KEY)
        self.resource_recommender_service = ResourceRecommenderService()
        self.pinecone_service = PineconeService()
        self.logger_service = LoggerService()

    def retrieve_recommended_resource_from_query(self, user_id: int, query: str, topic_id: int):
        """
        Process user query, retrieve relevant info from Pinecone, generate response, and store conversation.
        """
        try:
            self.logger_service.info(f'Retrieving recommended resources for user query: {query}')
            
            # Validate if the topic exists for the given user
            topic = self.db.query(Conversation).filter(Conversation.id == topic_id, Conversation.user_id == user_id).first()
            if not topic:
                raise HTTPException(status_code=400, detail="Invalid topic ID for this user.")

            conversation = (
                self.db.query(Conversation)
                .filter(Conversation.user_id == user_id, Conversation.id == topic_id)
                .order_by(Conversation.created_at.desc())
                .first()
            )

            user_message_entry = Message(
                conversation_id=conversation.id,
                sender="user",
                message=query,
                timestamp=datetime.utcnow(),
                is_user_message=True,
                user_id=user_id
            )
            self.db.add(user_message_entry)
            self.db.commit()

            similarity_vector = self.pinecone_service.query_index_for_vector(query, 'algorithm_design_by_jon_kleinberg')

            prompt = self.resource_recommender_service.generate_prompt(query, similarity_vector)

            self.logger_service.info('Retrieving response from AI agent')
            response = self.llm.invoke([HumanMessage(content=prompt)])

            assistant_response_entry = Message(
                conversation_id=conversation.id,
                user_id=user_id,
                sender="assistant",
                message=response.content,
                timestamp=datetime.utcnow(),
                is_user_message=False
            )
            self.db.add(assistant_response_entry)
            self.db.commit()

            return response.content

        except Exception as e:
            self.db.rollback()
            self.logger_service.error(f"Error processing resource recommendation: {str(e)}")
            raise e
        finally:
            self.db.close()
