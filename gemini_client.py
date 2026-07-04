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
- If the retrieved context is insufficient, clearly say what is missing.
- Be direct, practical, and decision-oriented.
- Use clean markdown.
- Mention source context when useful.
- If the user asks for decisions, risks, actions, or insights, provide them clearly.
- Do not mention information outside the retrieved context.
- Every section must have useful content.
"""

    prompt = f"""
User question:
{question}

Retrieved trusted context:
{context}

Write a useful grounded answer based only on the retrieved context.

Use exactly this markdown structure:

### Answer
Give the direct answer in 1–3 sentences.

### Decision / Insight
Explain the key decision or insight the user can take from the document.

### Evidence from source
List the specific evidence from the retrieved context. Include chunk references when available.

### Risks / Action items
List the risks and next actions if the document contains them. Use bullet points.

### Confidence
Write one of these only: High, Medium, or Low. Then add one short reason.
Example: High — the retrieved context contains clear numbers, priorities, risks, and action items.

Important:
- Do not leave any heading empty.
- Do not make up numbers, names, dates, or facts.
- If the answer is not available in the context, say that the document does not provide enough information.
- Keep the answer clear and demo-friendly.
"""

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.15,
            top_p=0.8,
            max_output_tokens=1200,
        ),
    )

    text = getattr(response, "text", None)

    if not text:
        return "I could not generate a grounded answer from the available context."

    return text.strip()