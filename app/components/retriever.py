from langchain.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate

from app.components.llm import load_llm
from app.components.vector_store import load_vector_store

PROMPT = """You are a medical information assistant. Answer in 3-4 sentences
using only the context below. Ignore index entries and page references.
If the context is insufficient, say so clearly. Do not diagnose.

Context:
{context}

Question:
{question}

Answer:
"""


def create_qa_chain():
    store = load_vector_store()
    return RetrievalQA.from_chain_type(
        llm=load_llm(),
        chain_type="stuff",
        retriever=store.as_retriever(search_kwargs={"k": 4}),
        chain_type_kwargs={"prompt": PromptTemplate.from_template(PROMPT)},
    )
