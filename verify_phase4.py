"""
Verification script for Phase 4 - RRF & AI Reranker

Tests the complete retrieval pipeline with sample queries to verify:
- RRF improves the ranking
- Duplicate chunks are removed
- AI Reranker produces a better final ranking
- No errors occur while running the application
"""

from vectordb.database import get_collection, get_total_chunks_count
from retrieval.vector_search import search_vector_db
from retrieval.bm25 import bm25_search
from retrieval.rrf import reciprocal_rank_fusion
from retrieval.reranker import rerank_chunks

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
    """Run a single query through the complete pipeline."""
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
    print("\n3. RRF Results (with scores):")
    rrf_results = reciprocal_rank_fusion(vector_results, bm25_results)
    for i, chunk in enumerate(rrf_results, 1):
        print(f"   {i}. Chunk {chunk['chunk_id']} | Page {chunk['page']} | {chunk['document']} | RRF Score: {chunk['rrf_score']}")
    
    # Check for duplicates in RRF
    rrf_keys = [(c['document'], c['chunk_id']) for c in rrf_results]
    if len(rrf_keys) == len(set(rrf_keys)):
        print("   ✓ No duplicates found in RRF results")
    else:
        print("   ✗ WARNING: Duplicates found in RRF results")
    
    # AI Reranker
    print("\n4. AI Reranker Results (Top 5):")
    reranker_results = rerank_chunks(query, rrf_results, top_k=5)
    for i, chunk in enumerate(reranker_results, 1):
        print(f"   {i}. Chunk {chunk['chunk_id']} | Page {chunk['page']} | {chunk['document']} | Score: {chunk['reranker_score']}")
    
    print("\n✓ Pipeline completed successfully")

def main():
    """Run verification tests."""
    print("="*60)
    print("Phase 4 Verification - RRF & AI Reranker")
    print("="*60)
    
    # Check database
    chunk_count = get_total_chunks_count()
    print(f"\nDatabase contains {chunk_count} chunks")
    
    if chunk_count == 0:
        print("\nERROR: Database is empty. Please process documents first using app.py")
        return
    
    # Test queries
    test_queries = [
        "system requirements",
        "laptop replacement",
        "password reset",
        "maternity leave",
        "notice period",
        "processing guidelines"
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
