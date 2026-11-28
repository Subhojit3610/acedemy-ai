"""Index a PDF (e.g. a course textbook) into Pinecone for RAG.

Usage (from the backend folder):
    python -m app.services.upload_resource "path/to/book.pdf" algorithm_design_by_jon_kleinberg
"""
import argparse
from typing import Dict, Iterator, List

from pypdf import PdfReader

from app.services.pinecone_service import PineconeService


def chunk_words(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    """Split text into ~chunk_size-character chunks on word boundaries.

    Consecutive chunks share ~overlap characters, so a sentence cut at a chunk
    edge still appears whole in one of them.
    """
    words = text.split()
    chunks, current, length = [], [], 0
    for word in words:
        if length + len(word) + 1 > chunk_size and current:
            chunks.append(" ".join(current))
            # carry the last words over as overlap
            tail, tail_len = [], 0
            for w in reversed(current):
                if tail_len + len(w) + 1 > overlap:
                    break
                tail.insert(0, w)
                tail_len += len(w) + 1
            current, length = tail, tail_len
        current.append(word)
        length += len(word) + 1
    if current:
        chunks.append(" ".join(current))
    return chunks


def extract_pdf_data(pdf_path: str, chunk_size: int = 500, overlap: int = 100) -> List[Dict[str, str]]:
    """Read a PDF and return chunks with ids of the form '<page>.<chunk>'."""
    data = []
    reader = PdfReader(pdf_path)
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        for idx, chunk in enumerate(chunk_words(text, chunk_size, overlap), start=1):
            data.append({"id": f"{page_num}.{idx}", "text": chunk})
    return data


def batch_data(data: List[Dict], batch_size: int = 100) -> Iterator[List[Dict]]:
    """Split data into smaller batches to fit within Pinecone's request limits."""
    for i in range(0, len(data), batch_size):
        yield data[i:i + batch_size]


def main():
    parser = argparse.ArgumentParser(description="Index a PDF into Pinecone")
    parser.add_argument("pdf_path")
    parser.add_argument("namespace")
    parser.add_argument("--chunk-size", type=int, default=500)
    parser.add_argument("--overlap", type=int, default=100)
    args = parser.parse_args()

    data = extract_pdf_data(args.pdf_path, args.chunk_size, args.overlap)
    print(f"Extracted {len(data)} chunks from {args.pdf_path}")

    pinecone_service = PineconeService()
    for i, batch in enumerate(batch_data(data), start=1):
        print(f"Uploading batch #{i}")
        pinecone_service.upsert_vector_data(batch, args.namespace)


if __name__ == "__main__":
    main()
