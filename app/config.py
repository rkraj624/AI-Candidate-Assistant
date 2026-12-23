import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv("../../.env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found")

client = Groq(api_key=GROQ_API_KEY)

MODEL = "openai/gpt-oss-120b"