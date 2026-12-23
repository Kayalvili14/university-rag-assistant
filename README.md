
# University RAG Assistant

A full-stack AI-powered academic study assistant that enables
university students to upload lecture materials and receive
document-grounded answers with page-level source references.

Developed by Kayalvili Balendran, Computer Science Undergraduate,
University of Colombo.

## Features

- Multiple PDF uploads and automatic document indexing
- Overlapping text chunking and semantic embeddings
- Persistent vector storage using ChromaDB
- Retrieval-Augmented Generation using a local Llama model
- Document-specific semantic search
- Knowledge base management with document deletion
- Distance-based retrieval filtering
- Citation validation and insufficient-context handling
- Automated retrieval evaluation
- Backend testing with Pytest
- Continuous integration workflow using GitHub Actions

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, CSS |
| Backend | Python, FastAPI |
| Vector Database | ChromaDB |
| Embedding Model | all-MiniLM-L6-v2 |
| Language Model | Llama 3.2 via Ollama |
| PDF Processing | pypdf |
| Testing | Pytest |
| CI | GitHub Actions |

## System Architecture

```mermaid
flowchart TD
    A[React Frontend] <-->|REST API| B[FastAPI Backend]
    B --> C[Document Ingestion]
    C --> D[PDF Text Extraction]
    D --> E[Text Chunking]
    E --> F[Embedding Model]
    F --> G[(ChromaDB)]
    B --> H[RAG Pipeline]
    H --> I[Semantic Retriever]
    I <--> G
    I --> J[Distance Filtering]
    J --> K[Prompt Construction]
    K --> L[Ollama LLM]
    L --> M[Citation Validation]
    M --> B
```

## Prerequisites

- Python 3.13
- Node.js compatible with the project's Vite version
- npm
- Git
- Ollama

## Installation

Clone the repository and open its root directory.

Create a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Download the language model:

```powershell
ollama pull llama3.2:3b
```

Ensure the Ollama service is running.

Start the backend:

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open a separate terminal for the frontend:

```powershell
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Application:

- Frontend: http://127.0.0.1:5173
- API documentation: http://127.0.0.1:8000/docs

Upload a text-based PDF before asking questions.

The application creates and maintains its own local vector database.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Application health check |
| POST | /upload | Upload and index a PDF |
| GET | /documents | List indexed documents |
| DELETE | /documents/{document_id} | Remove indexed document |
| POST | /ask | Generate a grounded answer |

## Retrieval Evaluation

Initial evaluation was conducted using four answerable
cryptography questions and two unrelated questions.

| Metric | Result |
|---|---|
| Hit Rate@3 | 100% (4/4) |
| MRR@3 | 0.833 |
| Mean retrieval latency | 16.8 ms |
| Unrelated queries filtered | 2/2 at threshold 0.65 |

These results represent a small preliminary retrieval benchmark,
not overall answer accuracy or a large-scale evaluation.

The original university lecture materials are not distributed
with this repository.

## Automated Testing

Install testing dependencies:

```powershell
pip install -r requirements-test.txt
```

Run tests:

```powershell
python -m pytest tests -v
```

Initial local test results:

- 19 tests passed
- 0 failed
- Execution time: 0.49 seconds

The suite includes tests for text chunking, RAG logic,
PDF validation and REST API behaviour.

External AI services are mocked during isolated backend tests.

## Project Structure

```text
university-rag-assistant/
├── .github/workflows/
├── frontend/
├── evaluation/
├── tests/
├── chunking.py
├── ingestion.py
├── retriever.py
├── llm.py
├── rag.py
├── document_library.py
├── main.py
├── evaluate.py
├── requirements.txt
├── requirements-test.txt
└── README.md
```

## Limitations

- Designed for local, single-user operation.
- Scanned PDFs require additional OCR support.
- Retrieval thresholds require further calibration.
- Citation validation does not guarantee factual accuracy.
- The initial benchmark is limited in size.
- Authentication and multi-user isolation are not implemented.

## Future Improvements

- Hybrid retrieval and reranking
- Conversational memory
- OCR support
- Larger evaluation datasets
- User authentication
- Docker deployment
- Frontend and end-to-end automated testing

## Author

Kayalvili Balendran

Computer Science Undergraduate | University of Colombo

GitHub: https://github.com/Kayalvili14
