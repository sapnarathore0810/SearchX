import chromadb
from typing import List, Dict, Any
from config import CHROMA_DB_DIR

# Global variable to cache ChromaDB client
_chroma_client = None

def get_client() -> chromadb.PersistentClient:
    """
    Returns the cached persistent ChromaDB client.
    """
    global _chroma_client
    if _chroma_client is None:
        # Store the database locally inside the project
        _chroma_client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
    return _chroma_client

def get_collection(collection_name: str = "rag_chunks"):
    """
    Gets or creates a ChromaDB collection.
    """
    client = get_client()
    return client.get_or_create_collection(name=collection_name)

def store_chunks(embedded_chunks: List[Dict[str, Any]]) -> None:
    """
    Stores vector embeddings, text content, and metadata in ChromaDB.
    Avoids duplicate entries by using a combination of document name and chunk ID as the unique key.
    """
    if not embedded_chunks:
        return
        
    collection = get_collection()
    
    ids = []
    embeddings = []
    metadatas = []
    documents = []
    
    for chunk in embedded_chunks:
        meta = chunk["metadata"]
        # Generate a unique key to prevent duplicate records
        unique_id = f"{meta['document']}_chunk_{meta['chunk_id']}"
        
        ids.append(unique_id)
        embeddings.append(chunk["embedding"])
        metadatas.append(meta)
        documents.append(chunk["text"])
        
    # Store data in Chroma
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        metadatas=metadatas,
        documents=documents
    )

def get_total_chunks_count() -> int:
    """
    Returns the total number of chunks stored in the vector database.
    """
    try:
        collection = get_collection()
        return collection.count()
    except Exception:
        return 0
