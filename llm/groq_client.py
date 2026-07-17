import os
import re
from dotenv import load_dotenv
from groq import Groq
from typing import List, Dict, Any, Tuple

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


def classify_query_type(query: str) -> Tuple[str, int]:
    """
    Classifies the user's query into complexity categories and returns appropriate max_tokens.

    Category A (Simple): Short factual answers - max_tokens = 500
    Category B (Medium): Moderate synthesis - max_tokens = 800
    Category C (Complex): Multi-page synthesis - max_tokens = 1200

    Args:
        query (str): The user's question

    Returns:
        Tuple[str, int]: (category_name, max_tokens)
    """
    query_lower = query.lower().strip()

    # Category C - High Complexity (Multi-page synthesis)
    complex_keywords = [
        'executive summary',
        'summarize the entire',
        'summarize the whole',
        'summarize the document',
        'summarize the report',
        'compare all',
        'compare every',
        'action plan',
        'list every recommendation',
        'list all recommendations',
        'comprehensive summary',
        'complete summary',
        'full summary',
        'overall summary',
        'entire document',
        'whole document',
        'all sections',
        'all functions',
        'all topics',
        'detailed analysis',
        'in-depth analysis'
    ]

    for keyword in complex_keywords:
        if keyword in query_lower:
            print(f"[QUERY TYPE] Complex")
            print(f"[max_tokens] 1200")
            return ("Complex", 1200)

    # Category C - Comparison questions (require synthesis of multiple sections)
    comparison_patterns = [
        r'compare\s+\w+\s+and\s+\w+',  # "compare X and Y"
        r'difference\s+between\s+\w+\s+and\s+\w+',  # "difference between X and Y"
        r'similarities?\s+between\s+\w+\s+and\s+\w+',  # "similarities between X and Y"
        r'vs\s+',  # "X vs Y"
    ]

    for pattern in comparison_patterns:
        if re.search(pattern, query_lower):
            print(f"[QUERY TYPE] Complex")
            print(f"[max_tokens] 1200")
            return ("Complex", 1200)

    # Category B - Medium Complexity (Moderate synthesis)
    medium_keywords = [
        'explain',
        'describe',
        'summarize',
        'recommendation',
        'recommendations',
        'findings',
        'conclusion',
        'conclusions',
        'analysis',
        'overview',
        'details',
        'key points',
        'main points',
        'highlights',
        'summary of',
        'explain the',
        'describe the',
        'what are the',
        'list the',
        'what is the purpose',
        'what is the objective',
        'what is the goal',
        'how does',
        'how do',
        'why is',
        'why does',
        'section',
        'chapter'
    ]

    for keyword in medium_keywords:
        if keyword in query_lower:
            print(f"[QUERY TYPE] Medium")
            print(f"[max_tokens] 800")
            return ("Medium", 800)

    # Category A - Simple Fact Questions (Short factual answers)
    # Default to Simple if no complex or medium keywords found
    print(f"[QUERY TYPE] Simple")
    print(f"[max_tokens] 500")
    return ("Simple", 500)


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
        # Classify query type and determine max_tokens
        query_type, max_tokens = classify_query_type(query)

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

Synthesize information from multiple chunks into a coherent, comprehensive answer.

If the answer can be reasonably inferred from the retrieved context, provide that answer confidently.

Use professional phrases like "Based on the uploaded document...", "The document indicates that...", "According to the uploaded report...", or "The uploaded PDF explains that..." to introduce your answers.

Never use outside knowledge, assumptions, or information not present in the context.

Never hallucinate or make up information.

Provide direct, factual answers without hesitation when the context clearly contains the information.

If the answer is partially available, provide the available information and clearly state what is missing.

When asked for a summary or executive summary, provide an actual synthesized summary of the key points, not a description of the document structure.

When asked to compare two sections or topics, provide a structured comparison using bullet points or a table format showing similarities and differences.

When asked for recommendations, list all recommendations found in the context with their details.

When asked about purpose or objectives, infer and state the purpose clearly if the context provides relevant information.

If multiple chunks contain the same information, merge them into one clean, coherent answer.

If the answer is a number, duration, date, policy, or requirement, state it directly first, then provide a brief explanation.

Be concise, factual, and professional.

When citing information, naturally mention the page number if available.

Only cite pages that are explicitly mentioned in the retrieved context. Never fabricate citations.

Use generic terms like "uploaded document", "uploaded report", or "uploaded PDF" instead of specific document types unless the context specifies the type.

Only state "The uploaded document does not contain enough information to answer this question" when the retrieved context truly contains no relevant information to the question.

Avoid repetitive phrases like "does not explicitly state" or "not mentioned" when the context provides relevant information."""
        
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
            max_tokens=max_tokens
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
