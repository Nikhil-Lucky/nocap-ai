"""File reading helpers for NoCap AI."""

from __future__ import annotations

from typing import BinaryIO


def read_text_file(file_obj: BinaryIO) -> str:
    """Read uploaded plain text-like files."""
    data = file_obj.read()
    if isinstance(data, str):
        return data
    return data.decode("utf-8", errors="ignore")


def read_pdf_file(file_obj: BinaryIO) -> str:
    """Extract text from a PDF upload using pypdf."""
    try:
        from pypdf import PdfReader
    except Exception as exc:  # pragma: no cover - depends on installed package
        raise RuntimeError("pypdf is not installed. Run: pip install -r requirements.txt") from exc

    reader = PdfReader(file_obj)
    pages: list[str] = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()
        if text:
            pages.append(f"[Page {page_number}]\n{text}")
    return "\n\n".join(pages)


def read_uploaded_document(uploaded_file) -> str:
    """Read Streamlit uploaded file based on extension."""
    name = (uploaded_file.name or "").lower()
    if name.endswith(".pdf"):
        return read_pdf_file(uploaded_file)
    return read_text_file(uploaded_file)
