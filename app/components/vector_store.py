"""Only load an index generated locally with app.components.dataloader."""

from pathlib import Path

from langchain_community.vectorstores import FAISS

from app.components.embeddings import get_embedding_model
from app.config.config import DB_FAISS_PATH


def load_vector_store():
    directory = Path(DB_FAISS_PATH)
    if not all((directory / name).is_file() for name in ("index.faiss", "index.pkl")):
        raise FileNotFoundError("Build the index with python -m app.components.dataloader")
    # LangChain stores document metadata in pickle. Never accept third-party indexes.
    return FAISS.load_local(
        DB_FAISS_PATH, get_embedding_model(), allow_dangerous_deserialization=True
    )


def save_vector_store(chunks):
    store = FAISS.from_documents(chunks, get_embedding_model())
    store.save_local(DB_FAISS_PATH)
    return store
