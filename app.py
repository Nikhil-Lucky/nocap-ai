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
DEFAULT_TOP_K = 5


def get_api_key() -> str:
    """Read Gemini API key from Streamlit secrets or environment variable."""
    secret_key = ""
    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        secret_key = ""

    return secret_key or os.getenv("GEMINI_API_KEY", "")


def read_attached_files(files) -> tuple[str, list[str]]:
    """Read attached files and combine them into one trusted source."""
    combined_parts = []
    file_names = []

    for file in files:
        try:
            text = read_uploaded_document(file)
            if text.strip():
                combined_parts.append(f"\n\n--- Source: {file.name} ---\n{text}")
                file_names.append(file.name)
        except Exception as exc:
            combined_parts.append(f"\n\n--- Failed to read {file.name}: {exc} ---")

    return "\n".join(combined_parts).strip(), file_names


def answer_question(question: str):
    """Retrieve relevant chunks and generate a grounded answer."""
    chunks = st.session_state.get("chunks", [])
    selected_chunks = retrieve_chunks(chunks, question, top_k=DEFAULT_TOP_K)
    context = build_context(selected_chunks)
    api_key = get_api_key()

    if api_key:
        try:
            answer = generate_grounded_answer(
                api_key=api_key,
                question=question,
                context=context,
                model_name=DEFAULT_MODEL,
            )
            mode = "Gemini grounded answer"
        except Exception:
            answer = extractive_answer(question, selected_chunks)
            mode = "Offline fallback answer"
    else:
        answer = extractive_answer(question, selected_chunks)
        mode = "Offline extractive answer"

    return answer, mode, selected_chunks


st.set_page_config(
    page_title=f"{APP_NAME} | {APP_TAGLINE}",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .stApp {
            background:
                radial-gradient(circle at 18% 0%, rgba(99, 102, 241, 0.16), transparent 30%),
                radial-gradient(circle at 82% 0%, rgba(14, 165, 233, 0.10), transparent 28%),
                #0b0f19;
            color: #f8fafc;
        }

        #MainMenu, footer, header {
            visibility: hidden;
        }

        [data-testid="stSidebar"] {
            display: none;
        }

        .block-container {
            max-width: 920px;
            padding-top: 1.1rem;
            padding-bottom: 6rem;
        }

        .top-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 18px;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .logo {
            width: 40px;
            height: 40px;
            border-radius: 14px;
            background: linear-gradient(135deg, #6366f1, #06b6d4);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            box-shadow: 0 12px 34px rgba(99, 102, 241, 0.25);
        }

        .brand-title {
            font-size: 22px;
            font-weight: 850;
            letter-spacing: -0.04em;
            color: #ffffff;
        }

        .brand-subtitle {
            font-size: 13px;
            color: #94a3b8;
            margin-top: 1px;
        }

        .status-pill {
            padding: 8px 13px;
            border-radius: 999px;
            font-size: 13px;
            font-weight: 750;
            color: #86efac;
            background: rgba(34, 197, 94, 0.10);
            border: 1px solid rgba(34, 197, 94, 0.28);
        }

        .hero {
            text-align: center;
            margin-top: 42px;
            margin-bottom: 20px;
        }

        .hero h1 {
            font-size: 44px;
            line-height: 1.05;
            font-weight: 900;
            letter-spacing: -0.055em;
            color: #ffffff;
            margin-bottom: 10px;
        }

        .hero p {
            color: #9ca3af;
            font-size: 16px;
            line-height: 1.55;
            max-width: 680px;
            margin: 0 auto;
        }

        .source-strip {
            padding: 10px 14px;
            border-radius: 15px;
            background: rgba(34, 197, 94, 0.08);
            border: 1px solid rgba(34, 197, 94, 0.20);
            color: #bbf7d0;
            font-size: 14px;
            margin-bottom: 14px;
        }

        .info-strip {
            padding: 10px 14px;
            border-radius: 15px;
            background: rgba(59, 130, 246, 0.08);
            border: 1px solid rgba(96, 165, 250, 0.18);
            color: #bfdbfe;
            font-size: 14px;
            margin-bottom: 14px;
        }

        .stButton > button {
            border-radius: 16px;
            min-height: 50px;
            font-weight: 720;
            border: 1px solid rgba(148, 163, 184, 0.16);
            background: rgba(15, 23, 42, 0.75);
            color: #e5e7eb;
            transition: 0.18s ease;
        }

        .stButton > button:hover {
            border-color: rgba(99, 102, 241, 0.55);
            background: rgba(30, 41, 59, 0.95);
            transform: translateY(-1px);
        }

        div[data-testid="stChatMessage"] {
            background: transparent;
            padding: 0.18rem 0;
        }

        div[data-testid="stChatMessageContent"] {
            background: rgba(15, 23, 42, 0.88);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 20px;
            padding: 16px 18px;
            box-shadow: 0 14px 38px rgba(2, 6, 23, 0.20);
        }

        div[data-testid="stChatInput"] {
            background: rgba(11, 15, 25, 0.96);
            border-top: 1px solid rgba(148, 163, 184, 0.10);
            backdrop-filter: blur(18px);
            padding: 12px 0 18px 0;
        }

        div[data-testid="stChatInput"] > div {
            width: min(920px, calc(100vw - 48px)) !important;
            max-width: 920px !important;
            margin: 0 auto !important;
            border-radius: 24px !important;
            background: rgba(15, 23, 42, 0.96) !important;
            border: 1px solid rgba(148, 163, 184, 0.18) !important;
            box-shadow: 0 16px 45px rgba(2, 6, 23, 0.30) !important;
            padding: 10px 12px !important;
        }

        div[data-testid="stChatInput"] textarea {
            width: 100% !important;
            min-height: 52px !important;
            height: 52px !important;
            max-height: 120px !important;
            border-radius: 18px !important;
            border: none !important;
            background: #020617 !important;
            color: #f8fafc !important;
            padding: 14px 54px 12px 14px !important;
            line-height: 1.35 !important;
            box-shadow: none !important;
            resize: none !important;
        }

        div[data-testid="stChatInput"] button {
            border-radius: 14px !important;
        }

        [data-testid="stExpander"] {
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 16px;
            background: rgba(15, 23, 42, 0.60);
        }

        .file-note {
            color: #64748b;
            text-align: center;
            font-size: 13px;
            margin-top: 14px;
        }

        @media (max-width: 900px) {
            .hero {
                margin-top: 34px;
            }

            .hero h1 {
                font-size: 34px;
            }

            .top-nav {
                align-items: flex-start;
                gap: 14px;
                flex-direction: column;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chunks" not in st.session_state:
    st.session_state.chunks = []

if "document_text" not in st.session_state:
    st.session_state.document_text = ""

if "source_names" not in st.session_state:
    st.session_state.source_names = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


api_key_available = bool(get_api_key())
status_text = "Gemini secured" if api_key_available else "Offline mode"

st.markdown(
    f"""
    <div class="top-nav">
        <div class="brand">
            <div class="logo">🧠</div>
            <div>
                <div class="brand-title">NoCap AI</div>
                <div class="brand-subtitle">Turn trusted documents into faster, better decisions.</div>
            </div>
        </div>
        <div class="status-pill">{status_text}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.session_state.chunks:
    stats = document_stats(st.session_state.document_text, st.session_state.chunks)
    source_label = ", ".join(st.session_state.source_names) or "pasted text"
    st.markdown(
        f"""
        <div class="source-strip">
            Trusted source loaded: <b>{source_label}</b> · {stats["words"]} words · {stats["chunks"]} chunks
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <div class="info-strip">
            Attach a PDF/TXT/MD/CSV and ask for insights, risks, action items, or decisions.
        </div>
        """,
        unsafe_allow_html=True,
    )

if not st.session_state.messages:
    st.markdown(
        """
        <div class="hero">
            <h1>Ask your data anything</h1>
            <p>
                Attach reports, notes, policies, or FAQs. NoCap AI retrieves the right context
                and generates grounded answers so users can make faster, better decisions.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    q1, q2, q3 = st.columns(3, gap="medium")

    with q1:
        if st.button(
            "What decision can I make from this document?",
            use_container_width=True,
            disabled=not bool(st.session_state.chunks),
        ):
            st.session_state.pending_question = (
                "What decision can I make from this document?"
            )
            st.rerun()

    with q2:
        if st.button(
            "What are the key risks and action items?",
            use_container_width=True,
            disabled=not bool(st.session_state.chunks),
        ):
            st.session_state.pending_question = (
                "What are the key risks and action items?"
            )
            st.rerun()

    with q3:
        if st.button(
            "Summarize the most important insights.",
            use_container_width=True,
            disabled=not bool(st.session_state.chunks),
        ):
            st.session_state.pending_question = (
                "Summarize the most important insights with source context."
            )
            st.rerun()

    st.markdown(
        """
        <div class="file-note">
            Tip: attach your document and type your question in the same message.
        </div>
        """,
        unsafe_allow_html=True,
    )


for message in st.session_state.messages:
    avatar = "🧑" if message["role"] == "user" else "🧠"

    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

        if message["role"] == "assistant" and message.get("mode"):
            st.caption(message["mode"])

        if message["role"] == "assistant" and message.get("sources"):
            with st.expander("Source context"):
                for chunk in message["sources"]:
                    matched_terms = ", ".join(chunk.matched_terms) or "none"
                    st.markdown(
                        f"**Chunk {chunk.index}** | Score: `{chunk.score}` | Matches: `{matched_terms}`"
                    )
                    st.write(chunk.text)


chat_submission = st.chat_input(
    "Attach data or ask for insights, risks, actions, or decisions...",
    accept_file="multiple",
    file_type=["pdf", "txt", "md", "csv"],
    max_upload_size=20,
)

user_text = ""
attached_files = []

if chat_submission:
    user_text = chat_submission.text.strip()
    attached_files = chat_submission.files

if st.session_state.pending_question:
    user_text = st.session_state.pending_question
    attached_files = []
    st.session_state.pending_question = None

if chat_submission or user_text:
    new_document_text = ""
    file_names = []

    if attached_files:
        new_document_text, file_names = read_attached_files(attached_files)

        if new_document_text:
            st.session_state.document_text = new_document_text
            st.session_state.chunks = chunk_text(new_document_text)
            st.session_state.source_names = file_names

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": f"Loaded trusted source: **{', '.join(file_names)}**. You can now ask questions from it.",
                    "mode": "Document indexed",
                    "sources": [],
                }
            )

    if user_text:
        st.session_state.messages.append(
            {
                "role": "user",
                "content": user_text,
            }
        )

        with st.chat_message("user", avatar="🧑"):
            st.markdown(user_text)

        if not st.session_state.chunks:
            assistant_text = "Please attach a trusted document first, then ask your question."

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": assistant_text,
                    "mode": "No source available",
                    "sources": [],
                }
            )

            with st.chat_message("assistant", avatar="🧠"):
                st.markdown(assistant_text)

        else:
            with st.chat_message("assistant", avatar="🧠"):
                with st.spinner("Reading trusted source and generating answer..."):
                    answer, mode, selected_chunks = answer_question(user_text)

                st.markdown(answer)
                st.caption(mode)

                with st.expander("Source context"):
                    for chunk in selected_chunks:
                        matched_terms = ", ".join(chunk.matched_terms) or "none"
                        st.markdown(
                            f"**Chunk {chunk.index}** | Score: `{chunk.score}` | Matches: `{matched_terms}`"
                        )
                        st.write(chunk.text)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "mode": mode,
                    "sources": selected_chunks,
                }
            )

    st.rerun()