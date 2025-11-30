import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent.parent

# Database settings
DATABASE_PATH = BASE_DIR / "data" / "telecom.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Document settings
DOCUMENTS_PATH = BASE_DIR / "data" / "documents"
VECTOR_STORE_PATH = BASE_DIR / "data" / "vector_store"

# OpenAI settings (load from environment)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# LLM settings
DEFAULT_MODEL = "gpt-3.5-turbo"
DEFAULT_TEMPERATURE = 0.1

# Vector store settings
EMBEDDING_MODEL = "text-embedding-ada-002"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Create necessary directories
VECTOR_STORE_PATH.mkdir(parents=True, exist_ok=True)
