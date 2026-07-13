import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "gemma2-9b-it")


def get_llm(temperature: float = 0.2):
    """
    Returns a configured Groq chat model.
    gemma2-9b-it is the primary model per assignment spec.
    Swap model=... to 'llama-3.3-70b-versatile' if you need stronger
    reasoning for entity extraction on messier input.
    """
    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY not set. Copy backend/.env.example to backend/.env "
            "and add your key from https://console.groq.com/keys"
        )
    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=temperature,
    )
