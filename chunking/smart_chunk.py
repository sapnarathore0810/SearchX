import re
from typing import List, Dict, Any
from config import MAX_CHUNK_CHAR_LIMIT, HEADING_MAX_LENGTH

def is_heading(text: str) -> bool:
    """
    Determines if a paragraph is likely a heading based on length and patterns.
    
    Args:
        text (str): The cleaned text of a paragraph block.
        
    Returns:
        bool: True if the text matches heading heuristics, False otherwise.
    """
    text = text.strip()
    if not text:
        return False
        
    # Headings are short and usually single-line
    if len(text) > HEADING_MAX_LENGTH or "\n" in text:
        return False
        
    # Check for common numbered heading patterns (e.g., "1. Introduction", "Section 3: ...")
    numbered_pattern = r'^(\d+(\.\d+)*|Section\s+\d+|Chapter\s+\d+|[A-Z]\.)\s+[A-Z]'
    if re.match(numbered_pattern, text):
        return True
        
    # Check if heading is uppercase or in title case
    if text.isupper() or text.istitle():
        # Ensure it contains actual letters, not just numbers or symbols
        letters = [char for char in text if char.isalpha()]
        if len(letters) > 3:
            return True
            
    return False

def chunk_document(document_name: str, parsed_pages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Chunks parsed page text based on headings and paragraphs rather than a fixed token size.
    
    Args:
        document_name (str): Name of the PDF file.
        parsed_pages (List[Dict[str, Any]]): Structured pages list with keys 'page' and 'text'.
        
    Returns:
        List[Dict[str, Any]]: List of chunks with document info, page number, chunk ID, and text.
    """
    chunks = []
    chunk_id = 1
    
    current_chunk_text = ""
    current_page = None
    
    for page_data in parsed_pages:
        page_num = page_data["page"]
        raw_text = page_data["text"]
        
        # Split text into paragraphs based on blank lines
        paragraphs = re.split(r'\n\s*\n', raw_text)
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
                
            # Clean up line breaks within a single paragraph
            cleaned_para = " ".join([line.strip() for line in para.split("\n") if line.strip()])
            
            # Check if this paragraph acts as a heading
            if is_heading(cleaned_para):
                # Save the current chunk before starting a new one for the heading
                if current_chunk_text:
                    chunks.append({
                        "document": document_name,
                        "page": current_page,
                        "chunk_id": chunk_id,
                        "text": current_chunk_text
                    })
                    chunk_id += 1
                
                # Start new chunk with the heading text
                current_chunk_text = cleaned_para
                current_page = page_num
            else:
                # If current chunk is empty, initialize it with this paragraph
                if not current_chunk_text:
                    current_chunk_text = cleaned_para
                    current_page = page_num
                else:
                    # Check if adding the paragraph would exceed the chunk size threshold
                    potential_text = current_chunk_text + "\n\n" + cleaned_para
                    if len(potential_text) > MAX_CHUNK_CHAR_LIMIT:
                        # Save current chunk and start a new chunk
                        chunks.append({
                            "document": document_name,
                            "page": current_page,
                            "chunk_id": chunk_id,
                            "text": current_chunk_text
                        })
                        chunk_id += 1
                        current_chunk_text = cleaned_para
                        current_page = page_num
                    else:
                        current_chunk_text = potential_text
                        
    # Append the last remaining chunk
    if current_chunk_text:
        chunks.append({
            "document": document_name,
            "page": current_page,
            "chunk_id": chunk_id,
            "text": current_chunk_text
        })
        
    return chunks
