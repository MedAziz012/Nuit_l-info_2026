
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Load environment variables from project root
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")


# Initialize one reusable Gemini client
client = genai.Client(api_key=API_KEY)


def generate_text(prompt, system_instruction=None):
    """
    Generate a text response using Gemini.
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={
            "system_instruction": system_instruction
        } if system_instruction else None
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text
