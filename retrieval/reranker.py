from typing import List, Dict, Any
from sentence_transformers import CrossEncoder

# Global model instance - loaded only once
_reranker_model = None

def load_reranker_model():
    """
    Loads the cross-encoder/ms-marco-MiniLM-L-6-v2 model.
    Uses a global variable to ensure the model is loaded only once.
    """
    global _reranker_model
    if _reranker_model is None:
        _reranker_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
    return _reranker_model

def rerank_chunks(
    query: str,
    chunks: List[Dict[str, Any]],
    top_k: int = 10
) -> List[Dict[str, Any]]:
    """
    Reranks chunks using the cross-encoder/ms-marco-MiniLM-L-6-v2 model.

    The model scores each chunk based on its relevance to the query.
    Chunks are then sorted by their reranker score.

    Args:
        query: The user's question or search query
        chunks: List of chunks to rerank (from RRF or other methods)
        top_k: Number of top chunks to return

    Returns:
        List of top K chunks sorted by reranker score
    """
    if not chunks:
        return []

    # Load the model (only once)
    model = load_reranker_model()

    # Prepare query-chunk pairs for the model
    pairs = [[query, chunk["text"]] for chunk in chunks]

    # Score each chunk
    scores = model.predict(pairs)

    # Attach scores to chunks
    scored_chunks = []
    for chunk, score in zip(chunks, scores):
        chunk_copy = chunk.copy()
        chunk_copy["reranker_score"] = round(float(score), 4)
        scored_chunks.append(chunk_copy)

    # Sort by reranker score in descending order
    scored_chunks.sort(key=lambda x: x["reranker_score"], reverse=True)

    print(f"Reranker: Reranked {len(scored_chunks)} chunks, returning top {min(top_k, len(scored_chunks))}")
    if scored_chunks:
        pages = set(chunk["page"] for chunk in scored_chunks[:top_k])
        print(f"Reranker Top-{top_k} Pages: {sorted(pages)}")

    # Return top K chunks
    return scored_chunks[:top_k]
