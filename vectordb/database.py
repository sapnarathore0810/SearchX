import chromadb
from typing import List, Dict, Any, Optional
from config import CHROMA_DB_DIR, UPLOAD_DIR
from pathlib import Path
import os
import re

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

def clear_database() -> None:
    """
    Clears all chunks from the vector database.
    """
    try:
        collection = get_collection()
        collection.delete(where={})
    except Exception:
        pass


def delete_document_embeddings(document_name: str) -> int:
    """
    Deletes all embeddings for a specific document from ChromaDB.
    Returns the number of chunks deleted.
    """
    try:
        collection = get_collection()
        # Get all chunks for this document
        results = collection.get(where={"document": document_name})
        
        if results and results['ids']:
            # Delete all chunks for this document
            collection.delete(ids=results['ids'])
            return len(results['ids'])
        return 0
    except Exception:
        return 0


def synchronize_database() -> Dict[str, int]:
    """
    Synchronizes ChromaDB with uploaded PDFs.
    Removes embeddings for documents that no longer exist in the upload directory.
    
    Returns:
        Dict with stats: uploaded_pdfs, indexed_pdfs, total_chunks, removed_chunks
    """
    print("Loading ChromaDB...")
    collection = get_collection()
    
    # Get all uploaded PDFs
    print("Checking uploaded files...")
    uploaded_pdfs = list(UPLOAD_DIR.glob("*.pdf")) if UPLOAD_DIR.exists() else []
    uploaded_filenames = set(pdf.name for pdf in uploaded_pdfs)
    
    # Get all documents from ChromaDB
    try:
        results = collection.get(include=["metadatas"])
        indexed_documents = set()
        
        if results and results['metadatas']:
            for meta in results['metadatas']:
                doc_name = meta.get('document')
                if doc_name:
                    indexed_documents.add(doc_name)
        
        # Find orphaned documents (indexed but not uploaded)
        orphaned_documents = indexed_documents - uploaded_filenames
        
        # Remove orphaned embeddings
        removed_chunks = 0
        for orphan_doc in orphaned_documents:
            chunks_removed = delete_document_embeddings(orphan_doc)
            removed_chunks += chunks_removed
            print(f"Removed {chunks_removed} chunks for orphaned document: {orphan_doc}")
        
        # Get final stats
        total_chunks = collection.count()
        
        stats = {
            'uploaded_pdfs': len(uploaded_pdfs),
            'indexed_pdfs': len(indexed_documents - orphaned_documents),
            'total_chunks': total_chunks,
            'removed_chunks': removed_chunks
        }
        
        print(f"Uploaded PDFs: {stats['uploaded_pdfs']}")
        print(f"Indexed PDFs: {stats['indexed_pdfs']}")
        print(f"Total Chunks: {stats['total_chunks']}")
        print(f"Removed {stats['removed_chunks']} orphan chunks")
        print("Database synchronized successfully")
        
        return stats
        
    except Exception as e:
        print(f"Error during synchronization: {e}")
        return {
            'uploaded_pdfs': len(uploaded_pdfs),
            'indexed_pdfs': 0,
            'total_chunks': 0,
            'removed_chunks': 0
        }


def clear_all_data() -> bool:
    """
    Clears all data: ChromaDB and uploaded PDFs.
    Recreates empty directories.
    """
    try:
        print("Clearing ChromaDB...")
        collection = get_collection()
        collection.delete(where={})
        
        print("Clearing uploaded PDFs...")
        if UPLOAD_DIR.exists():
            for pdf_file in UPLOAD_DIR.glob("*.pdf"):
                pdf_file.unlink()
        
        print("All data cleared successfully")
        return True
    except Exception as e:
        print(f"Error clearing data: {e}")
        return False


def detect_page_query(query: str) -> Optional[int]:
    """
    Detects if a query is asking for a specific page number.
    
    Args:
        query (str): The user's query.
        
    Returns:
        Optional[int]: The page number if detected, None otherwise.
    """
    # Patterns to detect page-specific queries
    patterns = [
        r'page\s+(\d+)',  # "page 5", "page 10"
        r'page\s+(\d+)\s*\?',  # "page 5?"
        r'what\s+(is|are|was|were)\s+(written|on|contained)\s+on\s+page\s+(\d+)',  # "what is on page 5"
        r'what\s+(is|are|was|were)\s+page\s+(\d+)',  # "what is page 5"
        r'summarize\s+page\s+(\d+)',  # "summarize page 5"
        r'tell\s+me\s+about\s+page\s+(\d+)',  # "tell me about page 5"
        r'show\s+me\s+page\s+(\d+)',  # "show me page 5"
        r'page\s+(\d+)\s+(summary|content|text|information)',  # "page 5 summary"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, query, re.IGNORECASE)
        if match:
            # Extract the page number (it's the last group in some patterns)
            page_num = match.group(match.lastindex)
            print(f"Detected page query: '{query}' -> Page {page_num}")
            return int(page_num)
    
    return None


def get_chunks_by_page(page_number: int, uploaded_filenames: set) -> List[Dict[str, Any]]:
    """
    Retrieves all chunks from a specific page number using metadata filtering.
    
    Args:
        page_number (int): The page number to retrieve.
        uploaded_filenames (set): Set of currently uploaded document filenames.
        
    Returns:
        List[Dict[str, Any]]: List of chunks from the specified page.
    """
    print(f"Retrieving chunks for page {page_number}")
    
    try:
        collection = get_collection()
        
        # Query ChromaDB with metadata filter for page number
        results = collection.get(
            where={"page": page_number},
            include=["documents", "metadatas"]
        )
        
        chunks = []
        if results and results["documents"]:
            for doc_text, meta in zip(results["documents"], results["metadatas"]):
                doc_name = meta.get("document")
                # Only include chunks from currently uploaded documents
                if doc_name and doc_name in uploaded_filenames:
                    chunks.append({
                        "text": doc_text,
                        "document": doc_name,
                        "page": meta["page"],
                        "chunk_id": meta["chunk_id"]
                    })
        
        print(f"Retrieved {len(chunks)} chunks from page {page_number}")
        retrieved_pages = set(chunk["page"] for chunk in chunks)
        print(f"Retrieved pages: {sorted(retrieved_pages)}")
        
        return chunks
        
    except Exception as e:
        print(f"Error retrieving chunks by page: {e}")
        return []
