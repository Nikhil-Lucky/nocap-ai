# NoCap AI

NoCap AI is a GenAI-powered trusted document assistant. Users attach or paste a document, ask a question, and the app retrieves relevant source chunks before generating a grounded answer with Gemini.

## Challenge Fit

NoCap AI is built for the challenge: "Create a data intelligence tool people would actually use, and show how acceleration helps them make a faster or better decision."

The app turns long unstructured documents such as reports, notes, policies, FAQs, and support summaries into decision-ready insights. Users can attach a trusted document and ask questions like what decision should be made, what risks exist, and what actions should be taken first.

## Problem

Students, professionals, and teams spend too much time searching long PDFs, notes, policies, support reports, and decision documents. Normal chatbots can hallucinate when they are not grounded in trusted sources.

## Solution

NoCap AI uses a RAG-style workflow:

1. Attach or paste a trusted document.
2. Split the document into searchable chunks.
3. Retrieve the most relevant chunks for the user's question.
4. Ask Gemini to answer only from the retrieved context.
5. Show source chunks for transparency.
6. Turn long documents into faster, better decisions.

## Features

- PDF, TXT, Markdown, and CSV upload support
- Chat-style document Q&A interface
- Paste document text directly
- Local retrieval over trusted source chunks
- Gemini grounded answer mode
- Offline extractive fallback without API key
- Source chunk visibility for trust
- Secure API key handling with Streamlit secrets
- Streamlit UI
- Cloud Run friendly Dockerfile

## Tech Stack

- Python
- Streamlit
- Google Gemini API using `google-genai`
- pypdf
- RAG-style retrieval
- Streamlit Secrets for secure key management
- Optional deployment on Google Cloud Run or Streamlit Community Cloud

## Google Cloud and Gemini Usage

NoCap AI uses Gemini 2.5 Flash for grounded answer generation. The app follows a retrieval-grounded workflow where uploaded documents are split into chunks, relevant context is retrieved, and only that context is passed to Gemini. This helps reduce hallucinations and makes answers more reliable.

The Gemini API key is stored securely using Streamlit secrets and is not exposed to users or committed to GitHub.

## Architecture

```text
User attaches document
        ↓
Document reader / parser
        ↓
Text chunking
        ↓
Relevant context retrieval
        ↓
Gemini grounded generation
        ↓
Answer + source context# NoCap AI

NoCap AI is a GenAI-powered trusted document assistant. Users attach or paste a document, ask a question, and the app retrieves relevant source chunks before generating a grounded answer with Gemini.

## Challenge Fit

NoCap AI is built for the challenge: "Create a data intelligence tool people would actually use, and show how acceleration helps them make a faster or better decision."

The app turns long unstructured documents such as reports, notes, policies, FAQs, and support summaries into decision-ready insights. Users can attach a trusted document and ask questions like what decision should be made, what risks exist, and what actions should be taken first.

## Problem

Students, professionals, and teams spend too much time searching long PDFs, notes, policies, support reports, and decision documents. Normal chatbots can hallucinate when they are not grounded in trusted sources.

## Solution

NoCap AI uses a RAG-style workflow:

1. Attach or paste a trusted document.
2. Split the document into searchable chunks.
3. Retrieve the most relevant chunks for the user's question.
4. Ask Gemini to answer only from the retrieved context.
5. Show source chunks for transparency.
6. Turn long documents into faster, better decisions.

## Features

- PDF, TXT, Markdown, and CSV upload support
- Chat-style document Q&A interface
- Paste document text directly
- Local retrieval over trusted source chunks
- Gemini grounded answer mode
- Offline extractive fallback without API key
- Source chunk visibility for trust
- Secure API key handling with Streamlit secrets
- Streamlit UI
- Cloud Run friendly Dockerfile

## Tech Stack

- Python
- Streamlit
- Google Gemini API using `google-genai`
- pypdf
- RAG-style retrieval
- Streamlit Secrets for secure key management
- Optional deployment on Google Cloud Run or Streamlit Community Cloud

## Google Cloud and Gemini Usage

NoCap AI uses Gemini 2.5 Flash for grounded answer generation. The app follows a retrieval-grounded workflow where uploaded documents are split into chunks, relevant context is retrieved, and only that context is passed to Gemini. This helps reduce hallucinations and makes answers more reliable.

The Gemini API key is stored securely using Streamlit secrets and is not exposed to users or committed to GitHub.

## Architecture

```text
User attaches document
        ↓
Document reader / parser
        ↓
Text chunking
        ↓
Relevant context retrieval
        ↓
Gemini grounded generation
        ↓
Answer + source context