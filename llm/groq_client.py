import os
from dotenv import load_dotenv
from groq import Groq
from typing import List, Dict, Any

# Load environment variables
load_dotenv()

# Debug: Check if API key is loaded
api_key = os.getenv("GROQ_API_KEY")
print(f"GROQ_API_KEY Loaded: {'Yes' if api_key else 'No'}")
if api_key:
    print(f"API Key Length: {len(api_key)} characters")

# Get model name from environment or use default
DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_MODEL = os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL)
print(f"Groq Model: {GROQ_MODEL}")

# Check for proxy settings
http_proxy = os.getenv("HTTP_PROXY") or os.getenv("http_proxy")
https_proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")
if http_proxy or https_proxy:
    print(f"Proxy configured - HTTP: {http_proxy}, HTTPS: {https_proxy}")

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
        
        print("Initializing Groq client...")
        
        # Check for proxy settings
        http_proxy = os.getenv("HTTP_PROXY") or os.getenv("http_proxy")
        https_proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")
        
        if http_proxy or https_proxy:
            import httpx
            proxies = {}
            if http_proxy:
                proxies["http://"] = http_proxy
            if https_proxy:
                proxies["https://"] = https_proxy
            http_client = httpx.Client(proxies=proxies, timeout=60.0, verify=False)
            _groq_client = Groq(api_key=api_key, http_client=http_client)
            print(f"Groq client initialized with proxy")
        else:
            # Try with httpx client and extended timeout
            import httpx
            http_client = httpx.Client(timeout=60.0)
            _groq_client = Groq(api_key=api_key, http_client=http_client)
            print("Groq client initialized successfully with extended timeout")
        
        print(f"Groq Connected ✓")
        print(f"Model: {GROQ_MODEL}")
    return _groq_client

def test_groq_connection():
    """
    Test function to verify Groq API connection.
    Sends a simple "Hello" message and prints the response.
    Tests multiple models to find a working one.
    """
    models_to_test = [
        "llama-3.1-8b-instant",
        "llama-3.1-70b-versatile",
        "mixtral-8x7b-32768",
        "gemma-7b-it"
    ]
    
    for model in models_to_test:
        try:
            client = load_groq_client()
            print(f"Testing Groq connection with model: {model}...")
            
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=50
            )
            
            print(f"✓ Groq connection successful with model: {model}!")
            print(f"Response: {response.choices[0].message.content}")
            return model  # Return the working model
        except Exception as e:
            print(f"✗ Model {model} failed: {type(e).__name__} - {str(e)}")
            continue
    
    print("✗ All models failed. Check API key and network connection.")
    return None

def generate_answer(
    query: str,
    chunks: List[Dict[str, Any]],
    prompt_template: str,
    conversation_history: List[Dict[str, str]] = None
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
        
        # Build the user message using the RAG prompt template
        user_message = prompt_template.format(
            question=query,
            context=context
        )
        
        # System message to enforce strict context-based answering
        system_message = """You are a professional enterprise document assistant.

Answer ONLY using the information provided in the retrieved context.

If the answer is explicitly present in the context, provide a direct and factual answer.

If the answer is partially available, provide the available information and clearly state what is missing.

Never use outside knowledge, assumptions, or information not present in the context.

Never hallucinate or make up information.

If multiple chunks contain the same information, merge them into one clean, coherent answer.

If the answer is a number, duration, date, policy, or requirement, state it directly first, then provide a brief explanation.

Be concise, factual, and professional.

If the answer is completely absent from the context, reply exactly: "The uploaded documents do not contain enough information to answer this question."""
        
        # Build messages array with conversation history
        messages = [{"role": "system", "content": system_message}]
        
        # Add conversation history if provided
        if conversation_history:
            for msg in conversation_history[-5:]:  # Last 5 messages for context
                messages.append({"role": msg["role"], "content": msg["message"]})
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        # Generate the answer using the configured model with system and user messages
        print(f"Generating answer using model: {GROQ_MODEL}")
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=0,
            max_tokens=600
        )
        
        answer = response.choices[0].message.content
        
        # Extract unique source information (remove duplicates by document and page)
        unique_sources = {}
        for chunk in chunks:
            key = (chunk["document"], chunk["page"])
            if key not in unique_sources:
                unique_sources[key] = {
                    "document": chunk["document"],
                    "page": chunk["page"]
                }
        
        # Convert to list sorted by document name and page number
        sources = sorted(
            unique_sources.values(),
            key=lambda x: (x["document"], x["page"])
        )
        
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
        # Improved error handling with detailed information
        error_msg = str(e)
        print(f"Groq API Error: {error_msg}")
        
        # Check for model-related errors
        if "model" in error_msg.lower() or "404" in error_msg or "not found" in error_msg.lower():
            detailed_error = f"""The selected Groq model is no longer supported. Please update GROQ_MODEL in your .env file.

Current model: {GROQ_MODEL}

Available models include:
- llama-3.3-70b-versatile
- llama-3.1-70b-versatile
- llama-3.1-8b-instant
- mixtral-8x7b-32768
- gemma-7b-it"""
            return {
                "answer": detailed_error,
                "sources": []
            }
        
        # Try to extract more details from the error
        status_code = "Unknown"
        if hasattr(e, 'status_code'):
            status_code = e.status_code
        
        detailed_error = f"""Groq API Error
Status Code: {status_code}
Error Message: {error_msg}
Possible Cause: Invalid API key, model not available, or rate limit exceeded
Suggested Fix: Check GROQ_API_KEY in .env file, verify model name, or try again later"""
        
        return {
            "answer": detailed_error,
            "sources": []
        }
