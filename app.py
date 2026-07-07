import streamlit as st
import os
from pathlib import Path
from config import UPLOAD_DIR
from parser.pdf_parser import parse_pdf
from chunking.smart_chunk import chunk_document
from embeddings.embedding import embed_chunks
from vectordb.database import store_chunks, get_total_chunks_count
from retrieval.vector_search import search_vector_db
from retrieval.hybrid import hybrid_search
from retrieval.rrf import reciprocal_rank_fusion
from retrieval.reranker import rerank_chunks
from llm.groq_client import generate_answer
from prompts.rag_prompt import RAG_PROMPT_TEMPLATE
from vectordb.database import get_collection


# Set page config for a professional interface
st.set_page_config(
    page_title="Enterprise RAG - Hybrid Retrieval",
    page_icon="📄",
    layout="wide"
)


# Custom Styling for a Premium Look
st.markdown("""
    <style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        font-size: 1rem;
        color: #6B7280;
        margin-bottom: 1.8rem;
    }
    .summary-container {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 0.5rem;
        padding: 1.5rem;
        margin-top: 1.5rem;
        font-family: monospace;
    }
    .summary-line {
        font-size: 1.1rem;
        margin-bottom: 0.8rem;
        font-weight: bold;
    }
    .ready-text {
        font-size: 1.2rem;
        color: #10B981;
        font-weight: bold;
        margin-top: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">Enterprise RAG - Hybrid Retrieval System</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Phase 5: Gemini Integration → Complete RAG Pipeline</div>', unsafe_allow_html=True)


st.write("Upload multiple PDF files to parse pages, extract text contents, and perform logical chunking by headings or paragraph structures.")

# Multiple PDF file uploader
uploaded_files = st.file_uploader(
    "Upload PDF Documents",
    type=["pdf"],
    accept_multiple_files=True
)

# Process Button
if st.button("Process Documents", type="primary"):
    if not uploaded_files:
        st.error("Empty upload: Please select and upload at least one PDF file.")
    else:
        status_placeholder = st.empty()
        status_placeholder.info("Initializing document pipeline...")

        total_pdfs = len(uploaded_files)
        total_pages = 0
        total_chunks = 0
        
        failed_files = []
        warning_files = []
        processed_count = 0
        all_chunks = []

        # Save and process each uploaded file
        for idx, uploaded_file in enumerate(uploaded_files):
            file_name = uploaded_file.name
            status_placeholder.info(f"Processing ({idx+1}/{total_pdfs}): {file_name}...")
            
            # Save uploaded PDF to data/uploaded_pdfs/ (overwrite if exists)
            save_path = UPLOAD_DIR / file_name
            try:
                with open(save_path, "wb") as f:
                    f.write(uploaded_file.getvalue())
            except Exception as e:
                failed_files.append((file_name, f"Could not write file: {str(e)}"))
                continue

            # Parse PDF to get pages
            try:
                parsed_pages = parse_pdf(save_path)
            except Exception as e:
                failed_files.append((file_name, f"Invalid PDF format: {str(e)}"))
                continue

            # Page and text verification
            if not parsed_pages:
                failed_files.append((file_name, "PDF is empty or has no pages."))
                continue

            # Check if all extracted page text is empty
            total_text_length = sum(len(page["text"].strip()) for page in parsed_pages)
            if total_text_length == 0:
                warning_files.append(file_name)

            # Smart chunking
            try:
                chunks = chunk_document(file_name, parsed_pages)
                all_chunks.extend(chunks)
                total_chunks += len(chunks)
            except Exception as e:
                failed_files.append((file_name, f"Chunking failed: {str(e)}"))
                continue

            total_pages += len(parsed_pages)
            processed_count += 1

        # Clear processing status
        status_placeholder.empty()

        # Display errors
        for file_name, err_msg in failed_files:
            st.error(f"Failed to process **{file_name}**: {err_msg}")

        # Display warnings
        for file_name in warning_files:
            st.warning(f"Warning: PDF file **{file_name}** has no extractable text. It might contain only scanned images.")

        # Print final status and summary if at least one document succeeded
        if processed_count > 0:
            status_placeholder.info("Generating embeddings and saving to database...")
            # Create embeddings and store them in Chroma
            try:
                embedded = embed_chunks(all_chunks)
                store_chunks(embedded)
                st.success("Document processing, embedding generation, and database storage complete!")
            except Exception as e:
                st.error(f"Error during embedding/database storage: {str(e)}")
            finally:
                status_placeholder.empty()
            
            # Display stats exactly as requested
            st.markdown(f"""
            <div class="summary-container">
                <div class="summary-line">Documents Uploaded : {processed_count}</div>
                <div class="summary-line">Total Pages : {total_pages}</div>
                <div class="summary-line">Total Chunks : {total_chunks}</div>
                <div class="ready-text">Ready for Embeddings</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Collapsible section to inspect generated chunks
            with st.expander("Preview Generated Chunks"):
                preview_limit = 5
                previewed = 0
                for uploaded_file in uploaded_files:
                    if uploaded_file.name in [f[0] for f in failed_files]:
                        continue
                    
                    save_path = UPLOAD_DIR / uploaded_file.name
                    if save_path.exists():
                        try:
                            parsed = parse_pdf(save_path)
                            chunks = chunk_document(uploaded_file.name, parsed)
                            for chunk in chunks:
                                if previewed >= preview_limit:
                                    break
                                st.write(f"**Chunk {chunk['chunk_id']} (Page {chunk['page']})**")
                                st.code(chunk['text'], language='text')
                                st.markdown("---")
                                previewed += 1
                        except Exception:
                            pass
                    if previewed >= preview_limit:
                        break
        else:
            st.error("No files were successfully processed.")


# --- Hybrid Retrieval Testing Section ---
st.markdown("---")
st.subheader("Enhanced Retrieval Testing")

# Check total chunks in the vector DB
db_chunks_count = get_total_chunks_count()
st.write(f"Active database contains `{db_chunks_count}` chunks.")

# Search input box
query = st.text_input("Ask a question", key="search_query")

# Search button
if st.button("Search", type="secondary"):
    if not query.strip():
        st.warning("Empty question: Please enter a query to search.")
    elif db_chunks_count == 0:
        st.error("Empty vector database: No documents have been indexed yet. Please process documents first.")
    else:
        search_status = st.empty()
        search_status.info("Running Vector, BM25, Hybrid, RRF, AI Reranker, and Gemini...")
        try:
            # Load all stored chunks from ChromaDB so BM25 can index them
            collection = get_collection()
            raw = collection.get(include=["documents", "metadatas"])
            all_stored_chunks = []
            if raw and raw["documents"]:
                for doc_text, meta in zip(raw["documents"], raw["metadatas"]):
                    all_stored_chunks.append({
                        "text": doc_text,
                        "document": meta["document"],
                        "page": meta["page"],
                        "chunk_id": meta["chunk_id"]
                    })

            if not all_stored_chunks:
                search_status.empty()
                st.warning("No chunks found in the database. Please process documents first.")
            else:
                # Run hybrid search — returns vector, bm25, and merged hybrid results
                results = hybrid_search(query, all_stored_chunks, top_k=5)
                
                # Apply RRF to merge vector and BM25 results with scores
                rrf_results = reciprocal_rank_fusion(results["vector"], results["bm25"])
                
                # Apply AI Reranker on RRF results to get top 5
                reranker_results = rerank_chunks(query, rrf_results, top_k=5)
                
                # Generate answer using Gemini
                gemini_response = generate_answer(query, reranker_results, RAG_PROMPT_TEMPLATE)
                
                search_status.empty()

                # Display Final Answer Section
                st.markdown("---")
                st.subheader("🤖 Final Answer")
                
                if "Configuration Error" in gemini_response["answer"] or "Error generating answer" in gemini_response["answer"]:
                    st.error(gemini_response["answer"])
                else:
                    st.success(gemini_response["answer"])
                    
                    # Display Source Information
                    if gemini_response["sources"]:
                        st.markdown("#### 📚 Sources")
                        source_docs = set()
                        source_pages = set()
                        for source in gemini_response["sources"]:
                            source_docs.add(source["document"])
                            source_pages.add(source["page"])
                        
                        st.write(f"**Documents:** {', '.join(source_docs)}")
                        st.write(f"**Page(s):** {', '.join(map(str, sorted(source_pages)))}")
                    
                    # Display Retrieved Context in expandable section
                    with st.expander("View Retrieved Context"):
                        for i, chunk in enumerate(reranker_results, 1):
                            st.markdown(f"**Chunk {i}** - `{chunk['document']}` (Page {chunk['page']})")
                            st.info(chunk["text"])
                            st.markdown("---")

                # Helper to render a result list inside a column
                def render_results(column, title, chunks, show_score=False):
                    with column:
                        st.markdown(f"#### {title}")
                        if not chunks:
                            st.info("No results found.")
                        else:
                            for i, chunk in enumerate(chunks):
                                score_text = ""
                                if show_score and "rrf_score" in chunk:
                                    score_text = f" &nbsp;·&nbsp; RRF: `{chunk['rrf_score']}`"
                                elif show_score and "reranker_score" in chunk:
                                    score_text = f" &nbsp;·&nbsp; Score: `{chunk['reranker_score']}`"
                                
                                st.markdown(
                                    f"**#{i+1}** &nbsp;·&nbsp; "
                                    f"Chunk `{chunk['chunk_id']}` &nbsp;·&nbsp; "
                                    f"Page `{chunk['page']}` &nbsp;·&nbsp; "
                                    f"`{chunk['document']}`{score_text}"
                                )
                                st.info(chunk["text"])
                                st.markdown("---")

                # Five columns: Vector | BM25 | Hybrid | RRF | AI Reranker
                st.markdown("---")
                st.subheader("Retrieval Pipeline Details (Development)")
                col1, col2, col3, col4, col5 = st.columns(5)

                # Section 1 - Vector Search Results
                render_results(col1, "🔍 Vector", results["vector"])

                # Section 2 - BM25 Results
                render_results(col2, "📝 BM25", results["bm25"])

                # Section 3 - Hybrid Results
                render_results(col3, "⚡ Hybrid", results["hybrid"])

                # Section 4 - RRF Results
                render_results(col4, "🔄 RRF", rrf_results, show_score=True)

                # Section 5 - AI Reranker Results
                render_results(col5, "🤖 AI Reranker", reranker_results, show_score=True)

        except Exception as e:
            search_status.empty()
            st.error(f"Search retrieval error: {str(e)}")

