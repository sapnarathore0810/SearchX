# 🚀 SearchX – Enterprise AI Document Assistant

<p align="center">

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-black?logo=flask)
![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-blueviolet)
![Groq](https://img.shields.io/badge/LLM-Groq-orange)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Completed-success)

</p>

---

# 📖 Overview

**SearchX** is an AI-powered Enterprise Document Assistant that enables users to upload PDF documents and interact with them using natural language.

Unlike traditional document search, SearchX combines **Hybrid Retrieval**, **BM25**, **Vector Search**, **Reciprocal Rank Fusion (RRF)**, **Cross-Encoder Reranking**, and **Large Language Models (LLMs)** to deliver highly accurate, context-aware answers with page citations.

The system is designed to reduce manual document analysis while improving retrieval accuracy and minimizing hallucinations.

---

# ✨ Features

- 📄 Upload and analyze PDF documents
- 🤖 AI-powered document question answering
- 🔍 Hybrid Search (Vector + BM25)
- 🧠 Semantic Retrieval
- 📑 Page-Specific Retrieval
- 🎯 Cross-Encoder Reranking
- 🔄 Reciprocal Rank Fusion (RRF)
- 📚 Source Citations with Page Numbers
- 📊 Confidence Score
- 💬 Conversation History
- ⚡ Groq Llama 3.3 Integration
- 🎨 Modern Flask Web Interface
- 🚫 Hallucination Prevention

---

# 🏗 System Architecture

```text
                    User
                      │
                      ▼
               Upload PDF
                      │
                      ▼
              PDF Processing
                      │
        ┌─────────────┴─────────────┐
        ▼                           ▼
   Smart Chunking             Metadata Extraction
        │                           │
        └─────────────┬─────────────┘
                      ▼
               Embedding Generation
            (BAAI/bge-small-en-v1.5)
                      │
                      ▼
                  ChromaDB
                      │
        ┌─────────────┴─────────────┐
        ▼                           ▼
      BM25                   Vector Search
        │                           │
        └─────────────┬─────────────┘
                      ▼
          Reciprocal Rank Fusion
                      │
                      ▼
         Cross-Encoder Reranker
                      │
                      ▼
              Top Relevant Chunks
                      │
                      ▼
              Groq Llama 3.3 LLM
                      │
                      ▼
      Answer + Citations + Confidence
```

---

# 🛠 Tech Stack

## Backend

- Flask
- Python
- SQLite
- ChromaDB

## AI & Machine Learning

- Groq API
- Llama 3.3 70B
- Sentence Transformers
- BAAI/bge-small-en-v1.5
- BAAI/bge-reranker-base
- rank-bm25

## Frontend

- HTML5
- CSS3
- JavaScript

---

# 🔥 AI Pipeline

```
PDF Upload
      ↓
Text Extraction
      ↓
Smart Chunking
      ↓
Embedding Generation
      ↓
Store in ChromaDB
      ↓
Hybrid Retrieval
(Vector + BM25)
      ↓
Reciprocal Rank Fusion
      ↓
Cross-Encoder Reranking
      ↓
Groq LLM
      ↓
Final Answer
```

---

# 📂 Project Structure

```
SearchX/

├── app.py
├── config.py
├── requirements.txt
│
├── llm/
├── prompts/
├── retrieval/
├── vectordb/
├── templates/
├── static/
├── utils/
├── uploads/
└── data/
```

---

# 🚀 Installation

## Clone Repository

```bash
git clone https://github.com/sapnarathore0810/SearchX.git

cd SearchX
```

---

## Create Virtual Environment

```bash
python -m venv venv
```

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Environment

Create a `.env` file

```env
GROQ_API_KEY=your_api_key_here
```

---

## Run Application

```bash
python app.py
```

---

# 💡 Example Questions

## General Questions

- What is this document about?
- Summarize the document.
- Generate an executive summary.

## Page Queries

- What is written on page 18?
- Summarize page 10.
- Explain page 25.

## Comparison

- Compare Collections and Field Audit.
- Compare Section A and Section B.

## Recommendations

- List all recommendations.
- What improvements are suggested?

---

# 🎯 Key Capabilities

| Feature | Supported |
|----------|-----------|
| PDF Upload | ✅ |
| Smart Chunking | ✅ |
| Vector Search | ✅ |
| BM25 Search | ✅ |
| Hybrid Search | ✅ |
| RRF | ✅ |
| Cross-Encoder Reranking | ✅ |
| Page Retrieval | ✅ |
| Source Citations | ✅ |
| Confidence Score | ✅ |
| Hallucination Prevention | ✅ |
| Conversation History | ✅ |

---

# 📸 Screenshots

> Add screenshots of:

- Home Page
- Upload Interface
- Chat Interface
- Document Analysis
- Source Citations

---

# 🔮 Future Scope

- Support for DOCX, PPTX, and TXT
- OCR for scanned PDFs
- Multi-document querying
- Multi-language document support
- Voice-based document interaction
- Cloud deployment
- User authentication and role management

---

# 👩‍💻 Author

**Sapna Rathore**

Artificial Intelligence & Data Science Student

GitHub: https://github.com/sapnarathore0810

LinkedIn: *(Add your LinkedIn profile here)*

---

# ⭐ If you found this project useful, consider giving it a star!
