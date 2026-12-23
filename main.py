
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from rag import ask_question
from fastapi import File, UploadFile
from ingestion import ingest_pdf
from document_library import get_documents, delete_document
import logging
import requests


app = FastAPI(
    title="AI University Study Assistant",
    description="A RAG-based academic question answering API",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_methods=["GET", "POST" , "DELETE"],
    allow_headers=["Content-Type"]
)

class QuestionRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000
    )

    document_id: str | None = None


class AnswerResponse(BaseModel):
    answer: str
    sources: list[str]


@app.get("/")
def home():
    return {
        "message": "AI University Study Assistant"
    }


@app.get("/health")
def health():
    return {
        "status": "running"
    }


@app.post("/ask", response_model=AnswerResponse)
def ask(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        answer, sources = ask_question(question, document_id=request.document_id)

        return {
            "answer": answer,
            "sources": sources
        }

    except requests.Timeout:
        raise HTTPException(
            status_code=504,
            detail="AI model response timed out"
        )

    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Ollama is unavailable"
        )

@app.post("/upload")
def upload_pdf(file: UploadFile = File(...)):

    filename = (file.filename or "").replace(
        "\\", "/"
    ).split("/")[-1]

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    max_size = 10 * 1024 * 1024

    try:
        file_bytes = file.file.read(max_size + 1)

        if len(file_bytes) > max_size:
            raise HTTPException(
                status_code=413,
                detail="Maximum file size is 10 MB."
            )

        if not file_bytes.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file."
            )

        return ingest_pdf(file_bytes, filename)

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        logging.exception("Document indexing failed")

        raise HTTPException(
            status_code=500,
            detail="Document indexing failed."
        )

    finally:
        file.file.close()

@app.get("/documents")
def list_documents():

    return {
        "documents": get_documents()
    }


@app.delete("/documents/{document_id}")
def remove_document(document_id: str):

    deleted_chunks = delete_document(document_id)

    if deleted_chunks == 0:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "message": "Document deleted successfully",
        "deleted_chunks": deleted_chunks
    }
