import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

AZURE_ENDPOINT = os.getenv("AZURE_ENDPOINT")
AZURE_KEY = os.getenv("AZURE_KEY")

GOOGLE_CREDS_PATH = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
GOOGLE_PROCESSOR_ID = os.getenv("GOOGLE_PROCESSOR_ID")
GOOGLE_PROJECT_ID = os.getenv("GOOGLE_PROJECT_ID")
GOOGLE_LOCATION = os.getenv("GOOGLE_LOCATION")

# Database
DATABASE_URL = os.getenv("DATABASE_URL")

# pgvector
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM", "1536"))
