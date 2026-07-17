from typing import List, Dict, Any
from embeddings.embedding import embed_query
from vectordb.database import get_collection

def search_vector_db(query: str, top_k: int = 10) -> List[Dict[str, Any]]:
    """
    Embeds the query and retrieves the Top K most similar chunks from ChromaDB.
    
    Args:
        query (str): The search query or question.
        top_k (int): Number of chunks to retrieve.
        
    Returns:
        List[Dict[str, Any]]: A list of retrieved chunks with metadata and text content.
    """
    if not query.strip():
        return []
        
    # Convert the question into an embedding
    query_embedding = embed_query(query)
    
    # Access the vector database collection
    collection = get_collection()
    
    # Search similar chunks
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )
    
    retrieved_chunks = []
    
    # Format and return top matching chunks
    if results and "documents" in results and results["documents"] and len(results["documents"]) > 0:
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        
        for idx in range(len(documents)):
            retrieved_chunks.append({
                "chunk_id": metadatas[idx]["chunk_id"],
                "document": metadatas[idx]["document"],
                "page": metadatas[idx]["page"],
                "text": documents[idx]
            })
    
    print(f"Vector Search: Retrieved {len(retrieved_chunks)} chunks")
    if retrieved_chunks:
        pages = set(chunk["page"] for chunk in retrieved_chunks)
        print(f"Vector Search Pages: {sorted(pages)}")
            
    return retrieved_chunks
