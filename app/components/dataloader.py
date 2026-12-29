"""Build a local index from the fictional demo or user-supplied PDFs."""

import argparse
from pathlib import Path

from langchain_core.documents import Document

from app.components.pdf_load import create_text_chunks, load_pdf_files
from app.components.vector_store import save_vector_store


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Use only docs/demo.txt")
    parser.add_argument("--check", help="Print the nearest passage for this question")
    options = parser.parse_args()
    if options.demo:
        sample = Path("docs/demo.txt").read_text(encoding="utf-8")
        documents = [Document(page_content=p) for p in sample.split("\n\n") if p.strip()]
    else:
        documents = load_pdf_files()
    chunks = create_text_chunks(documents)
    if not chunks:
        parser.error("No readable text. Add text PDFs to data/ or use --demo.")
    store = save_vector_store(chunks)
    print(f"Indexed {len(chunks)} passages.")
    if options.check:
        print(store.similarity_search(options.check, k=1)[0].page_content)


if __name__ == "__main__":
    main()
