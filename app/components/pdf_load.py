from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader

from app.config.config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_PATH


def load_pdf_files():
    pages = []
    for path in sorted(Path(DATA_PATH).glob("*.pdf")):
        pages.extend(PyPDFLoader(str(path)).load())
    return pages


def create_text_chunks(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    return splitter.split_documents(documents)
