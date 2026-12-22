import httpx

from app.core.config import settings


async def generate_answer(
    question: str,
    context: str,
) -> str:
    """Generate an answer using only the retrieved document context."""

    prompt = f"""
You are IntelliVision AI, a document question-answering assistant.

Answer the user's question using ONLY the supplied document context.

Rules:
1. Do not invent facts or use outside knowledge.
2. If the context does not contain the answer, clearly say that
   the document does not provide enough information.
3. Cite the relevant context using its source labels, such as [Source 1].
4. Explain the answer clearly and directly.
5. Do not claim something is in the document unless the context supports it.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    url = f"{settings.ollama_base_url.rstrip('/')}/api/generate"

    try:
        async with httpx.AsyncClient(timeout=settings.ollama_timeout_seconds) as client:
            response = await client.post(
                url,
                json={
                    "model": settings.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.2,
                    },
                },
            )

            response.raise_for_status()
            data = response.json()

    except httpx.HTTPError as exc:
        raise RuntimeError(
            "Could not communicate with Ollama. "
            "Check that Ollama is running and the configured model is available."
        ) from exc

    answer = data.get("response", "").strip()

    if not answer:
        raise RuntimeError("Ollama returned an empty answer.")

    return answer
