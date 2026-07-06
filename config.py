import os
from pathlib import Path

# Paths configuration
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "data" / "uploaded_pdfs"
CHROMA_DB_DIR = BASE_DIR / "data" / "chroma_db"

# Ensure directories exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CHROMA_DB_DIR, exist_ok=True)

# Chunking thresholds
MAX_CHUNK_CHAR_LIMIT = 1200  # Target maximum characters per chunk
MIN_CHUNK_CHAR_LIMIT = 100   # Minimum characters to consider a paragraph meaningful
HEADING_MAX_LENGTH = 100     # Maximum length of a line to be considered a heading
