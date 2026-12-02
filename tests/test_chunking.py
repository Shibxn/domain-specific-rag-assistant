import pytest

from src.rag_assistant.chunking import chunk_pages


def test_chunking_preserves_page_and_overlap():
    pages = [{"page": 2, "text": "one two three four five six seven eight"}]
    chunks = chunk_pages(pages, chunk_size=4, overlap=1)
    assert chunks[0]["text"] == "one two three four"
    assert chunks[1]["text"] == "four five six seven"
    assert chunks[0]["page"] == 2


def test_invalid_overlap_is_rejected():
    with pytest.raises(ValueError):
        chunk_pages([{"page": 1, "text": "a b"}], chunk_size=2, overlap=2)


def test_empty_page_returns_no_chunks():
    assert chunk_pages([{"page": 1, "text": " "}]) == []
