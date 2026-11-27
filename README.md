# HR Copilot AI

**A locally hosted, retrieval-augmented AI assistant for employee HR policy questions.**

HR Copilot AI is an end-to-end portfolio project that demonstrates how a large language model (LLM) can answer natural-language questions using a company knowledge base. It uses fictional HR policies for Horizon Technologies and combines semantic search, a local LLM, a REST API, a conversational interface, persistent user feedback, and response-time monitoring.

**Version:** 0.1.0 | **Status:** Functional proof of concept | **Deployment:** Local

## Features

- Natural-language questions about paid time off, employee benefits, tuition reimbursement, and parental leave.
- Retrieval-Augmented Generation (RAG) using paragraph-level document chunks, embeddings, and vector similarity search.
- Local AI generation with Llama 3.2 (3B) through Ollama.
- Streamlit chat interface with session-based conversation history and a clear conversation button.
- Source filenames included in generated answers when the model follows citation instructions.
- FastAPI health endpoint and frontend error handling for backend outages, timeouts, and unexpected responses.
- Thumbs-up/down feedback stored in SQLite using unique response identifiers.
- Feedback analytics and end-to-end API response-time monitoring with persistent SQLite storage.

## System architecture

```mermaid
flowchart TD
    D[HR policy text files] --> K[Document loading and chunking]
    K --> E[Ollama: Nomic Embed Text]
    E --> V[(ChromaDB vector store)]
    U[Employee question] --> S[Streamlit frontend]
    S -->|POST /ask| A[FastAPI backend]
    A --> Q[Query embedding via Ollama]
    Q --> V
    V -->|Top 3 policy chunks and metadata| A
    A -->|Question and retrieved context| L[Ollama: Llama 3.2 3B]
    L -->|Generated answer| A
    A -->|JSON response| S
    S --> F[(SQLite: feedback.db)]
    S --> P[(SQLite: performance.db)]
    S -->|GET /health| A
    F --> M[Feedback and performance analytics]
    P --> M
    M --> S
```

The ingestion pipeline converts policy paragraphs into 768-dimensional embeddings and stores them with source metadata in ChromaDB. At query time, the system embeds the question, retrieves the three nearest chunks, and adds them to the prompt for the local LLM. The frontend displays the generated answer and logs successful API response times; feedback and timing records use response UUIDs.

## Technology stack

| Layer | Technology |
| --- | --- |
| Programming language | Python 3.11 |
| Frontend | Streamlit |
| Backend | FastAPI, Uvicorn, Pydantic |
| Local model runtime | Ollama |
| Generation model | Llama 3.2 (3B), `llama3.2:3b` |
| Embedding model | `nomic-embed-text` |
| Vector database | ChromaDB |
| Analytics storage | SQLite |
| HTTP client | Requests |
| Development environment | VS Code, Windows PowerShell |

## Project structure

```text
hr-copilot-ai/
├── documents/
│   ├── benefits_policy.txt
│   └── pto_policy.txt
├── app.py                 # Streamlit frontend and analytics
├── main.py                # FastAPI endpoints and response generation
├── knowledge.py           # Document loading, chunking and embeddings
├── vector_store.py        # ChromaDB indexing and retrieval
├── feedback_store.py      # Persistent ratings and feedback statistics
├── performance_store.py   # Persistent response-time statistics
├── requirements.txt       # Python dependencies
├── .gitignore
└── README.md
```

The local virtual environment, ChromaDB index, and SQLite database files are excluded from version control. They are generated locally during setup and use.

## Installation and setup

These instructions target Windows PowerShell and Python 3.11. Install Python and [Ollama](https://ollama.com/) before starting. Download or clone this repository and open a terminal in its root folder.

### 1. Create a virtual environment and install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Use the virtual environment's Python executable for the remaining commands to avoid installing packages into the wrong environment. The requirements file is a snapshot of the development environment; a clean installation on other platforms has not yet been validated.

### 2. Download the local models

Start Ollama and run:

```powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
ollama list
```

Ollama must be running at `http://localhost:11434`.

### 3. Build the knowledge index

```powershell
.\.venv\Scripts\python.exe -c "from vector_store import index_documents; print(index_documents())"
```

The original two fictional policy documents produced 10 indexed chunks during development. This command creates the local `chroma_db` directory when needed. The current indexer is intended for the small demo corpus; document deletion and full reindexing are not yet handled automatically.

### 4. Start the API (Terminal 1)

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

- API documentation: `http://127.0.0.1:8000/docs`
- Health endpoint: `http://127.0.0.1:8000/health`

### 5. Start the frontend (Terminal 2)

Open a separate terminal in the project folder and run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Open `http://localhost:8501` in your browser. Keep Ollama and both application terminals running. The feedback and performance databases are initialized by the application when needed.

## API reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Application information |
| GET | `/health` | Basic backend health check |
| POST | `/ask` | Retrieve policies and generate an answer |

Example request body for `POST /ask`:

```json
{
  "question": "How many PTO days do I receive annually?"
}
```

Illustrative response (wording may vary):

```json
{
  "question": "How many PTO days do I receive annually?",
  "answer": "Full-time employees receive 20 days of paid time off annually. Source: pto_policy.txt"
}
```

## Demonstration questions

| Question | Expected policy information |
| --- | --- |
| How many PTO days do I receive annually? | 20 days for full-time employees |
| Can I carry over unused PTO? | Up to 40 hours into the following calendar year |
| Will the company help pay for my college degree? | Up to $5,250 annually for approved programs |
| How much paid parental leave is available? | 12 weeks for eligible employees |
| When am I eligible for health insurance? | Full-time employees are eligible after 30 days |
| Does the company provide an annual bonus? | No information available in the supplied policies |

## Testing and validation

Development included incremental manual tests of API integration, document retrieval, answer generation, session history, database persistence, feedback calculations, and service failure recovery.

| Test | Observed result |
| --- | --- |
| Document ingestion | 2 files, 10 chunks |
| Embedding generation | 768 dimensions |
| Semantic search | Relevant PTO text retrieved for a paraphrased vacation question |
| Single-question generation | PTO, tuition and parental leave answers matched the sample policy amounts in the tested cases |
| Source citation | Correct filenames in several tests; not consistently reliable |
| Out-of-scope question | Correct abstention on some questions; fabricated filename in another test |
| Multi-question retrieval | Mixed results; relevant policy details were missed in some requests |
| Chat history and clear conversation | Worked within the current browser session |
| Backend outage | Offline status and friendly error displayed without a frontend traceback |
| Manual backend recovery | Normal question answering resumed after restarting FastAPI |
| Feedback storage | A chatbot-generated rating was verified in SQLite |
| Feedback analytics | 3 controlled test ratings: 2 positive, 1 negative; 66.7% positive |
| Response-time monitoring | Individual latency and aggregate statistics displayed |

The feedback ratings were deliberately selected for functional testing, not collected from real employees. They do not establish user satisfaction or model accuracy. Automated evaluation, security testing, and production qualification have not been completed.

## Initial performance observations

Development hardware: NVIDIA GeForce RTX 2050 (4 GB dedicated VRAM), 64 GB system RAM, Windows. GPU utilization during these specific tests was not measured.

| Metric | Observed value |
| --- | ---: |
| Successful requests recorded | 4 |
| Average API response time | 7.59 s |
| Fastest response | 4.94 s |
| Slowest response | 14.94 s |

Three visible responses from the same test session:

| Question topic | Response time |
| --- | ---: |
| Annual PTO | 5.17 s |
| Tuition reimbursement | 5.31 s |
| Parental leave | 4.94 s |

Latency is measured from the frontend API request through response receipt and parsing, including embedding, retrieval, and model generation. These are preliminary observations from a small local test, not a controlled benchmark or an inference-only measurement. Failed API calls are excluded from these metrics.

## Known limitations and future work

- **Hallucinations and citations:** The model can fabricate filenames or omit citations. Source validation and grounded structured output are future improvements.
- **Retrieval:** Fixed top-three retrieval can miss information in multi-question requests. Query decomposition, reranking, and retrieval tuning are potential enhancements.
- **Conversation context:** Chat history is displayed in the frontend, but previous messages are not sent to the model for contextual follow-up questions.
- **Document support:** Ingestion currently supports plain text files. PDF and Word support is not implemented.
- **Observability:** The health endpoint checks backend availability, not the complete dependency chain. Latency metrics cover successful API requests only.
- **Security and deployment:** Authentication, authorization, prompt-injection defenses, and production-grade privacy and security controls have not been implemented or validated. Use the demo locally with fictional data only.
- **Evaluation:** A larger labeled evaluation dataset, automated regression tests, and systematic performance benchmarks are future work.

## Learning outcomes

This project demonstrates practical experience in AI solution engineering: local LLM integration, RAG architecture, semantic search, REST API development, full-stack Python development, persistent data storage, AI observability, and incremental verification and troubleshooting.

## Data and disclaimer

Horizon Technologies is a fictional organization. All included HR policies are demonstration data and are not official company policies. This project is an independent learning and portfolio project, not an employer-sponsored application or a production HR system. No proprietary employer data or real employee records are intended for use in this demo.
