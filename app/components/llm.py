from langchain_groq import ChatGroq

from app.config.config import GROQ_API_KEY


def load_llm():
    if not GROQ_API_KEY:
        raise RuntimeError("Set GROQ_API_KEY in .env before starting chat.")
    return ChatGroq(
        groq_api_key=GROQ_API_KEY,
        model_name="openai/gpt-oss-20b",
        temperature=0.7,
        max_tokens=1500,
    )
