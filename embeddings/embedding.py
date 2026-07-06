from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any

# Global variable to cache the model instance
_model_instance = None

def get_model() -> SentenceTransformer:
    """
    Loads and caches the BAAI/bge-small-en-v1.5 embedding model.
    """
    global _model_instance
    if _model_instance is None:
        # Load embedding model only once
        _model_instance = SentenceTransformer("BAAI/bge-small-en-v1.5")
    return _model_instance

def embed_chunks(chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Generates embeddings for a list of document chunks.
    
    Returns a list of dicts with original text, vector embedding, and metadata.
    """
    if not chunks:
        return []
        
    model = get_model()
    
    # Collect texts to embed
    texts = [chunk["text"] for chunk in chunks]
    
    # Create embeddings
    embeddings = model.encode(texts, convert_to_numpy=True).tolist()
    
    # Associate embeddings with chunk metadata
    embedded_chunks = []
    for idx, chunk in enumerate(chunks):
        embedded_chunks.append({
            "text": chunk["text"],
            "embedding": embeddings[idx],
            "metadata": {
                "document": chunk["document"],
                "page": chunk["page"],
                "chunk_id": chunk["chunk_id"]
            }
        })
        
    return embedded_chunks

def embed_query(query: str) -> List[float]:
    """
    Generates embedding for a single text query.
    """
    model = get_model()
    # Create query embedding
    embedding = model.encode(query, convert_to_numpy=True).tolist()
    return embedding
