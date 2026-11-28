from fastapi import APIRouter, HTTPException
from app.agents.conversation_memory_agent import ConversationAgent

router = APIRouter()
conversation_agent = ConversationAgent()

@router.post("/conversation")
def handle_conversation(request: dict):
    """
    API Endpoint to manage user conversation.
    Expects JSON input: { "user_id": int, "query": "str", "topic_id": "int" }
    """

    try:
        print("Request: ", request)
        user_id = request['user_id']
        message = request['query']
        topic_id = request['topic_id']

        if not user_id or not message or not topic_id:
            raise HTTPException(status_code=400, detail="User ID, topic_id and message are required.")

        response = conversation_agent.process_message(user_id, message, topic_id)
        return {"response": response}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

