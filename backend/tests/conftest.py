import os

# Dummy settings so the app can be imported in tests without real credentials.
os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ.setdefault("PINECONE_API_KEY", "test-key")
os.environ.setdefault("INDEX_NAME", "test-index")
os.environ.setdefault("JWT_SECRET", "test-secret")
