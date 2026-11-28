from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from app.agents.mtt_summarizer_agent import MTTSummarizerAgent
from typing import List, Optional, Dict

# MTT - Mother Tongue Transcriber
# Define a model for language data
class Language(BaseModel):
    code: str
    name: str

class LanguagesResponse(BaseModel):
    languages: List[Language]

# Define available languages (focusing on Indian languages as shown in the frontend code)
AVAILABLE_LANGUAGES = [
    {"code": "hi", "name": "Hindi"},
    {"code": "bn", "name": "Bengali"},
    {"code": "te", "name": "Telugu"},
    {"code": "ta", "name": "Tamil"},
    {"code": "mr", "name": "Marathi"},
    {"code": "gu", "name": "Gujarati"},
    {"code": "kn", "name": "Kannada"},
    {"code": "ml", "name": "Malayalam"}, 
]

# Create the router - proper declaration
router = APIRouter()
mtt_summarizer = MTTSummarizerAgent()

class TranslationRequest(BaseModel):
    transcript: str
    target_language: str

class TranslationResponse(BaseModel):
    translated_content: str

@router.get("/languages", response_model=LanguagesResponse)
async def get_available_languages():
    """
    Get a list of languages available for translation and mother tongue selection.
    Returns a list of language objects with code and name.
    """
    return {"languages": AVAILABLE_LANGUAGES}

@router.post("/mtt-summarizer", response_model=TranslationResponse)
def translate_transcript(request: TranslationRequest = Body(...)):
    try:
        # Use the MTT Summarizer Agent to translate the transcript
        translated_content = mtt_summarizer.retrieve_translated_transcript(
            request.transcript, request.target_language
        )
        
        return {"translated_content": translated_content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")

class SummaryRequest(BaseModel):
    transcript: str
    language: str = "English"

class SummaryResponse(BaseModel):
    summary: str
    language: str

@router.post("/lecture-summary", response_model=SummaryResponse)
def summarize_lecture(request: SummaryRequest = Body(...)):
    """Key-point summary of a lecture transcript in the student's chosen language."""
    if not request.transcript.strip():
        raise HTTPException(status_code=400, detail="Transcript is required.")
    try:
        summary = mtt_summarizer.summarize_transcript(request.transcript, request.language)
        return {"summary": summary, "language": request.language}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")

@router.get("/transcript-checker")
async def health_check():
    return {"status": "healthy", "service": "content-summarizer"}

