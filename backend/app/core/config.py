import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
    INDEX_NAME = os.getenv("INDEX_NAME")
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
    GITHUB_REPO_URL = os.getenv("GITHUB_REPO_URL")
    JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
    JWT_EXPIRE_HOURS = int(os.getenv("JWT_EXPIRE_HOURS", "12"))


config = Config()
