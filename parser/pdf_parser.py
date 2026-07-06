import fitz  # PyMuPDF
from pathlib import Path
from typing import List, Dict, Any

def parse_pdf(file_path: Path) -> List[Dict[str, Any]]:
    """
    Parses a PDF file and extracts text page by page.
    
    Args:
        file_path (Path): Path to the PDF file.
        
    Returns:
        List[Dict[str, Any]]: A list of dictionaries containing page number and text.
    """
    try:
        # Open the PDF file using PyMuPDF
        doc = fitz.open(file_path)
    except Exception as e:
        raise ValueError(f"Failed to open or parse the PDF file: {str(e)}")

    parsed_pages = []

    # Read every page in the document
    for page_index in range(len(doc)):
        page = doc[page_index]
        
        # Extract text blocks and join them with double newlines
        blocks = page.get_text("blocks")
        # b[4] is text, b[6] is block type (0 is text, 1 is image)
        text_blocks = [b[4].strip() for b in blocks if b[6] == 0 and b[4].strip()]
        text = "\n\n".join(text_blocks)
        
        # Page numbers are 1-based
        page_number = page_index + 1
        
        parsed_pages.append({
            "page": page_number,
            "text": text
        })

    # Close the document
    doc.close()
    
    return parsed_pages
