from typing import List, Dict, Any

def reciprocal_rank_fusion(
    vector_results: List[Dict[str, Any]],
    bm25_results: List[Dict[str, Any]],
    k: int = 60
) -> List[Dict[str, Any]]:
    """
    Merges Vector Search and BM25 results using Reciprocal Rank Fusion (RRF).
    
    RRF combines rankings from multiple retrieval methods by calculating:
    score += 1 / (k + rank)
    
    This approach helps balance between semantic search (vector) and keyword search (BM25).
    
    Args:
        vector_results: Results from vector search with ranking order
        bm25_results: Results from BM25 search with ranking order
        k: Constant to control the weight of rank (default 60)
        
    Returns:
        List of chunks sorted by RRF score in descending order
    """
    # Dictionary to accumulate RRF scores for each unique chunk
    rrf_scores = {}
    
    # Calculate RRF scores from vector search results
    for rank, chunk in enumerate(vector_results, start=1):
        key = (chunk["document"], chunk["chunk_id"])
        if key not in rrf_scores:
            rrf_scores[key] = {
                "chunk": chunk,
                "score": 0.0
            }
        rrf_scores[key]["score"] += 1 / (k + rank)
    
    # Calculate RRF scores from BM25 results
    for rank, chunk in enumerate(bm25_results, start=1):
        key = (chunk["document"], chunk["chunk_id"])
        if key not in rrf_scores:
            rrf_scores[key] = {
                "chunk": chunk,
                "score": 0.0
            }
        rrf_scores[key]["score"] += 1 / (k + rank)
    
    # Sort chunks by RRF score in descending order
    sorted_chunks = sorted(
        rrf_scores.values(),
        key=lambda x: x["score"],
        reverse=True
    )

    # Return only the chunk data with RRF score
    result = []
    for item in sorted_chunks:
        chunk = item["chunk"].copy()
        chunk["rrf_score"] = round(item["score"], 4)
        result.append(chunk)

    print(f"RRF: Fused {len(result)} chunks with reciprocal rank fusion")
    if result:
        pages = set(chunk["page"] for chunk in result)
        print(f"RRF Pages: {sorted(pages)}")

    return result
