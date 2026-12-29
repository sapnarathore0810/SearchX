<div align="center">
<img src="https://capsule-render.vercel.app/api?type=waving&amp;color=0:071525,50:155E75,100:22D3EE&amp;height=230&amp;section=header&amp;text=SearchX&amp;fontSize=76&amp;fontColor=FFFFFF&amp;fontAlignY=38&amp;desc=Enterprise%20AI%20Document%20Assistant&amp;descSize=19&amp;descAlignY=61&amp;animation=fadeIn" alt="SearchX — Enterprise AI Document Assistant" width="100%"/>
<a href="https://github.com/sapnarathore0810/SearchX">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&amp;weight=500&amp;size=19&amp;duration=3000&amp;pause=1000&amp;color=22B8CF&amp;center=true&amp;vCenter=true&amp;width=720&amp;lines=Transform+PDFs+into+searchable+knowledge;Hybrid+Retrieval+%7C+BM25+%2B+Vector+Search;Rank+Fusion+%7C+Cross-Encoder+Reranking;Ask+questions.+Find+evidence.+Get+answers." alt="SearchX animated feature highlights"/>
</a>
Turn complex PDF documents into accessible, conversational knowledge.
A full-stack Retrieval-Augmented Generation (RAG) application combining semantic search, keyword retrieval, ranking algorithms and LLM-based answer generation with document and page references.
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-17212B?style=for-the-badge&logo=flask&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-FF6B6B?style=for-the-badge)
![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge)
![RAG](https://img.shields.io/badge/AI-RAG%20Pipeline-0891B2?style=for-the-badge)
![Stars](https://img.shields.io/github/stars/sapnarathore0810/SearchX?style=flat-square&color=22D3EE)
![Forks](https://img.shields.io/github/forks/sapnarathore0810/SearchX?style=flat-square&color=22D3EE)
![Last commit](https://img.shields.io/github/last-commit/sapnarathore0810/SearchX?style=flat-square&color=22D3EE)
![Issues](https://img.shields.io/github/issues/sapnarathore0810/SearchX?style=flat-square&color=22D3EE)
Overview · Features · Architecture · AI Pipeline · Setup · API · Evaluation
</div>
---
Overview
The problem
Organizations, researchers and students often need to extract precise information from lengthy reports, policies, manuals and academic PDFs. Searching for exact keywords can miss relevant passages that use different wording, while a standalone LLM may answer without access to the source material.
The solution
SearchX provides a conversational interface over an uploaded PDF collection. Its retrieval pipeline combines keyword matching with semantic similarity, merges the results, reranks candidate passages and passes selected evidence to an LLM. Users can inspect the document names and page numbers associated with the retrieved context.
Traditional PDF search	SearchX
Exact keyword matching	Keyword and meaning-based retrieval
Manual reading of matching pages	AI-generated synthesis of selected evidence
Repeated search for each question	Conversational interface with stored chats
Page navigation by hand	Dedicated page-number query route
User assembles the answer	Generated answer accompanied by source references
Features
<table>
<tr>
<td width="50%" valign="top">
📄 Document intelligence
Upload multiple PDF files in one request.
Parse text and create page-aware chunks.
Store embeddings and document metadata.
Detect duplicate content using SHA-256.
Replace same-name uploads and manage documents.
</td>
<td width="50%" valign="top">
🔎 Advanced retrieval
Dense vector search using BGE embeddings.
Sparse lexical search using BM25.
Reciprocal Rank Fusion (RRF).
BGE cross-encoder reranking.
Direct metadata filtering for page queries.
</td>
</tr>
<tr>
<td valign="top">
🧠 Grounded AI answers
Groq-hosted Llama 3.3 70B by default.
Context-focused prompts and source metadata.
Factual questions, summaries and comparisons.
Configurable LLM model.
Adaptive output token budgets.
</td>
<td valign="top">
💬 Product experience
Flask landing page, workspace and settings.
Persistent conversations in SQLite.
Chat title editing and deletion.
Text and Markdown conversation exports.
Retrieval-stage counts and query latency.
</td>
</tr>
</table>
System Architecture
Document ingestion
```mermaid
flowchart LR
    A["PDF uploads"] --> B["Flask upload API"]
    B --> C["File validation and SHA-256"]
    C --> D["PDF parsing"]
    D --> E["Page-aware chunking"]
    E --> F["BGE embeddings"]
    F --> G[("ChromaDB")]
    E --> H[("SQLite metadata")]
    B --> I[("Local PDF storage")]
    classDef input fill:#164e63,stroke:#22d3ee,color:#ffffff
    classDef process fill:#1e3a5f,stroke:#60a5fa,color:#ffffff
    classDef store fill:#134e4a,stroke:#2dd4bf,color:#ffffff
    class A,B input
    class C,D,E,F process
    class G,H,I store
```
Question answering
```mermaid
flowchart TD
    U["User question"] --> Q{"Page-specific query?"}
    Q -->|Yes| P["Filter by page and uploaded documents"]
    Q -->|No| V["Dense vector retrieval"]
    Q -->|No| M["BM25 keyword retrieval"]
    V --> R["Reciprocal Rank Fusion"]
    M --> R
    R --> X["Cross-encoder reranking"]
    X --> T["Select up to 5 chunks"]
    P --> C["Build grounded context"]
    T --> C
    H["Recent chat messages"] --> L["Groq LLM"]
    C --> L
    L --> A["Answer and document/page references"]
    A --> S[("SQLite conversation history")]
    A --> UI["Web interface and retrieval details"]
    classDef input fill:#164e63,stroke:#22d3ee,color:#ffffff
    classDef process fill:#1e3a5f,stroke:#60a5fa,color:#ffffff
    classDef output fill:#134e4a,stroke:#2dd4bf,color:#ffffff
    class U,Q input
    class P,V,M,R,X,T,C,H,L process
    class A,S,UI output
```
AI Engineering Pipeline
<details open>
<summary><b>01 · PDF parsing and smart chunking</b></summary>
PDF content is extracted with page context, then divided into smaller, searchable passages. The configuration specifies a target maximum chunk length of 1,200 characters, a minimum paragraph threshold of 100 characters, and a heading-length threshold of 100 characters. Page and document metadata are preserved for retrieval and source references.
</details>
<details open>
<summary><b>02 · Dense embeddings and ChromaDB</b></summary>
The BAAI/bge-small-en-v1.5 model converts text into dense vectors. ChromaDB stores searchable chunks and associated metadata, allowing a natural-language query to retrieve passages based on their semantic similarity.
</details>
<details open>
<summary><b>03 · Hybrid retrieval — dense + sparse search</b></summary>
Vector search captures meaning and related concepts; BM25 captures exact terms, names and identifiers. Combining both helps address different classes of questions. SearchX requests a top-k of 10 from its hybrid search stage.
Retrieval method	Strength	Example query
Dense vector search	Semantic similarity	"How can operational efficiency be improved?"
BM25	Specific terms and identifiers	"What does Policy 4.2 require?"
Metadata filtering	Known page location	"Summarize page 10."
</details>
<details open>
<summary><b>04 · Reciprocal Rank Fusion (RRF)</b></summary>
RRF combines ranked results from the vector and BM25 retrieval branches using their rank positions rather than assuming that their raw scores are comparable.
```math
\operatorname{RRF}(d)=\sum_{r\in R}\frac{1}{k+\operatorname{rank}_r(d)}
```
Here, R represents the input ranked lists, d is a candidate passage, and k is a smoothing constant.
</details>
<details open>
<summary><b>05 · Cross-encoder reranking</b></summary>
The BAAI/bge-reranker-base model assesses each candidate together with the user's question to produce a finer-grained relevance ordering. The application requests up to ten reranked chunks and selects the first five for the standard semantic query route.
</details>
<details open>
<summary><b>06 · Context-grounded generation</b></summary>
Retrieved passages are formatted with document and page information, combined with a structured prompt and up to five recent conversation messages, and submitted to Groq. The default model is `llama-3.3-70b-versatile`. The prompt instructs the LLM to answer from retrieved context, acknowledge missing evidence and avoid fabricated information.
The returned source list deduplicates retrieved passages by document and page. These references support review, but are not a claim-by-claim verification of the generated answer.
</details>
Pipeline configuration at a glance
The charts below show configured limits, not measured accuracy or benchmark results.
Semantic retrieval configuration	Limit
Hybrid retrieval top-k	`██████████` 10
Cross-encoder rerank top-k	`██████████` 10
Passages sent to LLM	`█████░░░░░` 5

Query complexity	Maximum output tokens
Simple — factual question	`█████░░░░░░░` 500
Medium — explanation or synthesis	`████████░░░░` 800
Complex — comparison or executive summary	`████████████` 1,200
The page-specific route bypasses normal reranking and sends the available chunks for the requested page; it is not restricted to five chunks.
Technology Stack
<div align="center">
<img src="https://skillicons.dev/icons?i=python,flask,sqlite,html,css,js,git,github&amp;theme=dark" alt="Python, Flask, SQLite, HTML, CSS, JavaScript, Git and GitHub technology icons"/>
</div>
Layer	Technologies	Responsibility
Frontend	HTML, CSS, JavaScript, Jinja	Flask web interface
Backend	Python, Flask	API routes, orchestration and file management
PDF processing	PyMuPDF	PDF text and page extraction
Embeddings	Sentence Transformers, BAAI/bge-small-en-v1.5	Semantic vector representations
Vector storage	ChromaDB	Persistent chunk and vector storage
Keyword retrieval	rank-bm25	Lexical matching
Rank fusion	RRF	Combine independently ranked candidates
Reranking	BAAI/bge-reranker-base	Query-passage relevance scoring
Generation	Groq SDK, Llama 3.3 70B	Context-grounded answer generation
Relational storage	SQLite	Documents, settings, messages and conversations
Example Workflow
Start SearchX and open the web interface.
Upload a text-based PDF, such as a research paper or company report.
Wait while the application parses, chunks and indexes the document.
Ask a natural-language or page-specific question.
Review the generated answer, retrieved document/page sources and retrieval details.
Continue the conversation or export it in TXT or Markdown format.
Example question	Expected task
"What is the main objective of this document?"	Extract key facts
"Explain the recommendations in simple language."	Synthesize relevant passages
"What is written on page 18?"	Page-specific metadata retrieval
"Compare the findings and recommendations."	Combine relevant evidence
"Prepare an executive summary."	Summarize retrieved context
"Is a refund policy mentioned?"	Search for supporting evidence or identify missing information
Project Structure
```text
SearchX/
├── app.py                     # Main Flask application and APIs
├── app_streamlit.py           # Additional Streamlit entry point
├── config.py                  # Storage paths and chunk thresholds
├── database.py                # SQLite persistence
├── chunking/
│   └── smart_chunk.py         # Page-aware chunk creation
├── parser/
│   └── pdf_parser.py          # PDF parsing
├── embeddings/
│   └── embedding.py           # Embedding generation
├── vectordb/
│   └── database.py            # ChromaDB storage and metadata retrieval
├── retrieval/
│   ├── vector_search.py       # Dense retrieval
│   ├── hybrid.py              # Hybrid search
│   ├── rrf.py                 # Reciprocal Rank Fusion
│   └── reranker.py            # Cross-encoder reranking
├── llm/
│   └── groq_client.py         # LLM integration
├── prompts/
│   └── rag_prompt.py          # Grounded RAG prompt template
├── static/                    # Frontend assets
├── templates/                 # Landing, app and settings pages
├── verify_phase4.py           # Verification script
├── verify_phase5.py           # Verification script
├── requirements.txt           # Python dependency list
├── .env.example               # API key configuration example
└── README.md
```
The application creates `data/uploaded_pdfs/` and `data/chroma_db/` locally for runtime storage. SQLite uses `searchx.db`.
Getting Started
Prerequisites
Python and pip in a virtual environment.
A Groq API key from Groq Console.
Network connectivity for the initial model downloads and Groq API calls.
Sufficient disk space and memory for the embedding and reranking models.
1. Clone the repository
```bash
git clone https://github.com/sapnarathore0810/SearchX.git
cd SearchX
```
2. Create a virtual environment
Windows (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```
3. Install dependencies
```bash
python -m pip install -r requirements.txt
```
> The current requirements file contains Windows-specific packages and CUDA-specific PyTorch pins. If installation fails on your platform, use compatible PyTorch builds and platform-appropriate dependencies. A cross-platform clean-install test is not documented yet.
4. Configure environment variables
Copy `.env.example` to a new `.env` file, then set:
```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```
`GROQ_MODEL` is optional; the application uses the listed model by default. If the provider changes its available models, update this setting to an available compatible model. Never commit a real API key.
5. Run SearchX
```bash
python app.py
```
Open http://localhost:5000 in your browser. The main workspace is available at http://localhost:5000/app.
API Reference
The following are selected routes implemented in the Flask backend.
Method	Endpoint	Purpose
POST	`/api/upload`	Upload PDFs using multipart field `files`
POST	`/api/query`	Retrieve context and generate an answer
GET	`/api/status`	Retrieve stored chunk count
GET	`/api/documents`	List uploaded documents
DELETE	`/api/documents/<doc_id>`	Delete document and associated embeddings
PUT	`/api/documents/<doc_id>/rename`	Rename a document
GET / POST	`/api/conversations`	List or create conversations
GET / DELETE	`/api/conversations/<conversation_id>`	Retrieve or delete a conversation
PUT	`/api/conversations/<conversation_id>/title`	Update chat title
GET	`/api/conversations/<conversation_id>/export/<format>`	Export TXT or Markdown
GET / PUT	`/api/settings`	Read or update settings
<details>
<summary><b>Example query request</b></summary>
```json
{
  "question": "Summarize page 10.",
  "conversation_history": []
}
```
Send a POST request with this JSON body to `/api/query` after uploading a document. A successful response contains `answer`, `sources`, and `retrieval_details`. The semantic path reports vector, BM25, fused and reranked candidate counts, selected chunks, and elapsed query time.
</details>
Evaluation
SearchX exposes runtime retrieval diagnostics and includes `verify_phase4.py` and `verify_phase5.py` for pipeline verification. A formal benchmark comparing the retrieval methods is a valuable next step.
Metric	What it would measure
Recall@k	Fraction of relevant passages recovered in the top k
MRR	Rank position of the first relevant passage
nDCG@k	Quality of the relevance ordering
Citation correctness	Whether cited pages support generated claims
Answer groundedness	Whether claims follow from retrieved evidence
End-to-end latency	Time from question submission to response
No measured accuracy, latency average or benchmark scores are claimed here. The limits in the pipeline diagrams are taken from the application configuration and query logic.
Real-World Applications
Use case	How SearchX can help
Enterprise knowledge	Search internal manuals and policies
Audit and compliance	Locate requirements and supporting pages
Research	Explore academic papers and technical reports
Education	Ask questions about notes and reference PDFs
Operations	Find relevant procedures within long documents
Limitations & Production Considerations
Retrieval quality depends on document parsing, chunking and the relevance of selected context. Full-document summaries may miss material outside the selected chunks.
The current pipeline focuses on text-based PDFs. Scanned PDFs may require OCR.
Prompt constraints and source metadata help reduce unsupported generation, but cannot guarantee factual accuracy.
Retrieved context and recent chat messages are sent to the configured Groq API. Use non-sensitive test documents unless your organization's data-handling policy permits this.
Flask's current entry point uses debug mode and exposes document management routes. Add authentication, authorization, upload hardening, secure transport and production server configuration before public or sensitive deployment.
Keep local data, uploaded PDFs, database files and secrets out of public version control; review any already-tracked runtime database before sharing the repository.
Roadmap
[ ] OCR support for scanned PDFs
[ ] DOCX, PPTX and TXT ingestion
[ ] Retrieval benchmark and ablation study
[ ] Citation-level evidence verification
[ ] User authentication and document-level access controls
[ ] Containerized, production-ready deployment
[ ] Broader multilingual support
---
<div align="center">
Meet the Developer
Sapna Rathore  
Artificial Intelligence & Data Science Engineering Student
AI Engineering · RAG Systems · Information Retrieval · Full-Stack Development
<a href="https://github.com/sapnarathore0810"><img alt="GitHub profile" src="https://img.shields.io/badge/GitHub-sapnarathore0810-181717?style=for-the-badge&amp;logo=github"/></a>
<a href="https://www.linkedin.com/in/sapna-rathore/"><img alt="LinkedIn profile" src="https://img.shields.io/badge/LinkedIn-Sapna%20Rathore-0A66C2?style=for-the-badge&amp;logo=linkedin&amp;logoColor=white"/></a>
If SearchX interests you, consider starring the repository.
<img src="https://capsule-render.vercel.app/api?type=waving&amp;color=0:071525,50:155E75,100:22D3EE&amp;height=100&amp;section=footer" alt="" width="100%"/>
</div>
