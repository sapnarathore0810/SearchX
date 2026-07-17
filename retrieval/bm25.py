from rank_bm25 import BM25Okapi
from typing import List, Dict, Any

def tokenize(text: str) -> List[str]:
    """
    Simple whitespace tokenizer — lowercases and splits on spaces.
    """
    return text.lower().split()

def build_bm25_index(chunks: List[Dict[str, Any]]):
    """
    Build a BM25 index from a list of chunk dicts.
    Returns the BM25 index and the original chunk list (order preserved).
    """
    if not chunks:
        return None, []

    # Tokenize every chunk's text
    tokenized_corpus = [tokenize(chunk["text"]) for chunk in chunks]

    # Build BM25 index
    index = BM25Okapi(tokenized_corpus)
    return index, chunks

def bm25_search(query: str, chunks: List[Dict[str, Any]], top_k: int = 10) -> List[Dict[str, Any]]:
    """
    Search using BM25 keyword matching.
    Returns the top_k most relevant chunks.
    """
    if not query.strip():
        return []

    if not chunks:
        return []

    # Build BM25 index from chunks
    index, corpus = build_bm25_index(chunks)
    if index is None:
        return []

    # Tokenize the query
    tokenized_query = tokenize(query)

    # Search using keywords
    scores = index.get_scores(tokenized_query)

    # Pair each chunk with its BM25 score
    scored_chunks = list(zip(scores, corpus))

    # Sort by score descending and return top_k
    scored_chunks.sort(key=lambda x: x[0], reverse=True)

    # Return top matching chunks (skip zero-score chunks)
    top_chunks = [chunk for score, chunk in scored_chunks[:top_k] if score > 0]

    print(f"BM25 Search: Retrieved {len(top_chunks)} chunks")
    if top_chunks:
        pages = set(chunk["page"] for chunk in top_chunks)
        print(f"BM25 Search Pages: {sorted(pages)}")

    return top_chunks
