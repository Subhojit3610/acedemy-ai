from fastapi import APIRouter, HTTPException
from app.agents.support_assistant_agent import BugFixingAgent
from app.agents.file import get_file_selector

router = APIRouter()
bug_fixing_agent = BugFixingAgent()

@router.post("/bug-fix-assistant")
def assist_with_bug_fix(request: dict):
    """
    API Endpoint to analyze and suggest fixes for reported bugs.
    Expects JSON input: { "bug_description": "text", "code_base": "text" }
    """
    try:
        try:
            bug_description = request.get("bug_description", "")
            
            if not bug_description:
                raise HTTPException(status_code=400, detail="Bug description is required.")
            
            relevant_files = get_file_selector().select_relevant_files(bug_description)

            print(relevant_files['file_contents'])
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
        
        bug_description = request.get("bug_description", "")
        # code_base = request.get("code_base", "")

        if not bug_description or not relevant_files:
            raise HTTPException(status_code=400, detail="Bug description and code snippet are required.")

        feedback = bug_fixing_agent.assist_admin(bug_description, relevant_files)
        return {"bug_fix_suggestions": feedback}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

