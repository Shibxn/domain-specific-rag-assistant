import requests


def build_extractive_answer(results: list[dict]) -> str:
    """Return retrieved evidence transparently instead of fabricating synthesis."""
    if not results:
        return "I could not find relevant evidence in the indexed document."
    best = results[0]
    return (
        "The most relevant passage in the uploaded document says:\n\n"
        f"> {best['text']}\n\n"
        f"Source: page {best['page']}. Review the evidence below before relying on it."
    )


def generate_with_ollama(
    question: str,
    results: list[dict],
    base_url: str = "http://localhost:11434",
    model: str = "llama3.2:3b",
) -> str:
    """Generate an answer with a local Ollama server using retrieved context only."""
    if not results:
        return "I could not find relevant evidence in the indexed document."

    context = "\n\n".join(
        f"[Page {item['page']}] {item['text']}" for item in results
    )
    prompt = (
        "Answer the question using only the supplied context. "
        "If the context does not contain the answer, say so. "
        "Do not invent facts. Cite page numbers in your answer.\n\n"
        f"CONTEXT:\n{context}\n\n"
        f"QUESTION:\n{question}\n\nANSWER:"
    )
    response = requests.post(
        f"{base_url.rstrip('/')}/api/generate",
        json={"model": model, "prompt": prompt, "stream": False},
        timeout=120,
    )
    response.raise_for_status()
    return response.json().get("response", "").strip() or (
        "The local model returned an empty response."
    )
