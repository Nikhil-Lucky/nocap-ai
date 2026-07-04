"""Gemini client wrapper for NoCap AI."""

from __future__ import annotations

from typing import Optional

SYSTEM_RULES = """
You are NoCap AI, a trusted document assistant.
Answer ONLY using the provided trusted context.
If the answer is not present in the context, say: "I could not find this in the uploaded document."
Do not invent facts. Keep the answer clear, useful, and concise.
Mention the chunk numbers used when possible.
""".strip()


def generate_grounded_answer(
    *,
    api_key: str,
    question: str,
    context: str,
    model_name: str = "gemini-2.5-flash",
) -> str:
    """Generate a grounded answer using the current Google GenAI SDK.

    The import is inside the function so the rest of the app can still run in offline mode.
    """
    if not api_key:
        raise ValueError("Missing Gemini API key")

    try:
        from google import genai
    except Exception as exc:  # pragma: no cover - depends on installed package
        raise RuntimeError("google-genai is not installed. Run: pip install -r requirements.txt") from exc

    client = genai.Client(api_key=api_key)

    prompt = f"""
{SYSTEM_RULES}

Trusted context:
{context}

User question:
{question}

Return format:
1. Direct answer
2. Source chunks used
3. Confidence: High / Medium / Low
""".strip()

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
    )

    text: Optional[str] = getattr(response, "text", None)
    if not text:
        return "I could not generate an answer from Gemini, but the retrieved context is available below."
    return text.strip()
