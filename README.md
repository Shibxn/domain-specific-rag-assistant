# Domain-Specific RAG Assistant

An evidence-first PDF question-answering prototype built with Python, Streamlit, Sentence Transformers and FAISS.

## Features
- Extract selectable text from PDFs and retain page numbers.
- Split text into overlapping chunks.
- Generate normalized sentence embeddings with `sentence-transformers/all-MiniLM-L6-v2`.
- Retrieve top-k passages through FAISS `IndexFlatIP` (cosine similarity on normalized vectors).
- Show retrieved evidence and page references.
- Default extractive evidence response; optional local Ollama generation.

## Run on macOS
1. Install Python 3.10, 3.11, or 3.12.
2. Download this repository as a ZIP and extract it, or clone it.
3. Double-click `run_mac.command`. If macOS blocks it, right-click the file and choose **Open**.
4. The launcher creates a virtual environment, installs dependencies and starts Streamlit.

Alternatively, use Terminal:

```bash
git clone https://github.com/Shibxn/domain-specific-rag-assistant.git
cd domain-specific-rag-assistant
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## Demo
A sample PDF is included at [`examples/sample_knowledge_base.pdf`](examples/sample_knowledge_base.pdf). Upload it, click **Build document index**, then ask: `What is Retrieval-Augmented Generation?`

## Local demonstration checks

The application was run locally against the included one-page synthetic sample PDF. The following questions were entered in the running Streamlit app:

| Question | Observed retrieved page | Similarity score shown by the app |
|---|---:|---:|
| What is Retrieval-Augmented Generation? | 1 | 0.448 |
| How does FAISS help with semantic search? | 1 | 0.480 |

These values are vector-similarity scores, not answer-accuracy percentages or benchmark results. In the screenshots above, the app's default extractive mode displays the highest-ranked retrieved passage. The optional Ollama generation mode is available separately and has not been included in this demonstration.

## Architecture
PDF → PyMuPDF extraction → overlapping chunks → Sentence Transformer embeddings → FAISS retrieval → evidence response → source passages and page numbers.

## Application screenshots

These screenshots were captured from a local run of the application on macOS using the included synthetic sample PDF. The demo shown uses the default extractive evidence mode (the optional Ollama generation mode is separate).

### PDF question and answer

![RAG assistant answering a question about the uploaded PDF](screenshots/01-rag-app-question.webp)

### Retrieved evidence expanded

![Expanded retrieved evidence with page number and similarity score](screenshots/02-expanded-retrieved-evidence.webp)

## Tests
Install development dependencies and run:

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

A GitHub Actions workflow runs the unit tests on pushes and pull requests. Current tests cover chunking and extractive-answer helper behaviour; they do not test the complete model-backed UI flow.

## Optional local LLM
Install [Ollama](https://ollama.com/), pull a model such as `ollama pull llama3.2:3b`, and enable local generation in the sidebar. Extractive mode is the default and needs no LLM key. Local LLM answers can still be wrong; verify them against retrieved passages.

## Limitations
- Text-based PDFs only; OCR is not included.
- FAISS index is in memory and not persisted.
- No reranker or formal retrieval benchmark is included.
- Similarity scores do not guarantee factual correctness.
- This is a local prototype, not a production service.

## Screenshots
The `screenshots/` folder contains genuine captures from the local demonstration. Additional screenshots should only be added after they are captured from a real run; do not add mockups or claim benchmark results that have not been measured.

## References
- [Sentence Transformers](https://www.sbert.net/)
- [FAISS](https://github.com/facebookresearch/faiss)
- [Streamlit](https://docs.streamlit.io/)
- [PyMuPDF](https://pymupdf.readthedocs.io/)
- [Ollama](https://ollama.com/)

## Author
Shiban Pinchani · https://github.com/Shibxn
