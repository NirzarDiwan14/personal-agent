from pathlib import Path
from functools import lru_cache

from langchain_mistralai import ChatMistralAI
from langchain_groq import ChatGroq
from dotenv import load_dotenv


def _load_env():
    ENV_PATH = Path(__file__).resolve().parents[2] / ".env"

    if load_dotenv(ENV_PATH):
        print(f"Loaded environment variables from {ENV_PATH}.")
    else:
        print(f"No .env file found at {ENV_PATH}.")


@lru_cache
def get_llm():
    _load_env()

    return ChatMistralAI(
        model="mistral-small-latest",
        temperature=0.3,
    )
@lru_cache
def get_llm_groq():
    _load_env()

    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
    )