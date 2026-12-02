import streamlit as st

from src.rag_assistant.answer import build_extractive_answer, generate_with_ollama
from src.rag_assistant.chunking import chunk_pages
from src.rag_assistant.documents import extract_pdf_pages
from src.rag_assistant.embeddings import embed_texts
from src.rag_assistant.retrieval import FaissRetriever

st.set_page_config(page_title="Domain-Specific RAG Assistant", page_icon="📚", layout="wide")
st.title("📚 Domain-Specific RAG Assistant")
st.caption("Ask questions about a PDF and inspect the retrieved evidence.")

with st.sidebar:
    st.header("Document settings")
    uploaded = st.file_uploader("Upload a text-based PDF", type=["pdf"])
    chunk_size = st.slider("Chunk size (words)", 100, 500, 250, 25)
    overlap = st.slider("Chunk overlap (words)", 0, min(150, chunk_size - 1), 40, 10)
    top_k = st.slider("Evidence passages", 1, 8, 4)
    st.divider()
    use_ollama = st.checkbox("Use local Ollama generation", value=False)
    ollama_url = st.text_input("Ollama URL", "http://localhost:11434")
    ollama_model = st.text_input("Ollama model", "llama3.2:3b")
    build = st.button("Build document index", type="primary", disabled=uploaded is None)

if "retriever" not in st.session_state:
    st.session_state.retriever = None
if "document_name" not in st.session_state:
    st.session_state.document_name = None

if build and uploaded is not None:
    try:
        with st.spinner("Extracting PDF text..."):
            pages = extract_pdf_pages(uploaded.getvalue())
        if not any(page["text"].strip() for page in pages):
            st.error("No selectable text found. OCR is not included in this version.")
            st.stop()

        chunks = chunk_pages(pages, chunk_size, overlap)
        if not chunks:
            st.error("No usable text chunks were extracted.")
            st.stop()

        with st.spinner("Loading embedding model and building FAISS index..."):
            vectors = embed_texts([chunk["text"] for chunk in chunks])
            st.session_state.retriever = FaissRetriever(chunks, vectors)
            st.session_state.document_name = uploaded.name
        st.success(f"Indexed {len(chunks)} chunks from {len(pages)} pages.")
    except Exception as exc:
        st.exception(exc)

if st.session_state.retriever is None:
    st.info("Upload a PDF and click **Build document index** to begin.")
else:
    st.success(f"Active document: {st.session_state.document_name}")
    question = st.text_input("Ask a question about the document")
    if st.button("Get answer", disabled=not question.strip()):
        try:
            with st.spinner("Retrieving relevant passages..."):
                results = st.session_state.retriever.search(question, top_k)
            if not results:
                st.warning("No relevant passages retrieved. Try rephrasing.")
            else:
                answer = (
                    generate_with_ollama(question, results, ollama_url, ollama_model)
                    if use_ollama else build_extractive_answer(results)
                )
                st.subheader("Answer")
                st.write(answer)
                st.subheader("Retrieved evidence")
                for rank, item in enumerate(results, start=1):
                    with st.expander(
                        f"Passage {rank} · Page {item['page']} · Similarity {item['score']:.3f}"
                    ):
                        st.write(item["text"])
        except Exception as exc:
            st.error(f"Could not answer: {exc}")

st.divider()
st.caption("Evidence-first prototype. Verify every answer against the original document.")
