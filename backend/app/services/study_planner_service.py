import os
from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.models import Lecture
from app.services.logger_service import LoggerService
from app.services.pinecone_service import PineconeService

# Pinecone namespace holding the indexed course textbook
COURSE_NAMESPACE = os.getenv("COURSE_NAMESPACE", "algorithm_design_by_jon_kleinberg")


class StudyPlannerService:
    """Collects the course material a study plan should be built from."""

    def __init__(self):
        self.logger = LoggerService()
        self._pinecone: Optional[PineconeService] = None

    def get_lecture_titles(self, db: Session, week_id: Optional[int]) -> List[str]:
        """Lecture names for one week, or for all weeks if no week is given."""
        query = db.query(Lecture)
        if week_id is not None:
            query = query.filter(Lecture.week_id == week_id)
        return [lecture.lecture_name for lecture in query.order_by(Lecture.id).all()]

    def get_related_content(self, subject: str) -> List[str]:
        """Top matching passages from the course textbook (RAG retrieval)."""
        try:
            if self._pinecone is None:
                self._pinecone = PineconeService()
            return self._pinecone.query_index_for_vector(subject, COURSE_NAMESPACE) or []
        except Exception as e:
            # A plan can still be made from lecture titles alone
            self.logger.error(f"Study planner: Pinecone retrieval failed - {e}")
            return []
