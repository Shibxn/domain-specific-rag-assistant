# Domain-Specific RAG Assistant

A local, evidence-first PDF question-answering prototype using Python, Streamlit, Sentence Transformers and FAISS.

## Features
- Extract selectable text from uploaded PDFs with page numbers.
- Split text into overlapping chunks.
- Create normalized semantic embeddings using `sentence-transformers/all-MiniLM-L6-v2`.
- Retrieve top-k passages using FAISS `IndexFlatIP` (cosine similarity after normalization).
- Show retrieved evidence and page references.
- Default extractive evidence response; optional local Ollama generation.

## Architecture
PDF → PyMuPDF extraction → overlapping chunks → embeddings → FAISS retrieval → answer + evidence passages.

## Setup
Requires Python 3.10–3.12. Model downloads on first index build.

```bash
git clone https://github.com/Shibxn/domain-specific-rag-assistant.git
cd domain-specific-rag-assistant
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```
Open the local URL shown by Streamlit (usually http://localhost:8501).

## Use
1. Upload a text-based PDF.
2. Set chunk size, overlap and top-k evidence passages.
3. Click **Build document index**.
4. Ask a question answerable from the PDF.
5. Inspect retrieved evidence and page numbers.

Scanned PDFs are not supported because OCR is not included.

## Optional local generation
Install [Ollama](https://ollama.com/), run `ollama pull llama3.2:3b`, then enable the local Ollama option. Extractive mode is the default and requires no API key. Generated answers can still be wrong; inspect the evidence.

## Tests
```bash
python -m pip install pytest
python -m pytest -q
```
Unit tests cover chunking and extractive answer behaviour, not full end-to-end model inference.

## Limitations
- Index is in-memory and not persisted.
- No OCR, reranker, or formal retrieval benchmark.
- Similarity scores do not prove factual correctness.
- Local prototype, not production service.

## Screenshots
Capture genuine screenshots after running locally and save them in `screenshots/`. No mock screenshots or invented benchmark results are included.

## References
- https://www.sbert.net/
- https://github.com/facebookresearch/faiss
- https://docs.streamlit.io/
- https://pymupdf.readthedocs.io/
- https://ollama.com/

## Author
Shiban Pinchani · https://github.com/Shibxn
