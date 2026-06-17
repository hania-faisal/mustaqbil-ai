import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise EnvironmentError("OPENAI_API_KEY environment variable is missing.")

MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "./vector_db")
DATA_DIRECTORY = os.getenv("DATA_DIRECTORY", "./data")
