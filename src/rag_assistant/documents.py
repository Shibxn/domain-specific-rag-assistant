import fitz


def extract_pdf_pages(pdf_bytes: bytes) -> list[dict]:
    """Extract selectable PDF text while retaining 1-based page numbers."""
    pages = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf:
        for page_number, page in enumerate(pdf, start=1):
            pages.append({"page": page_number, "text": page.get_text("text").strip()})
    return pages
