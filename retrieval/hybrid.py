from typing import List, Dict, Any
from retrieval.vector_search import search_vector_db
from retrieval.bm25 import bm25_search

def hybrid_search(query: str, chunks: List[Dict[str, Any]], top_k: int = 10) -> Dict[str, Any]:
    """
    Runs Vector Search and BM25 Search in parallel, then merges their results
    by removing duplicates. Chunk identity is determined by (document, chunk_id).

    Returns a dict with three keys:
        "vector"  - results from semantic vector search
        "bm25"    - results from BM25 keyword search
        "hybrid"  - merged list with duplicates removed (vector results first)
    """
    if not query.strip():
        return {"vector": [], "bm25": [], "hybrid": []}

    # Run vector search
    vector_results = search_vector_db(query, top_k=top_k)

    # Run BM25 keyword search
    bm25_results = bm25_search(query, chunks, top_k=top_k)

    # Merge vector and BM25 results, removing duplicate chunks
    hybrid_results = merge_results(vector_results, bm25_results)

    print(f"Hybrid Search: Merged {len(hybrid_results)} unique chunks")

    return {
        "vector": vector_results,
        "bm25": bm25_results,
        "hybrid": hybrid_results
    }

def merge_results(
    vector_results: List[Dict[str, Any]],
    bm25_results: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Merges two result lists while removing duplicate chunks.
    Duplicates are identified by (document, chunk_id).
    Vector results take priority — they are added first.
    """
    seen = set()
    merged = []

    # Add vector results first
    for chunk in vector_results:
        key = (chunk["document"], chunk["chunk_id"])
        if key not in seen:
            seen.add(key)
            merged.append(chunk)

    # Add BM25 results, skip any already seen
    for chunk in bm25_results:
        key = (chunk["document"], chunk["chunk_id"])
        if key not in seen:
            seen.add(key)
            merged.append(chunk)

    return merged
