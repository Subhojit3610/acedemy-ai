from fastapi import APIRouter, HTTPException
from app.agents.resource_recommender_agent import ResourceRecommenderAgent

router = APIRouter()
resource_recommender_agent = ResourceRecommenderAgent()

@router.post("/resource-recommender")
def get_recommended_resources(request: dict):
    try:
        user_id = request.get("user_id")
        topic_id = request.get("topic_id")
        query = request.get("query", "")

        if not user_id or not topic_id or not query:
            raise HTTPException(status_code=400, detail="user_id, topic_id, and query are required.")

        output = resource_recommender_agent.retrieve_recommended_resource_from_query(user_id, query, topic_id)
        return {"result": output}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
