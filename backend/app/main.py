from fastapi import FastAPI
from app.api import programming_mentor_routes
from app.api import practice_evaluator_routes
from app.api import resource_recommender_routes
from app.api import conversation_memory_routes
from app.api import create_user_route
from app.api import lecture_route
from app.api import mcq_routes
from app.api import coding_question_route
from app.api import course_route
from fastapi.middleware.cors import CORSMiddleware
from app.api import support_ticket_route
from app.api import topic_route
from app.api import conversation_route
from app.api import file_route
from app.api.content_summarizer_routes import router as summarizer_router
from app.api import support_assistant_routes
from app.api import concept_identifier_route
from app.api import study_planner_routes


app = FastAPI()

app.include_router(file_route.router, prefix="/api")
app.include_router(programming_mentor_routes.router, prefix="/api")
app.include_router(practice_evaluator_routes.router, prefix="/api")
app.include_router(resource_recommender_routes.router, prefix='/api')
app.include_router(conversation_memory_routes.router, prefix="/api")
app.include_router(create_user_route.router, prefix='/api')
app.include_router(lecture_route.router, prefix='/api')
app.include_router(mcq_routes.router, prefix='/api')
app.include_router(coding_question_route.router, prefix='/api')
app.include_router(course_route.router, prefix='/api')
app.include_router(support_ticket_route.router, prefix='/api')
app.include_router(topic_route.router, prefix='/api')
app.include_router(conversation_route.router, prefix='/api')
app.include_router(support_assistant_routes.router, prefix="/api")
app.include_router(concept_identifier_route.router, prefix="/api")
app.include_router(study_planner_routes.router, prefix="/api")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Use ["http://localhost:5173"] for Vue local dev (Vite default)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)
app.include_router(summarizer_router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Welcome to the AI Guidance Agent!"}


