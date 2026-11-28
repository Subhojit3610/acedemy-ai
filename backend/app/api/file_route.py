from fastapi import APIRouter, HTTPException
from app.agents.file import get_file_selector

router = APIRouter()

@router.post("/file-selector")
def select_relevant_files(request: dict):
    """
    API Endpoint to fetch relevant files from the GitHub repository based on a bug description.
    Expects JSON input: { "bug_description": "text" }
    """
    try:
        bug_description = request.get("bug_description", "")
        
        if not bug_description:
            raise HTTPException(status_code=400, detail="Bug description is required.")
        
        relevant_files = get_file_selector().select_relevant_files(bug_description)
        return {"relevant_files": relevant_files}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
