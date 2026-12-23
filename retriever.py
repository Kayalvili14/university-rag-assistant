
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent

# Load embedding model
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Connect to existing vector database
client = chromadb.PersistentClient(
    path=str(BASE_DIR / "chroma_db")
)

# Access existing collection
collection = client.get_or_create_collection(
    name="lecture_chunks",
    embedding_function=None,
    configuration={
        "hnsw": {
            "space": "cosine"
        }
    }
)


def retrieve(query, top_k=3, document_id=None):

    where = None

    if document_id:

        where = {"document_id": document_id}

        available = len(
            collection.get(
                where=where,
                include=[]
            )["ids"]
        )

    else:
        available = collection.count()

    if available == 0:
        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]],
            "ids": [[]]
        }

    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, available),
        where=where
    )

    return results
