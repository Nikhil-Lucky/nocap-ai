# NoCap AI

NoCap AI is a GenAI-powered trusted document assistant. Users upload or paste a document, ask a question, and the app retrieves relevant source chunks before generating a grounded answer with Gemini.

## Problem

Students and professionals spend too much time searching long PDFs, notes, policies, and reports. Normal chatbots can hallucinate when they are not grounded in trusted sources.

## Solution

NoCap AI uses a RAG-style workflow:

1. Upload or paste a trusted document.
2. Split the document into searchable chunks.
3. Retrieve the most relevant chunks for the user's question.
4. Ask Gemini to answer only from the retrieved context.
5. Show source chunks for transparency.

## Features

- PDF, TXT, Markdown, and CSV upload support
- Paste document text directly
- Local TF-IDF style retrieval
- Gemini grounded answer mode
- Offline extractive fallback without API key
- Source chunk visibility for trust
- Streamlit UI
- Cloud Run friendly Dockerfile

## Tech Stack

- Python
- Streamlit
- Google Gemini API using `google-genai`
- pypdf
- RAG-style retrieval
- Optional deployment on Google Cloud Run or Streamlit Community Cloud

## Run Locally in VS Code

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

For Mac/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Gemini API Key

The app works without a key using offline extractive mode. For Gemini mode, add your key in the sidebar or set it as an environment variable:

```bash
set GEMINI_API_KEY=your_api_key_here
```

Mac/Linux:

```bash
export GEMINI_API_KEY=your_api_key_here
```

Do not upload your API key to GitHub.

## Test Core Logic

```bash
python -m unittest discover -s tests
```

## Deploy

### Option 1: Streamlit Community Cloud

1. Push this repository to GitHub.
2. Open Streamlit Community Cloud.
3. Create a new app from the GitHub repository.
4. Set main file path as `app.py`.
5. Add `GEMINI_API_KEY` in secrets if you want Gemini mode.

### Option 2: Google Cloud Run

```bash
gcloud run deploy nocap-ai --source . --region asia-south1 --allow-unauthenticated
```

Cloud Run will build and deploy from source. The included Dockerfile is also ready for container deployment.
