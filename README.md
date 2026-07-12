<div align="center">

<h1>SearchX</h1>

<h3>Enterprise AI Document Assistant using Retrieval-Augmented Generation (RAG)</h3>

<p>
<img src="https://readme-typing-svg.demolab.com?font=Poppins&weight=600&size=26&duration=3500&pause=1000&color=8B5E3C&center=true&vCenter=true&width=700&lines=Enterprise+AI+Document+Assistant;Chat+with+Your+PDFs;RAG+%7C+Groq+%7C+ChromaDB+%7C+Flask;Fast+Semantic+Document+Search"/>
</p>

<p>
<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white">
<img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white">
<img src="https://img.shields.io/badge/ChromaDB-F28C28?style=for-the-badge">
<img src="https://img.shields.io/badge/Groq-F55036?style=for-the-badge">
<img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white">
</p>

</div>

---

# Overview

SearchX is an Enterprise AI-powered Document Assistant that enables users to upload PDF documents and interact with them using natural language. It combines Retrieval-Augmented Generation (RAG), semantic search, ChromaDB vector storage, and Groq LLMs to deliver accurate, context-aware responses with document citations.

---

# Features

<table>
<tr>
<td width="50%">

✔ Multi-PDF Upload

✔ Intelligent PDF Parsing

✔ Smart Chunking

✔ Semantic Embeddings

✔ ChromaDB Vector Database

✔ Hybrid Retrieval

</td>

<td width="50%">

✔ Groq LLM Integration

✔ AI Answer Generation

✔ Confidence Scores

✔ Source Citations

✔ Chat History

✔ Responsive UI

</td>
</tr>
</table>

---

# Tech Stack

| Technology | Usage |
|------------|-------|
| <img src="https://skillicons.dev/icons?i=python" width="22"/> Python | Backend |
| <img src="https://skillicons.dev/icons?i=flask" width="22"/> Flask | Web Framework |
| <img src="https://skillicons.dev/icons?i=html" width="22"/> HTML | Frontend |
| <img src="https://skillicons.dev/icons?i=css" width="22"/> CSS | Styling |
| <img src="https://skillicons.dev/icons?i=javascript" width="22"/> JavaScript | Client-side Logic |
| <img src="https://img.shields.io/badge/ChromaDB-orange?style=flat-square"/> ChromaDB | Vector Database |
| <img src="https://img.shields.io/badge/Groq-red?style=flat-square"/> Groq | Large Language Model |
| <img src="https://skillicons.dev/icons?i=sqlite" width="22"/> SQLite | Metadata Storage |

---

# Architecture

```text
                User
                  │
                  ▼
           Upload PDF Files
                  │
                  ▼
            PDF Parser
                  │
                  ▼
        Smart Chunk Generator
                  │
                  ▼
      Embedding Generation Model
                  │
                  ▼
          ChromaDB Vector Store
                  │
                  ▼
        Semantic Similarity Search
                  │
                  ▼
            Groq LLM (RAG)
                  │
                  ▼
      AI Response + Source Citation
```

---

# Installation

```bash
git clone https://github.com/yourusername/SearchX.git

cd SearchX

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt
```

Create `.env`

```env
GROQ_API_KEY=YOUR_API_KEY
GROQ_MODEL=llama-3.3-70b-versatile
```

Run

```bash
python app.py
```

---

# Project Structure

```text
SearchX/
│
├── app.py
├── config.py
├── database.py
├── llm/
├── parser/
├── embeddings/
├── retrieval/
├── chunking/
├── prompts/
├── vectordb/
├── static/
├── templates/
├── data/
│   ├── uploaded_pdfs/
│   └── chroma_db/
└── requirements.txt
```

---

# Future Improvements

- OCR Support
- DOCX & PPT Support
- Multi-document Comparison
- PDF Highlighting
- Streaming Responses
- User Authentication
- Cloud Deployment
- Enterprise Access Control

---

# Author

**Sapna Rathore**

AI & Data Science Engineering
