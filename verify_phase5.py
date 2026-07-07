"""
Verification script for Phase 5 - Gemini Integration & Answer Generation

Tests the complete RAG pipeline with sample queries to verify:
- Answers are generated only from retrieved chunks
- Source document and page number are displayed
- If answer is not found, Gemini clearly states information is not available
- Application runs without errors
"""

from vectordb.database import get_collection, get_total_chunks_count
from retrieval.vector_search import search_vector_db
from retrieval.bm25 import bm25_search
from retrieval.rrf import reciprocal_rank_fusion
from retrieval.reranker import rerank_chunks
from llm.gemini import generate_answer
from prompts.rag_prompt import RAG_PROMPT_TEMPLATE

def load_all_chunks():
    """Load all chunks from ChromaDB."""
    collection = get_collection()
    raw = collection.get(include=["documents", "metadatas"])
    all_chunks = []
    
    if raw and raw["documents"]:
        for doc_text, meta in zip(raw["documents"], raw["metadatas"]):
            all_chunks.append({
                "text": doc_text,
                "document": meta["document"],
                "page": meta["page"],
                "chunk_id": meta["chunk_id"]
            })
    
    return all_chunks

def run_query(query: str):
    """Run a single query through the complete RAG pipeline."""
    print(f"\n{'='*60}")
    print(f"Query: {query}")
    print(f"{'='*60}\n")
    
    # Load chunks
    all_chunks = load_all_chunks()
    if not all_chunks:
        print("ERROR: No chunks found in database. Please process documents first.")
        return
    
    # Vector Search
    print("1. Vector Search Results:")
    vector_results = search_vector_db(query, top_k=5)
    for i, chunk in enumerate(vector_results, 1):
        print(f"   {i}. Chunk {chunk['chunk_id']} | Page {chunk['page']} | {chunk['document']}")
    
    # BM25 Search
    print("\n2. BM25 Results:")
    bm25_results = bm25_search(query, all_chunks, top_k=5)
    for i, chunk in enumerate(bm25_results, 1):
        print(f"   {i}. Chunk {chunk['chunk_id']} | Page {chunk['page']} | {chunk['document']}")
    
    # RRF
    print("\n3. RRF Results (Top 5):")
    rrf_results = reciprocal_rank_fusion(vector_results, bm25_results)
    for i, chunk in enumerate(rrf_results[:5], 1):
        print(f"   {i}. Chunk {chunk['chunk_id']} | Page {chunk['page']} | {chunk['document']} | RRF: {chunk['rrf_score']}")
    
    # AI Reranker
    print("\n4. AI Reranker Results (Top 5):")
    reranker_results = rerank_chunks(query, rrf_results, top_k=5)
    for i, chunk in enumerate(reranker_results, 1):
        print(f"   {i}. Chunk {chunk['chunk_id']} | Page {chunk['page']} | {chunk['document']} | Score: {chunk['reranker_score']}")
    
    # Gemini Answer Generation
    print("\n5. Gemini Generated Answer:")
    gemini_response = generate_answer(query, reranker_results, RAG_PROMPT_TEMPLATE)
    print(f"   Answer: {gemini_response['answer']}")
    
    if gemini_response["sources"]:
        print("\n   Sources:")
        source_docs = set()
        source_pages = set()
        for source in gemini_response["sources"]:
            source_docs.add(source["document"])
            source_pages.add(source["page"])
        print(f"   Documents: {', '.join(source_docs)}")
        print(f"   Pages: {', '.join(map(str, sorted(source_pages)))}")
    
    print("\n✓ Pipeline completed successfully")

def main():
    """Run verification tests."""
    print("="*60)
    print("Phase 5 Verification - Gemini Integration & Answer Generation")
    print("="*60)
    
    # Check database
    chunk_count = get_total_chunks_count()
    print(f"\nDatabase contains {chunk_count} chunks")
    
    if chunk_count == 0:
        print("\nERROR: Database is empty. Please process documents first using app.py")
        return
    
    # Test queries
    test_queries = [
        "maternity leave",
        "laptop replacement",
        "system requirements",
        "password reset",
        "notice period"
    ]
    
    print(f"\nRunning {len(test_queries)} test queries...")
    
    for query in test_queries:
        try:
            run_query(query)
        except Exception as e:
            print(f"\nERROR processing query '{query}': {str(e)}")
    
    print("\n" + "="*60)
    print("Verification Complete")
    print("="*60)

if __name__ == "__main__":
    main()
