from __future__ import annotations

import os

import streamlit as st

from file_utils import read_uploaded_document
from gemini_client import generate_grounded_answer
from rag_engine import (
    build_context,
    chunk_text,
    document_stats,
    extractive_answer,
    retrieve_chunks,
)

APP_NAME = "NoCap AI"
APP_TAGLINE = "Trusted Document Assistant"
DEFAULT_MODEL = "gemini-2.5-flash"


def get_api_key() -> str:
    """Read API key from Streamlit secrets or environment."""
    secret_key = ""
    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        secret_key = ""

    return secret_key or os.getenv("GEMINI_API_KEY", "")


st.set_page_config(
    page_title=f"{APP_NAME} | {APP_TAGLINE}",
    page_icon="🧠",
    layout="wide",
)

st.markdown(
    """
    <style>
    .hero {
        padding: 1.2rem 1.4rem;
        border-radius: 18px;
        background: linear-gradient(135deg, rgba(139, 92, 246, 0.22), rgba(56, 189, 248, 0.10));
        border: 1px solid rgba(139, 92, 246, 0.35);
        margin-bottom: 1rem;
    }
    .hero h1 {
        margin-bottom: 0.2rem;
        font-size: 2.6rem;
    }
    .hero p {
        color: #b9c2d0;
        font-size: 1.05rem;
        margin: 0;
    }
    .small-note {
        color: #8b94a7;
        font-size: 0.88rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="hero">
        <h1>{APP_NAME}</h1>
        <p>{APP_TAGLINE}: ask questions from trusted documents with grounded GenAI answers. No fake answers. No cap.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Configuration")

    api_key_available = bool(get_api_key())

    if api_key_available:
        st.success("Gemini is configured securely.")
    else:
        st.warning("Gemini key not configured. Offline mode will be used.")

    model_name = st.text_input("Gemini model", value=DEFAULT_MODEL)

    top_k = st.slider(
        "Retrieved context chunks",
        min_value=2,
        max_value=6,
        value=4,
    )

    st.caption("API key is stored securely using app secrets, so users do not need to enter it.")

left_col, right_col = st.columns([0.95, 1.05], gap="large")

with left_col:
    st.subheader("1. Add trusted source")

    uploaded_file = st.file_uploader(
        "Upload a document",
        type=["pdf", "txt", "md", "csv"],
    )

    pasted_text = st.text_area(
        "Or paste document text",
        height=230,
        placeholder="Paste notes, report content, FAQs, policy text, or article content here...",
    )

    document_text = ""

    if uploaded_file is not None:
        try:
            document_text = read_uploaded_document(uploaded_file)
        except Exception as exc:
            st.error(f"Could not read this file: {exc}")
    elif pasted_text.strip():
        document_text = pasted_text

    chunks = chunk_text(document_text) if document_text else []

    if chunks:
        stats = document_stats(document_text, chunks)

        st.success("Document indexed successfully.")

        c1, c2, c3 = st.columns(3)
        c1.metric("Words", stats["words"])
        c2.metric("Chunks", stats["chunks"])
        c3.metric("Characters", stats["characters"])

        with st.expander("Preview trusted source"):
            preview = document_text[:3000]
            st.write(preview + ("..." if len(document_text) > 3000 else ""))
    else:
        st.info("Upload a document or paste text to begin.")

with right_col:
    st.subheader("2. Ask NoCap AI")

    question = st.text_input(
        "Question",
        placeholder="Example: What is the main problem discussed in this document?",
    )

    col_a, col_b = st.columns([1, 1])

    ask_button = col_a.button(
        "Ask from document",
        type="primary",
        use_container_width=True,
    )

    sample_button = col_b.button(
        "Use sample question",
        use_container_width=True,
    )

    if sample_button:
        st.session_state["sample_question"] = "How does NoCap AI help users get reliable answers from documents?"
        st.rerun()

    if "sample_question" in st.session_state and not question:
        question = st.session_state["sample_question"]

    if ask_button:
        if not chunks:
            st.warning("Please add a trusted document first.")
        elif not question.strip():
            st.warning("Please enter a question.")
        else:
            selected_chunks = retrieve_chunks(chunks, question, top_k=top_k)
            context = build_context(selected_chunks)
            api_key = get_api_key()

            with st.spinner("Retrieving trusted context and generating grounded answer..."):
                if api_key:
                    try:
                        answer = generate_grounded_answer(
                            api_key=api_key,
                            question=question,
                            context=context,
                            model_name=model_name.strip() or DEFAULT_MODEL,
                        )
                        mode = "Gemini grounded answer"
                    except Exception:
                        answer = extractive_answer(question, selected_chunks)
                        mode = "Offline fallback used because Gemini is unavailable."
                else:
                    answer = extractive_answer(question, selected_chunks)
                    mode = "Offline extractive answer"

            st.markdown("### Answer")
            st.write(answer)
            st.caption(mode)

            with st.expander("Retrieved trusted context"):
                for chunk in selected_chunks:
                    matched_terms = ", ".join(chunk.matched_terms) or "none"

                    st.markdown(
                        f"**Chunk {chunk.index}** | Score: `{chunk.score}` | Matches: `{matched_terms}`"
                    )

                    st.write(chunk.text)

st.divider()

st.markdown(
    "<p class='small-note'>Workflow: Upload trusted document → chunk text → retrieve relevant context → generate grounded answer with Gemini → show source chunks.</p>",
    unsafe_allow_html=True,
)