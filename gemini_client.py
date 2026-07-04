from __future__ import annotations

from google import genai
from google.genai import types


def generate_grounded_answer(
    api_key: str,
    question: str,
    context: str,
    model_name: str = "gemini-2.5-flash",
) -> str:
    """
    Generate a grounded answer using Gemini.
    The model must answer only from retrieved trusted context.
    """

    client = genai.Client(api_key=api_key)

    system_instruction = """
You are NoCap AI, a trusted data intelligence assistant.

Your job is to help users make faster and better decisions from uploaded trusted documents.

Strict rules:
- Answer only using the retrieved context.
- Do not invent facts.
- If the context is insufficient, clearly say what is missing.
- Be direct, practical, and decision-oriented.
- Mention source context when useful.
- Prefer structured answers with clear headings.
- If the user asks for decisions, risks, actions, or insights, provide them clearly.
"""

    prompt = f"""
User question:
{question}

Retrieved trusted context:
{context}

Write a useful grounded answer.

Use this format when relevant:

**Answer**
Give the direct answer.

**Decision / Insight**
Explain the key decision or insight the user can take from the document.

**Evidence from source**
Mention the specific points from the retrieved context that support the answer.

**Risks / Action items**
List risks and next actions if the document contains them.

**Confidence**
Say High, Medium, or Low based only on how much useful context was retrieved.
"""

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.2,
            top_p=0.8,
            max_output_tokens=900,
        ),
    )

    text = getattr(response, "text", None)

    if not text:
        return "I could not generate a grounded answer from the available context."

    return text.strip()