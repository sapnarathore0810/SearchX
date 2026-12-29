<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:071525,50:155E75,100:22D3EE&height=230&text=SearchX&fontSize=76&fontColor=FFFFFF&fontAlignY=38&desc=Enterprise%20AI%20Document%20Assistant&descSize=20&descAlignY=60&animation=fadeIn" width="100%"/>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=20&duration=3000&pause=1000&color=22D3EE&center=true&vCenter=true&width=750&lines=Transform+Documents+into+Intelligence;Advanced+Retrieval-Augmented+Generation;Hybrid+Search+%7C+BM25+%2B+Vector+Search;Cross-Encoder+Reranking+%7C+RRF;Ask+Questions.+Find+Evidence.+Get+Answers." />

<br/>

### Intelligent Document Search. Context-Aware Answers. Verifiable Sources.

**An AI-powered document intelligence platform built using advanced Retrieval-Augmented Generation (RAG), hybrid information retrieval and Large Language Models.**

<br/>

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-FF6B6B?style=for-the-badge)
![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge)
![RAG](https://img.shields.io/badge/Advanced_RAG-0891B2?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

<br/>

![Stars](https://img.shields.io/github/stars/sapnarathore0810/SearchX?style=flat-square&color=22D3EE)
![Forks](https://img.shields.io/github/forks/sapnarathore0810/SearchX?style=flat-square&color=22D3EE)
![Last Commit](https://img.shields.io/github/last-commit/sapnarathore0810/SearchX?style=flat-square&color=22D3EE)
![Languages](https://img.shields.io/github/languages/count/sapnarathore0810/SearchX?style=flat-square&color=22D3EE)
![Repo Size](https://img.shields.io/github/repo-size/sapnarathore0810/SearchX?style=flat-square&color=22D3EE)

<br/>

[Overview](#-overview) •
[Features](#-key-features) •
[Architecture](#-system-architecture) •
[AI Pipeline](#-ai-engineering-pipeline) •
[Installation](#-getting-started) •
[Developer](#-developer)

</div>

---

## 📖 Overview

**SearchX** is an AI-powered Enterprise Document Assistant designed to transform complex PDF documents into an interactive and searchable knowledge base.

Traditional document search relies heavily on keyword matching, requiring users to manually read lengthy documents to find relevant information.

SearchX addresses this problem through an advanced **Retrieval-Augmented Generation (RAG)** architecture that combines:

- Semantic Vector Search
- BM25 Keyword Retrieval
- Hybrid Information Retrieval
- Reciprocal Rank Fusion (RRF)
- Cross-Encoder Reranking
- Context-Grounded LLM Generation
- Page-Level Source References

The platform enables users to upload PDF documents, ask natural-language questions, generate summaries, compare information and retrieve relevant evidence.

> SearchX is more than a PDF chatbot — it is a full-stack AI document intelligence system designed around advanced information retrieval.

---

## 🎯 Problem Statement

Organizations, researchers and students frequently work with large volumes of unstructured documents, including:

- Corporate reports
- Research papers
- Business policies
- Technical manuals
- Audit reports
- Academic documents
- Operational guidelines

Manually searching through these documents is time-consuming, inefficient and prone to overlooking important information.

SearchX simplifies document analysis by allowing users to interact with documents through natural-language conversations.

### Traditional Search vs SearchX

| Traditional Document Search | SearchX |
|---|---|
| Exact keyword matching | Semantic and keyword retrieval |
| Manual document reading | AI-powered answer generation |
| Limited contextual understanding | Context-aware retrieval |
| Manual page navigation | Page-specific search |
| Repeated manual searches | Conversational interaction |
| User synthesizes information | AI synthesizes retrieved evidence |
| Limited search diagnostics | Retrieval-stage diagnostics |

---

## ✨ Key Features

### 📄 Document Intelligence

- Multiple PDF uploads
- Automated PDF text extraction
- Page-aware document chunking
- Document metadata extraction
- Duplicate content detection using SHA-256
- Document replacement and management

### 🔍 Advanced Information Retrieval

- Dense vector search
- Sparse BM25 keyword search
- Hybrid retrieval pipeline
- Reciprocal Rank Fusion
- Cross-Encoder Reranking
- Page-specific metadata filtering

### 🧠 Artificial Intelligence

- Groq Llama 3.3 70B integration
- Context-grounded answer generation
- Document summarization
- Information comparison
- Adaptive response token budgets
- Prompt-based hallucination mitigation
- Document and page references

### 💬 Conversational Experience

- Interactive chat interface
- Persistent conversation history
- Conversation management
- Chat title editing
- TXT and Markdown chat export
- Settings management

### 📊 Retrieval Diagnostics

- Vector retrieval candidate count
- BM25 retrieval candidate count
- Hybrid retrieval results
- RRF results
- Reranked candidate count
- Final context chunk count
- End-to-end response time

---

## 🛠️ Technology Stack

<div align="center">

<img src="https://skillicons.dev/icons?i=python,flask,sqlite,html,css,js,git,github&theme=dark" />

</div>

<br/>

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Flask | Backend and API development |
| HTML5 | Frontend structure |
| CSS3 | User interface styling |
| JavaScript | Frontend interactivity |
| SQLite | Conversation and document metadata |
| ChromaDB | Vector database |
| PyMuPDF | PDF processing |
| Sentence Transformers | Text embeddings |
| BAAI/bge-small-en-v1.5 | Semantic embedding model |
| BM25 | Keyword-based retrieval |
| RRF | Retrieval rank fusion |
| BAAI/bge-reranker-base | Cross-encoder reranking |
| Groq API | LLM inference |
| Llama 3.3 70B | Answer generation |

---

## 🏗️ System Architecture

SearchX consists of two major pipelines:

1. Document Ingestion Pipeline
2. Intelligent Question Answering Pipeline

### Document Ingestion Pipeline

```mermaid
flowchart TD
    A[User Uploads PDF] --> B[File Validation]
    B --> C[SHA-256 Duplicate Detection]
    C --> D[PDF Text Extraction]
    D --> E[Smart Chunking]
    E --> F[Page Metadata Extraction]
    F --> G[Embedding Generation]
    G --> H[(ChromaDB Vector Database)]
    F --> I[(SQLite Metadata)]

    style A fill:#0891b2,color:#fff
    style D fill:#2563eb,color:#fff
    style E fill:#2563eb,color:#fff
    style G fill:#7c3aed,color:#fff
    style H fill:#059669,color:#fff
    style I fill:#059669,color:#fff
```

### Intelligent Question Answering Pipeline

```mermaid
flowchart TD
    A[User Question] --> B{Query Type Detection}

    B -->|Semantic Query| C[Vector Search]
    B -->|Semantic Query| D[BM25 Search]

    C --> E[Reciprocal Rank Fusion]
    D --> E

    E --> F[Cross-Encoder Reranking]
    F --> G[Top 5 Relevant Chunks]

    B -->|Page Specific Query| H[Metadata Filtering]

    G --> I[Context Construction]
    H --> I

    I --> J[Groq Llama 3.3]
    K[Conversation History] --> J

    J --> L[Generated Answer]
    L --> M[Document and Page References]
    L --> N[(SQLite Conversation History)]

    style A fill:#0891b2,color:#fff
    style E fill:#2563eb,color:#fff
    style F fill:#7c3aed,color:#fff
    style J fill:#ea580c,color:#fff
    style L fill:#059669,color:#fff
    style M fill:#059669,color:#fff
```

---

## 🧠 AI Engineering Pipeline

### 1. PDF Parsing

Uploaded PDF documents are processed using PyMuPDF to extract textual content while preserving page information.

This allows SearchX to identify the source document and page associated with retrieved information.

### 2. Smart Chunking

Large documents are divided into smaller, searchable text segments known as chunks.

The system uses configurable chunking thresholds to prepare text for embedding generation and efficient retrieval.

| Configuration | Value |
|---|---|
| Target maximum chunk length | 1200 characters |
| Minimum paragraph threshold | 100 characters |
| Heading length threshold | 100 characters |

### 3. Embedding Generation

SearchX uses the following embedding model:

**BAAI/bge-small-en-v1.5**

Embeddings convert textual information into numerical vector representations that capture semantic meaning.

This enables the system to retrieve relevant passages even when the user's question contains different wording.

### 4. Vector Database

ChromaDB stores document chunks, embeddings and associated metadata.

The database supports semantic similarity search and metadata-based retrieval.

### 5. Hybrid Search

SearchX combines two retrieval strategies.

| Vector Search | BM25 Search |
|---|---|
| Semantic understanding | Keyword matching |
| Dense embeddings | Sparse retrieval |
| Meaning-based similarity | Term-based relevance |
| Useful for conceptual queries | Useful for exact terms |

```mermaid
flowchart LR
    Q[User Query] --> V[Vector Search]
    Q --> B[BM25 Search]
    V --> R[Rank Fusion]
    B --> R
    R --> F[Combined Candidates]

    style Q fill:#0891b2,color:#fff
    style V fill:#2563eb,color:#fff
    style B fill:#2563eb,color:#fff
    style R fill:#7c3aed,color:#fff
    style F fill:#059669,color:#fff
```

### 6. Reciprocal Rank Fusion

Reciprocal Rank Fusion combines independently ranked retrieval results based on their rank positions.

The formula is:

```math
RRF(d)=\sum_{r\in R}\frac{1}{k+rank_r(d)}
```

RRF avoids directly comparing the different raw scoring scales produced by vector search and BM25.

### 7. Cross-Encoder Reranking

SearchX uses:

**BAAI/bge-reranker-base**

The cross-encoder evaluates each query and candidate passage together to determine their relevance.

The highest-ranked chunks are selected for answer generation.

### 8. Page-Specific Retrieval

When a user asks:

> What is written on page 18?

SearchX detects the page number and retrieves matching chunks through metadata filtering.

This bypasses the conventional semantic reranking pipeline.

### 9. LLM Answer Generation

The retrieved context is passed to Groq.

**Default model: llama-3.3-70b-versatile**

The model receives:

- User question
- Relevant document chunks
- Document metadata
- Structured instructions
- Recent conversation messages

The generated response is accompanied by document and page references.

Context-based prompting helps mitigate hallucinations but does not guarantee that every generated claim is correct.

---

## 📊 Pipeline Configuration

### Retrieval Stage Limits

```text
Hybrid Retrieval Top-K     ██████████   10
Cross-Encoder Rerank Top-K  ██████████   10
Final Context Chunks        █████        5
```

The standard semantic retrieval pipeline selects up to five chunks for LLM generation.

Page-specific retrieval follows a separate route and may return more chunks.

### Adaptive Response Generation

SearchX adjusts the maximum output token budget according to question complexity.

```mermaid
pie showData
    title Configured Output Token Budgets
    "Simple Query" : 500
    "Medium Query" : 800
    "Complex Query" : 1200
```

| Query Complexity | Maximum Output Tokens |
|---|---:|
| Simple factual questions | 500 |
| Explanations and synthesis | 800 |
| Complex comparisons and summaries | 1200 |

*These are configured token limits, not measured performance results or usage percentages.*

---

## 💡 Real-World Applications

| Domain | Application |
|---|---|
| Enterprise | Internal knowledge management |
| Education | Interactive learning from academic PDFs |
| Research | Research paper exploration |
| Audit | Finding relevant evidence in audit reports |
| Finance | Exploring financial documents |
| Legal | Locating clauses and policies for review |
| Human Resources | Employee policy assistance |
| Operations | Searching technical manuals and procedures |

---

## 💬 Example Queries

### Document Understanding

- What is the purpose of this document?
- Explain the key findings.
- Generate an executive summary.
- What are the major recommendations?

### Page-Specific Questions

- Explain page 10.
- What is written on page 18?
- Summarize page 25.

### Comparative Analysis

- Compare the findings and recommendations.
- Explain the differences between the two sections.
- Identify similarities and differences.

### Information Extraction

- List the important requirements.
- Identify the key operational challenges.
- What improvements are suggested?

---

## 📂 Project Structure

```text
SearchX/
│
├── app.py
├── app_streamlit.py
├── config.py
├── database.py
├── requirements.txt
├── .env.example
├── .gitignore
│
├── parser/
│   └── pdf_parser.py
│
├── chunking/
│   └── smart_chunk.py
│
├── embeddings/
│   └── embedding.py
│
├── retrieval/
│   ├── vector_search.py
│   ├── hybrid.py
│   ├── rrf.py
│   └── reranker.py
│
├── vectordb/
│   └── database.py
│
├── llm/
│   └── groq_client.py
│
├── prompts/
│   └── rag_prompt.py
│
├── templates/
├── static/
│
├── verify_phase4.py
├── verify_phase5.py
│
└── README.md
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/upload` | Upload PDF documents |
| POST | `/api/query` | Generate an answer |
| GET | `/api/status` | Retrieve database status |
| GET | `/api/documents` | Retrieve document list |
| DELETE | `/api/documents/<id>` | Delete document |
| GET | `/api/conversations` | Retrieve conversation history |
| POST | `/api/conversations` | Create conversation |
| GET | `/api/settings` | Retrieve settings |
| PUT | `/api/settings` | Update settings |

### Example Query Request

```json
{
  "question": "Summarize page 10.",
  "conversation_history": []
}
```

The API response includes:

- Generated answer
- Document and page references
- Retrieval diagnostics
- Response time

---

## 🚀 Getting Started

### Prerequisites

- Python
- Git
- Groq API Key
- Internet connection for initial model downloads and LLM inference

### Step 1 — Clone Repository

```bash
git clone https://github.com/sapnarathore0810/SearchX.git
cd SearchX
```

### Step 2 — Create Virtual Environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

The dependency file contains platform-specific packages and PyTorch versions. Adjust these to match your operating system and hardware if required.

### Step 4 — Environment Configuration

Obtain an API key from:

https://console.groq.com/keys

Create a `.env` file in the root directory.

```env
GROQ_API_KEY=your_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

Never commit your actual API key to GitHub.

### Step 5 — Run Application

```bash
python app.py
```

Open your browser and navigate to:

```text
http://localhost:5000
```

---

## 📈 Evaluation and Retrieval Diagnostics

SearchX provides runtime information about its retrieval pipeline.

| Evaluation Area | Description |
|---|---|
| Vector Retrieval | Semantic candidate retrieval |
| BM25 Retrieval | Keyword candidate retrieval |
| Rank Fusion | Combined retrieval results |
| Reranking | Relevance-based candidate ordering |
| Context Selection | Final passages passed to LLM |
| Response Latency | End-to-end query execution time |

Future benchmark evaluation can include:

- Precision@K
- Recall@K
- Mean Reciprocal Rank (MRR)
- nDCG
- Answer groundedness
- Citation correctness
- Average response latency

Formal benchmark results are not yet documented.

---

## 🔐 Limitations and Security Considerations

- The current pipeline primarily supports text-based PDFs.
- Scanned PDFs may require OCR.
- Generated responses depend on the quality of retrieved evidence.
- Source references should be reviewed when accuracy is critical.
- Retrieved context is transmitted to the configured Groq API.
- Authentication, access control and production server configuration are required before sensitive or public deployment.
- API keys, uploaded private documents and runtime databases should not be committed to public repositories.

---

## 🔮 Future Roadmap

- [ ] OCR support for scanned documents
- [ ] DOCX, TXT and PPTX support
- [ ] Multilingual document retrieval
- [ ] Advanced retrieval evaluation dashboard
- [ ] Automated citation verification
- [ ] User authentication
- [ ] Role-based access control
- [ ] Docker containerization
- [ ] Production cloud deployment
- [ ] Voice-based document interaction

---

## 🎓 Engineering Concepts Demonstrated

This project demonstrates practical implementation of:

- Retrieval-Augmented Generation (RAG)
- Natural Language Processing (NLP)
- Information Retrieval
- Dense and Sparse Search
- Vector Embeddings
- Vector Databases
- Ranking Algorithms
- Cross-Encoder Models
- Large Language Model Integration
- Prompt Engineering
- REST API Development
- Database Management
- Full-Stack AI Application Development

---

<div align="center">

## 👩‍💻 Developer

### Sapna Rathore

**Artificial Intelligence & Data Science Engineering Student**

AI Engineering | Applied AI | Machine Learning | Full-Stack Development

<br/>

<a href="https://github.com/sapnarathore0810">
<img src="https://img.shields.io/badge/GitHub-Sapna_Rathore-181717?style=for-the-badge&logo=github&logoColor=white"/>
</a>

<a href="https://www.linkedin.com/in/sapna-rathore/">
<img src="https://img.shields.io/badge/LinkedIn-Sapna_Rathore-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white"/>
</a>

<br/><br/>

### ⭐ Support the Project

If you found SearchX interesting, consider giving this repository a star.

**Building intelligent solutions for real-world problems.**

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:071525,50:155E75,100:22D3EE&height=120&section=footer" width="100%"/>

</div>
