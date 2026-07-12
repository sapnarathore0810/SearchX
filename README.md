╔══════════════════════════════════════════════════╗
             🔍 SearchX
      Enterprise AI Document Assistant
   Chat with PDFs using RAG + Groq + ChromaDB
╚══════════════════════════════════════════════════╝


<div align="center">

# 🔍 SearchX

### Enterprise AI Document Assistant using Retrieval-Augmented Generation (RAG)

<img src="https://readme-typing-svg.demolab.com?font=Poppins&weight=600&size=28&duration=3500&pause=1000&color=A66B3D&center=true&vCenter=true&width=700&lines=Enterprise+AI+Document+Assistant;Chat+with+your+PDFs;Powered+by+RAG+%2B+Groq+%2B+ChromaDB;Built+using+Flask+and+Python" />

![Python](https://img.shields.io/badge/Python-3.10-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-Web_App-black?style=for-the-badge&logo=flask)
![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-orange?style=for-the-badge)
![Groq](https://img.shields.io/badge/LLM-Groq-red?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

</div>

---

# 📖 Overview

SearchX is an **Enterprise Retrieval-Augmented Generation (RAG)** platform that allows users to upload PDF documents and interact with them through natural language.

Instead of searching manually through hundreds of pages, SearchX retrieves only the relevant sections from uploaded documents and uses an AI language model to generate accurate, contextual answers with document citations.

---

# ✨ Features

✅ Upload one or multiple PDF documents

✅ Automatic document parsing

✅ Intelligent document chunking

✅ Semantic vector embeddings

✅ ChromaDB vector database

✅ AI-powered question answering

✅ Source citations with page numbers

✅ Confidence score for every answer

✅ Multiple chat conversations

✅ Persistent chat history

✅ Duplicate PDF detection

✅ Modern responsive interface

✅ Processing progress indicator

---

# 🖼️ Project Preview

> Add your screenshots here after uploading them.

| Landing Page | Chat Interface |
|--------------|---------------|
| ![](screenshots/home.png) | ![](screenshots/chat.png) |

---

# 🏗️ System Architecture

```text
                 User
                  │
                  ▼
          Upload PDF Documents
                  │
                  ▼
             PDF Parser
                  │
                  ▼
        Smart Document Chunking
                  │
                  ▼
         Embedding Generation
                  │
                  ▼
        ChromaDB Vector Database
                  │
                  ▼
         Semantic Retrieval
                  │
                  ▼
         Groq Large Language Model
                  │
                  ▼
        AI Generated Response
                  │
                  ▼
       Source Citation + Confidence
```

---

# 🧠 Technology Stack

| Technology | Purpose |
|------------|----------|
| Python | Backend |
| Flask | Web Framework |
| HTML/CSS/JavaScript | Frontend |
| ChromaDB | Vector Database |
| Sentence Transformers | Embeddings |
| Groq API | LLM |
| SQLite | Metadata Storage |
| PyMuPDF | PDF Parsing |

---

# ⚙️ Installation

Clone the repository

```bash
git clone https://github.com/yourusername/SearchX.git

cd SearchX
```

Create virtual environment

```bash
python -m venv venv
```

Activate environment

Windows

```bash
venv\Scripts\activate
```

Linux / Mac

```bash
source venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Create a `.env`

```env
GROQ_API_KEY=YOUR_API_KEY
GROQ_MODEL=llama-3.3-70b-versatile
```

Run

```bash
python app.py
```

Open

```
http://127.0.0.1:5000
```

---

# 🚀 How it Works

## Step 1

Upload PDF documents

↓

## Step 2

Documents are parsed into text

↓

## Step 3

Text is divided into semantic chunks

↓

## Step 4

Chunks are converted into embeddings

↓

## Step 5

Embeddings are stored in ChromaDB

↓

## Step 6

User asks a question

↓

## Step 7

Relevant chunks are retrieved

↓

## Step 8

Groq generates the answer

↓

## Step 9

Answer is shown with citations

---

# 📂 Project Structure

```text
SearchX
│
├── app.py
├── config.py
├── database.py
│
├── parser
├── embeddings
├── retrieval
├── prompts
├── chunking
├── vectordb
├── llm
│
├── static
│
├── templates
│
├── data
│     ├── uploaded_pdfs
│     └── chroma_db
│
└── requirements.txt
```

---

# 💬 Example Questions

```
Summarize this document.

What are the recommendations?

Compare Collections and Field Audit.

Explain page 10.

Who is responsible for compliance?

List all key findings.

Give me all recommendations.

```

---

# 📊 Future Enhancements

- OCR support
- DOCX support
- Excel support
- Image understanding
- Multi-document comparison
- Authentication
- User accounts
- Cloud deployment
- Streaming AI responses
- Highlight retrieved text inside PDFs

---

# 🎯 Learning Outcomes

This project demonstrates practical implementation of

- Retrieval-Augmented Generation (RAG)
- Semantic Search
- Vector Databases
- LLM Integration
- Flask Development
- Embedding Models
- Enterprise Document Search

---

# 👩‍💻 Author

**Sapna Rathore**

AI & Data Science Engineering

---

<div align="center">

### ⭐ If you like this project, don't forget to star the repository!

<img src="https://readme-typing-svg.demolab.com?font=Poppins&size=22&pause=1000&color=A66B3D&center=true&vCenter=true&width=500&lines=Thanks+for+visiting!;Happy+Coding!;Made+with+❤️+using+Python" />

</div>
