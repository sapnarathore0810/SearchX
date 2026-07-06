# Enterprise RAG System - Phase 1 (Document Ingestion Pipeline)

This project forms the **Document Ingestion Pipeline** (Phase 1) for the Enterprise Retrieval-Augmented Generation (RAG) System. It provides a clean Streamlit interface to upload multiple PDF files, parse their structure, clean internal wrap breaks, and chunk them semantically based on headings and paragraphs.

## Project Structure

```text
Enterprise-RAG/
│── app.py
│── config.py
│── requirements.txt
│── README.md
├── data/
│   └── uploaded_pdfs/
├── parser/
│   └── pdf_parser.py
├── chunking/
│   └── smart_chunk.py
```

## Features

1. **Multi-PDF Upload**: Upload several documents at once. Files are saved and organized inside `data/uploaded_pdfs/`.
2. **Structural Parsing**: Pages and page numbers are preserved using `PyMuPDF` (fitz).
3. **Smart Chunking**: Text is chunked based on headings and paragraph structure instead of rigid word counts. Headings start new chunks automatically, and small paragraphs are grouped together until they reach configured limits.
4. **Summary Stats**: Displays ingestion summaries (Count of PDFs, pages, and chunks) matching Phase 1 specifications.
5. **Robust Error Handling**: Gracefully reports empty file selections, invalid PDF formats, and empty (scanned image) documents.

## Installation

1. Clone or download this project.
2. Ensure you have Python installed.
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

Start the Streamlit application from the `Enterprise-RAG/` directory:
```bash
streamlit run app.py
```

Open the local URL displayed in your command prompt (usually `http://localhost:8501`) to access the interface.
