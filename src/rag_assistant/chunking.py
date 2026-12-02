def chunk_pages(
    pages: list[dict], chunk_size: int = 250, overlap: int = 40
) -> list[dict]:
    """Split page text into word chunks while preserving page metadata."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size")

    chunks = []
    step = chunk_size - overlap
    for page in pages:
        words = page.get("text", "").split()
        for start in range(0, len(words), step):
            segment = words[start : start + chunk_size]
            if not segment:
                continue
            chunks.append(
                {
                    "page": int(page["page"]),
                    "text": " ".join(segment),
                    "chunk_start_word": start,
                    "chunk_end_word": start + len(segment),
                }
            )
            if start + chunk_size >= len(words):
                break
    return chunks
