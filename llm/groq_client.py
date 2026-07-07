import os
from dotenv import load_dotenv
from groq import Groq
from typing import List, Dict, Any

# Load environment variables
load_dotenv()

# Global client instance - loaded only once
_groq_client = None

def load_groq_client():
    """
    Loads the Groq client.
    Uses a global variable to ensure the client is loaded only once.
    """
    global _groq_client
    if _groq_client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables. Please set it in .env file.")
        
        _groq_client = Groq(api_key=api_key)
    return _groq_client

def generate_answer(
    query: str,
    chunks: List[Dict[str, Any]],
    prompt_template: str
) -> Dict[str, Any]:
    """
    Generates an answer using Groq's Llama 3.3 70B model based on the retrieved chunks.
    
    Args:
        query: The user's question
        chunks: List of retrieved chunks (top 5 from reranker)
        prompt_template: The RAG prompt template
        
    Returns:
        Dict containing the answer and source information
    """
    if not chunks:
        return {
            "answer": "No relevant chunks were retrieved from the documents.",
            "sources": []
        }
    
    try:
        # Load the client
        client = load_groq_client()
        
        # Build the context from chunks
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            context_parts.append(
                f"Chunk {i} (Document: {chunk['document']}, Page {chunk['page']}):\n{chunk['text']}"
            )
        context = "\n\n".join(context_parts)
        
        # Build the full prompt
        full_prompt = prompt_template.format(
            question=query,
            context=context
        )
        
        # Generate the answer using Llama 3.3 70B
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": full_prompt}
            ],
            temperature=0.3,
            max_tokens=1024
        )
        
        answer = response.choices[0].message.content
        
        # Extract source information
        sources = []
        for chunk in chunks:
            sources.append({
                "document": chunk["document"],
                "page": chunk["page"],
                "chunk_id": chunk["chunk_id"]
            })
        
        return {
            "answer": answer,
            "sources": sources
        }
        
    except ValueError as e:
        return {
            "answer": f"Configuration Error: {str(e)}",
            "sources": []
        }
    except Exception as e:
        return {
            "answer": f"Error generating answer: {str(e)}",
            "sources": []
        }
