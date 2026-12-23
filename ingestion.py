
from io import BytesIO
from hashlib import sha256
from functools import lru_cache

from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from chunking import split_text
from retriever import collection


@lru_cache(maxsize=1)
def get_embedding_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )


def ingest_pdf(file_bytes, filename):

    # Generate a unique identifier for this document
    document_id = sha256(file_bytes).hexdigest()

    # Read the uploaded PDF
    try:
        reader = PdfReader(BytesIO(file_bytes))

        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported.")

        if len(reader.pages) > 200:
            raise ValueError("PDF exceeds the 200-page limit.")

        documents = []
        metadatas = []
        ids = []

        for page_number, page in enumerate(
            reader.pages, start=1
        ):
            text = page.extract_text() or ""

            if not text.strip():
                continue

            chunks = split_text(text, 100, 20)

            for index, chunk in enumerate(chunks):

                if not chunk.strip():
                    continue

                documents.append(chunk)

                metadatas.append({
                    "source": filename,
                    "page": page_number,
                    "document_id": document_id
                })

                ids.append(
                    f"{document_id}_{page_number}_{index}"
                )

    except ValueError:
        raise

    except Exception as error:
        raise ValueError("Unable to read the PDF.") from error

    if not documents:
        raise ValueError(
            "No readable text found in the PDF."
        )

    if len(documents) > 2000:
        raise ValueError("PDF contains too many text chunks.")

    # Generate embeddings and store in batches
    model = get_embedding_model()

    for start in range(0, len(documents), 100):

        end = start + 100

        embeddings = model.encode(
            documents[start:end]
        ).tolist()

        collection.upsert(
            documents=documents[start:end],
            embeddings=embeddings,
            metadatas=metadatas[start:end],
            ids=ids[start:end]
        )

    return {
        "filename": filename,
        "pages": len(reader.pages),
        "chunks": len(documents),
        "document_id": document_id,
        "message": "Document indexed successfully"
    }
