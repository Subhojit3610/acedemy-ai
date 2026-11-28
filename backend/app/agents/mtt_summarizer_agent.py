from typing import List

from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from app.core.config import config

# Roughly 3-4k tokens of English per chunk; keeps each call well inside the context window
CHUNK_CHARS = 12000


def split_transcript(text: str, chunk_chars: int = CHUNK_CHARS) -> List[str]:
    """Split a transcript into chunks on paragraph or sentence boundaries."""
    text = text.strip()
    if len(text) <= chunk_chars:
        return [text] if text else []

    chunks, current = [], ""
    for part in text.replace("\n", " \n").split(". "):
        piece = part if part.endswith(".") else part + ". "
        if len(current) + len(piece) > chunk_chars and current:
            chunks.append(current.strip())
            current = ""
        current += piece
    if current.strip():
        chunks.append(current.strip())
    return chunks


class MTTSummarizerAgent:
    """Mother-tongue summarizer: summarizes lecture transcripts and translates them."""

    def __init__(self, llm=None):
        self.llm = llm or ChatOpenAI(model="gpt-4o-mini", temperature=0.3, openai_api_key=config.OPENAI_API_KEY)

    def _ask(self, prompt: str) -> str:
        return self.llm.invoke([HumanMessage(content=prompt)]).content.strip()

    def summarize_transcript(self, lecture_transcript: str, language: str = "English") -> str:
        """Key-point summary of a lecture, written in the requested language.

        Long transcripts are summarized chunk by chunk first (map), then the
        partial notes are merged into one summary (reduce).
        """
        chunks = split_transcript(lecture_transcript)
        if not chunks:
            raise ValueError("Transcript is empty.")

        if len(chunks) == 1:
            notes = chunks[0]
        else:
            partials = [
                self._ask(
                    "Extract the key teaching points from this part of a lecture transcript "
                    "as short English bullet points. Keep definitions, examples and formulas.\n\n"
                    f"Part {i} of {len(chunks)}:\n{chunk}"
                )
                for i, chunk in enumerate(chunks, start=1)
            ]
            notes = "\n".join(partials)

        return self._ask(
            "You are a teaching assistant. Summarize this lecture for a student revising it.\n"
            f"Write the summary in {language}. Keep technical terms (and code) in English "
            "where there is no common translation, with the term in brackets if helpful.\n\n"
            "Format:\n"
            "1. One-paragraph overview (2-3 sentences)\n"
            "2. Key concepts as 5-8 bullet points\n"
            "3. One line: what to revise or practise next\n\n"
            f"Lecture content:\n{notes}"
        )

    def retrieve_translated_transcript(self, lecture_transcript: str, language: str) -> str:
        """Faithful translation of the full transcript, chunked for long lectures."""
        chunks = split_transcript(lecture_transcript)
        if not chunks:
            raise ValueError("Transcript is empty.")
        return "\n\n".join(
            self._ask(
                f"Translate this lecture transcript into {language}. Keep it faithful, keep the "
                "academic tone, and keep subject-specific terms accurate (leave code unchanged). "
                f"Return only the translation.\n\n{chunk}"
            )
            for chunk in chunks
        )
