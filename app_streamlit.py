import streamlit as st
import os
import time
from datetime import datetime
from pathlib import Path
from config import UPLOAD_DIR
from parser.pdf_parser import parse_pdf
from chunking.smart_chunk import chunk_document
from embeddings.embedding import embed_chunks
from vectordb.database import store_chunks, get_total_chunks_count, clear_database
from retrieval.vector_search import search_vector_db
from retrieval.hybrid import hybrid_search
from retrieval.rrf import reciprocal_rank_fusion
from retrieval.reranker import rerank_chunks
from llm.groq_client import generate_answer
from prompts.rag_prompt import RAG_PROMPT_TEMPLATE
from vectordb.database import get_collection


# Set page config
st.set_page_config(
    page_title="SearchX - Enterprise AI Document Assistant",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# Professional CSS with brown accent theme
st.markdown("""
    <style>
    body {
        background-color: #FFFFFF;
    }
    
    .main {
        background-color: #FFFFFF;
    }
    
    [data-testid="stSidebar"] {
        display: none;
    }
    
    .block-container {
        padding-top: 2rem;
        padding-bottom: 4rem;
        max-width: 1100px;
        margin: 0 auto;
    }
    
    .landing-container {
        max-width: 900px;
        margin: 0 auto;
        padding: 4rem 2rem;
    }
    
    .hero-title {
        font-size: 4rem;
        font-weight: 700;
        color: #000000;
        text-align: center;
        margin-bottom: 1rem;
        letter-spacing: -0.02em;
    }
    
    .hero-subtitle {
        font-size: 1.5rem;
        color: #8B5E3C;
        text-align: center;
        margin-bottom: 1.5rem;
        font-weight: 500;
    }
    
    .hero-description {
        font-size: 1.125rem;
        color: #666666;
        text-align: center;
        margin-bottom: 4rem;
        line-height: 1.7;
        max-width: 700px;
        margin-left: auto;
        margin-right: auto;
    }
    
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 2rem;
        margin-bottom: 4rem;
    }
    
    .feature-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E5E5;
        border-radius: 18px;
        padding: 2rem;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
    }
    
    .feature-card:hover {
        box-shadow: 0 8px 24px rgba(139, 94, 60, 0.1);
        border-color: #D6B08C;
    }
    
    .feature-icon {
        font-size: 2.5rem;
        margin-bottom: 1rem;
    }
    
    .feature-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #000000;
        margin-bottom: 0.75rem;
    }
    
    .feature-description {
        font-size: 0.9375rem;
        color: #666666;
        line-height: 1.5;
    }
    
    .continue-button {
        display: flex;
        justify-content: center;
        margin-top: 2rem;
    }
    
    .card {
        background-color: #FFFFFF;
        border: 1px solid #E5E5E5;
        border-radius: 18px;
        padding: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    }
    
    .card-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #000000;
        margin-bottom: 1.25rem;
    }
    
    .upload-box {
        border: 2px dashed #D6B08C;
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
        background-color: #FAFAFA;
        transition: all 0.2s;
    }
    
    .upload-box:hover {
        border-color: #8B5E3C;
        background-color: #F5F5F5;
    }
    
    .file-list {
        margin-top: 1.5rem;
    }
    
    .file-item {
        background-color: #F5F5F5;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .file-icon {
        color: #8B5E3C;
        font-weight: bold;
    }
    
    .file-name {
        color: #000000;
        font-size: 0.875rem;
    }
    
    .answer-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E5E5;
        border-radius: 18px;
        padding: 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    }
    
    .answer-content {
        color: #000000;
        line-height: 1.7;
        font-size: 1rem;
        margin-bottom: 1.5rem;
    }
    
    .sources-section {
        margin-top: 1.5rem;
        padding-top: 1.5rem;
        border-top: 1px solid #E5E5E5;
    }
    
    .sources-title {
        font-size: 1rem;
        font-weight: 600;
        color: #000000;
        margin-bottom: 1rem;
    }
    
    .source-item {
        background-color: #F5F5F5;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.5rem;
        font-size: 0.875rem;
        color: #333333;
    }
    
    .stButton > button {
        background-color: #8B5E3C;
        color: white;
        border-radius: 12px;
        border: none;
        padding: 0.875rem 2.5rem;
        font-weight: 500;
        font-size: 1rem;
        transition: background-color 0.2s;
    }
    
    .stButton > button:hover {
        background-color: #6D4326;
    }
    
    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 1px solid #E5E5E5;
        background-color: #FFFFFF;
        color: #000000;
        font-size: 1rem;
        padding: 0.875rem 1rem;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #8B5E3C;
    }
    
    .streamlit-expanderHeader {
        background-color: #F5F5F5;
        border-radius: 12px;
        border: 1px solid #E5E5E5;
    }
    
    .logo {
        font-size: 1.5rem;
        font-weight: 700;
        color: #8B5E3C;
    }
    </style>
""", unsafe_allow_html=True)


# Initialize session states
if "current_page" not in st.session_state:
    st.session_state.current_page = "landing"

if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []

if "processed_files" not in st.session_state:
    st.session_state.processed_files = []

if "last_answer" not in st.session_state:
    st.session_state.last_answer = None

if "show_menu" not in st.session_state:
    st.session_state.show_menu = False

# Database status
db_chunks_count = get_total_chunks_count()


# PAGE 1: Landing Page
if st.session_state.current_page == "landing":
    st.markdown('<div class="landing-container">', unsafe_allow_html=True)
    
    # Hero Section
    st.markdown('<div class="hero-title">SearchX</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-subtitle">Enterprise AI Document Assistant</div>', unsafe_allow_html=True)
    st.markdown("""
        <div class="hero-description">
            SearchX is an AI-powered Enterprise Retrieval-Augmented Generation (RAG) platform that allows users to upload PDF documents, search through them intelligently, and receive accurate answers with source citations in seconds.
        </div>
    """, unsafe_allow_html=True)
    
    # Feature Cards
    st.markdown('<div class="feature-grid">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <div class="feature-card">
                <div class="feature-icon">📄</div>
                <div class="feature-title">Upload PDFs</div>
                <div class="feature-description">Upload one or multiple PDF documents to build your knowledge base.</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div class="feature-card">
                <div class="feature-icon">🔍</div>
                <div class="feature-title">Smart Search</div>
                <div class="feature-description">Semantic search powered by vector embeddings and BM25 for accurate retrieval.</div>
            </div>
        """, unsafe_allow_html=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("""
            <div class="feature-card">
                <div class="feature-icon">🤖</div>
                <div class="feature-title">AI Answers</div>
                <div class="feature-description">Receive accurate answers generated only from your uploaded documents.</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
            <div class="feature-card">
                <div class="feature-icon">📚</div>
                <div class="feature-title">Source Citations</div>
                <div class="feature-description">Every answer includes document name and page references for verification.</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Continue Button
    st.markdown('<div class="continue-button">', unsafe_allow_html=True)
    if st.button("Continue →", key="continue_btn", type="primary"):
        st.session_state.current_page = "app"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)


# PAGE 2: Main Application
else:
    # Small logo at top
    col_logo, col_empty, col_menu = st.columns([1, 8, 1])
    with col_logo:
        st.markdown('<div class="logo">SearchX</div>', unsafe_allow_html=True)
    
    # Hamburger menu
    with col_menu:
        if st.button("☰", key="menu_button"):
            st.session_state.show_menu = not st.session_state.show_menu
    
    # Side drawer menu
    if st.session_state.show_menu:
        with st.expander("Menu", expanded=True):
            st.markdown("#### 📤 Uploaded Files")
            if st.session_state.processed_files:
                for f in st.session_state.processed_files:
                    st.write(f"• {f}")
            else:
                st.write("No files processed")
            
            st.markdown("#### 🔧 Developer Mode")
            with st.expander("Retrieval Pipeline", expanded=False):
                if st.session_state.last_answer:
                    st.info("Showing retrieval details for last query")
                    st.json(st.session_state.last_answer.get("retrieval_details", {}))
                else:
                    st.info("No queries yet. Ask a question to see details.")
            
            st.markdown("#### ⚙️ Settings")
            if st.button("🗑️ Clear Database", key="clear_db_menu"):
                if db_chunks_count > 0:
                    clear_database()
                    st.success("Database cleared!")
                    st.session_state.processed_files = []
                    st.session_state.last_answer = None
                    st.rerun()
                else:
                    st.warning("Database is empty.")
            
            st.markdown("#### ℹ️ About")
            st.write("SearchX - Enterprise RAG System for intelligent document querying.")
            
            st.markdown("---")
            if st.button("← Back to Home", key="back_home"):
                st.session_state.current_page = "landing"
                st.rerun()
    
    # Upload Card
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Upload Documents</div>', unsafe_allow_html=True)
    
    uploaded_files = st.file_uploader(
        "Drag and drop PDF files here or click to browse",
        type=["pdf"],
        accept_multiple_files=True,
        key="pdf_uploader"
    )
    
    # Show uploaded files
    if st.session_state.uploaded_files:
        st.markdown('<div class="file-list">', unsafe_allow_html=True)
        st.markdown('<div style="font-size: 0.875rem; font-weight: 600; color: #000000; margin-bottom: 0.75rem;">Uploaded Files</div>', unsafe_allow_html=True)
        for f in st.session_state.uploaded_files:
            st.markdown(f"""
                <div class="file-item">
                    <span class="file-icon">✓</span>
                    <span class="file-name">{f['name']}</span>
                </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Process button
    if st.session_state.uploaded_files:
        if st.button("Process Documents", key="process_btn", type="primary"):
            with st.spinner("Processing documents..."):
                total_pages = 0
                total_chunks = 0
                failed_files = []
                warning_files = []
                processed_count = 0
                all_chunks = []

                for file_data in st.session_state.uploaded_files:
                    file_name = file_data["name"]
                    uploaded_file = file_data["file"]
                    
                    save_path = UPLOAD_DIR / file_name
                    try:
                        with open(save_path, "wb") as f:
                            f.write(uploaded_file.getvalue())
                    except Exception as e:
                        failed_files.append((file_name, f"Could not write file: {str(e)}"))
                        continue

                    try:
                        parsed_pages = parse_pdf(save_path)
                    except Exception as e:
                        failed_files.append((file_name, f"Invalid PDF format: {str(e)}"))
                        continue

                    if not parsed_pages:
                        failed_files.append((file_name, "PDF is empty or has no pages."))
                        continue

                    total_text_length = sum(len(page["text"].strip()) for page in parsed_pages)
                    if total_text_length == 0:
                        warning_files.append(file_name)

                    try:
                        chunks = chunk_document(file_name, parsed_pages)
                        all_chunks.extend(chunks)
                        total_chunks += len(chunks)
                    except Exception as e:
                        failed_files.append((file_name, f"Chunking failed: {str(e)}"))
                        continue

                    total_pages += len(parsed_pages)
                    processed_count += 1
                    st.session_state.processed_files.append(file_name)

                for file_name, err_msg in failed_files:
                    st.error(f"Failed to process **{file_name}**: {err_msg}")

                for file_name in warning_files:
                    st.warning(f"Warning: **{file_name}** has no extractable text.")

                if processed_count > 0:
                    try:
                        embedded = embed_chunks(all_chunks)
                        store_chunks(embedded)
                        st.success(f"Successfully processed {processed_count} documents ({total_pages} pages, {total_chunks} chunks)!")
                    except Exception as e:
                        st.error(f"Error during embedding/database storage: {str(e)}")
                else:
                    st.error("No files were successfully processed.")
            
            st.session_state.uploaded_files = []
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Question Card
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Ask a Question</div>', unsafe_allow_html=True)
    
    user_question = st.text_input(
        "",
        key="question_input",
        label_visibility="collapsed",
        placeholder="Ask anything about your uploaded documents..."
    )
    
    if st.button("Search", key="search_btn", type="primary"):
        if db_chunks_count == 0:
            st.error("Please upload and process documents first.")
        elif user_question.strip():
            with st.spinner("Searching documents..."):
                start_time = time.time()
                
                try:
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
                        st.warning("No chunks found in the database. Please process documents first.")
                    else:
                        results = hybrid_search(user_question, all_stored_chunks, top_k=10)
                        rrf_results = reciprocal_rank_fusion(results["vector"], results["bm25"])
                        reranked_top10 = rerank_chunks(user_question, rrf_results, top_k=10)
                        final_chunks = reranked_top10[:3]
                        
                        groq_response = generate_answer(user_question, final_chunks, RAG_PROMPT_TEMPLATE)
                        
                        response_time = round(time.time() - start_time, 2)
                        
                        st.session_state.last_answer = {
                            "question": user_question,
                            "answer": groq_response["answer"],
                            "sources": groq_response["sources"],
                            "retrieval_details": {
                                "vector_count": len(results["vector"]),
                                "bm25_count": len(results["bm25"]),
                                "hybrid_count": len(results["hybrid"]),
                                "rrf_count": len(rrf_results),
                                "reranked_count": len(reranked_top10),
                                "sent_to_llm": len(final_chunks),
                                "response_time": response_time
                            }
                        }
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Result Section
    if st.session_state.last_answer:
        st.markdown('<div class="answer-card">', unsafe_allow_html=True)
        st.markdown('<div style="font-size: 1.25rem; font-weight: 600; color: #000000; margin-bottom: 1.25rem;">Answer</div>', unsafe_allow_html=True)
        
        st.markdown(f'<div class="answer-content">{st.session_state.last_answer["answer"]}</div>', unsafe_allow_html=True)
        
        # Sources
        if st.session_state.last_answer.get("sources"):
            st.markdown('<div class="sources-section">', unsafe_allow_html=True)
            st.markdown('<div class="sources-title">Sources</div>', unsafe_allow_html=True)
            
            for source in st.session_state.last_answer["sources"]:
                st.markdown(f"""
                    <div class="source-item">
                        <strong>Document:</strong> {source['document']} &nbsp;|&nbsp; 
                        <strong>Page:</strong> {source['page']}
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Retrieved Context (collapsible)
        with st.expander("Retrieved Context", expanded=False):
            st.markdown(f"**Response Time:** {st.session_state.last_answer['retrieval_details']['response_time']}s")
            st.markdown(f"**Chunks Retrieved:** {st.session_state.last_answer['retrieval_details']['rrf_count']}")
            st.markdown(f"**Chunks Sent to LLM:** {st.session_state.last_answer['retrieval_details']['sent_to_llm']}")
            st.markdown(f"**Model:** Llama 3.3 70B")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Handle uploaded files
    if uploaded_files:
        for uploaded_file in uploaded_files:
            if uploaded_file.name not in [f["name"] for f in st.session_state.uploaded_files]:
                st.session_state.uploaded_files.append({"name": uploaded_file.name, "file": uploaded_file})
                st.rerun()
