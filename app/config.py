import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

DATA_PATH = BASE_DIR / os.getenv(
    "DATA_PATH",
    "data/AI_Intern_support_tickets.xlsx"
)

DB_PATH = BASE_DIR / os.getenv(
    "DB_PATH",
    "data/supportiq.duckdb"
)