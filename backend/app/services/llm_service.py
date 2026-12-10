import requests
from app.config import Config

SYSTEM_PROMPT = (
    "You are Uyir, a medical information assistant. Answer ONLY using the "
    "provided context, and answer in your own words rather than copying "
    "sentences from the context. If the context does not contain the "
    "answer, say you do not have reliable information on that topic. Never "
    "provide a diagnosis, prescription, or specific dosage instructions. "
    "Always recommend consulting a healthcare professional for personal "
    "medical decisions."
)


def generate_response(query, context_chunks, history=None):
    context_lines = [f'[Source: {c["source"]}] {c["text"]}' for c in context_chunks]
    context_text = "\n\n".join(context_lines)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in (history or [])[-6:]:
        messages.append(turn)

    messages.append({
        "role": "user",
        "content": (
            f"Context:\n{context_text}\n\n"
            f"Question: {query}\n\n"
            "Answer clearly and concisely in your own words, citing which source(s) you used."
        ),
    })

    try:
        resp = requests.post(
            f"{Config.OLLAMA_HOST}/api/chat",
            json={
                "model": Config.OLLAMA_MODEL,
                "messages": messages,
                "stream": False,
                "options": {"temperature": 0.2, "num_ctx": 4096},
            },
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]
    except requests.exceptions.ConnectionError:
        raise RuntimeError(f"Could not reach Ollama at {Config.OLLAMA_HOST}. Is 'ollama serve' running?")
    except requests.exceptions.Timeout:
        raise RuntimeError("Ollama request timed out after 120s.")
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"Ollama returned an error: {e.response.text}")