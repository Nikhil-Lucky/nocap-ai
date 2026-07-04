"""Core retrieval logic for NoCap AI.

This file has no Streamlit or Gemini dependency, so it is easy to test.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Iterable, List

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "could", "did", "do", "does",
    "for", "from", "give", "has", "have", "how", "i", "in", "is", "it", "its", "me", "of",
    "on", "or", "our", "should", "that", "the", "their", "this", "to", "was", "were", "what",
    "when", "where", "which", "who", "why", "will", "with", "you", "your",
}


@dataclass
class DocumentChunk:
    """A searchable chunk of document text."""

    index: int
    text: str
    score: float = 0.0
    matched_terms: List[str] = field(default_factory=list)


def clean_text(text: str) -> str:
    """Normalize whitespace while keeping readable text."""
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def tokenize(text: str) -> List[str]:
    """Return useful lowercase search tokens."""
    words = re.findall(r"[a-zA-Z0-9][a-zA-Z0-9_+-]*", text.lower())
    return [word for word in words if len(word) > 2 and word not in STOPWORDS]


def chunk_text(text: str, chunk_words: int = 180, overlap_words: int = 35) -> List[DocumentChunk]:
    """Split a document into overlapping word chunks.

    Overlap keeps context near chunk boundaries and improves retrieval quality.
    """
    text = clean_text(text)
    if not text:
        return []

    words = text.split()
    if not words:
        return []

    chunk_words = max(80, chunk_words)
    overlap_words = max(0, min(overlap_words, chunk_words // 2))

    chunks: List[DocumentChunk] = []
    start = 0
    index = 1

    while start < len(words):
        end = min(start + chunk_words, len(words))
        chunk = " ".join(words[start:end]).strip()
        if chunk:
            chunks.append(DocumentChunk(index=index, text=chunk))
            index += 1
        if end >= len(words):
            break
        start = end - overlap_words

    return chunks


def _term_frequencies(chunks: Iterable[DocumentChunk]) -> dict[str, int]:
    document_frequency: dict[str, int] = {}
    for chunk in chunks:
        unique_terms = set(tokenize(chunk.text))
        for term in unique_terms:
            document_frequency[term] = document_frequency.get(term, 0) + 1
    return document_frequency


def retrieve_chunks(chunks: List[DocumentChunk], query: str, top_k: int = 4) -> List[DocumentChunk]:
    """Rank chunks using a lightweight TF-IDF style score.

    This is intentionally local and transparent. Gemini is used only after we have retrieved trusted context.
    """
    if not chunks:
        return []

    query_terms = tokenize(query)
    if not query_terms:
        return chunks[:top_k]

    doc_freq = _term_frequencies(chunks)
    total_chunks = len(chunks)
    ranked: List[DocumentChunk] = []

    for chunk in chunks:
        chunk_terms = tokenize(chunk.text)
        lower_text = chunk.text.lower()
        score = 0.0
        matched_terms: List[str] = []

        for term in query_terms:
            tf = chunk_terms.count(term)
            if tf > 0:
                idf = math.log((1 + total_chunks) / (1 + doc_freq.get(term, 0))) + 1
                score += tf * idf
                matched_terms.append(term)

            # small bonus for direct phrase-ish matches
            if term in lower_text:
                score += 0.25

        # bonus if multiple different query concepts appear in the same chunk
        if len(set(matched_terms)) >= 2:
            score *= 1.15

        ranked.append(
            DocumentChunk(
                index=chunk.index,
                text=chunk.text,
                score=round(score, 3),
                matched_terms=sorted(set(matched_terms)),
            )
        )

    ranked.sort(key=lambda item: item.score, reverse=True)
    useful = [chunk for chunk in ranked if chunk.score > 0]
    return (useful or ranked)[:top_k]


def extractive_answer(query: str, chunks: List[DocumentChunk], max_sentences: int = 5) -> str:
    """Create a fallback answer directly from matching sentences.

    Used when no Gemini API key is available or when Gemini fails.
    """
    query_terms = set(tokenize(query))
    if not chunks:
        return "I could not find relevant context in the uploaded document."

    candidates: list[tuple[float, str, int]] = []

    for chunk in chunks:
        sentences = re.split(r"(?<=[.!?])\s+|\n+", chunk.text)
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:
                continue
            sentence_terms = set(tokenize(sentence))
            overlap = query_terms.intersection(sentence_terms)
            if overlap:
                score = len(overlap) + (0.2 * chunk.score)
                candidates.append((score, sentence, chunk.index))

    if not candidates:
        preview = chunks[0].text[:500].strip()
        return (
            "I could not find a direct answer, but this is the closest retrieved context:\n\n"
            f"{preview}{'...' if len(chunks[0].text) > 500 else ''}"
        )

    candidates.sort(key=lambda item: item[0], reverse=True)
    lines = []
    seen: set[str] = set()

    for _, sentence, chunk_index in candidates:
        normalized = sentence.lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        lines.append(f"- {sentence}  _(Source: chunk {chunk_index})_")
        if len(lines) >= max_sentences:
            break

    return "\n".join(lines)


def build_context(chunks: List[DocumentChunk]) -> str:
    """Format retrieved chunks for the LLM prompt."""
    return "\n\n".join(
        f"[Chunk {chunk.index} | score={chunk.score} | matches={', '.join(chunk.matched_terms) or 'none'}]\n{chunk.text}"
        for chunk in chunks
    )


def document_stats(text: str, chunks: List[DocumentChunk]) -> dict[str, int]:
    """Simple stats displayed in the UI."""
    return {
        "characters": len(text),
        "words": len(text.split()),
        "chunks": len(chunks),
    }
