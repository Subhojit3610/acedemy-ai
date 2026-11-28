from fastapi import APIRouter, HTTPException
from app.agents.concept_identifier_agent import ConceptIdentifierAgent
from app.core.schemas import ConceptRequest, ConceptResponse

router = APIRouter()
concept_identifier_agent = ConceptIdentifierAgent()

@router.post("/identify-concept", response_model=ConceptResponse)
def identify_concept(request: ConceptRequest):
    try:
        core_concept = concept_identifier_agent.identify_concept(request.assignment_question, request.correct_answer)
        # Format the response to include "Core Concept: " prefix
        formatted_concept = f"Core Concept: {core_concept}"
        return ConceptResponse(core_concept=formatted_concept)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error identifying concept: {str(e)}")