
import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent

# Load chunks from Lesson 4
with open(BASE_DIR / "data" / "chunks.json",
          "r", encoding="utf-8") as file:
    chunks = json.load(file)

if not chunks:
    raise ValueError("No document chunks found.")

# Load embedding model
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Connect to persistent vector database
client = chromadb.PersistentClient(
    path=str(BASE_DIR / "chroma_db")
)

# Create or access a collection
collection = client.get_or_create_collection(
    name="lecture_chunks",
    embedding_function=None,
    configuration={
        "hnsw": {"space": "cosine"}
    }
)

# Prepare the data
documents = [chunk["text"] for chunk in chunks]

ids = [
    f'{chunk["source"]}_{chunk["id"]}'
    for chunk in chunks
]

metadata = [
    {
        "source": chunk["source"],
        "page": chunk["page"]
    }
    for chunk in chunks
]

# Generate embeddings
embeddings = model.encode(documents).tolist()

# Store everything in ChromaDB
collection.upsert(
    ids=ids,
    documents=documents,
    embeddings=embeddings,
    metadatas=metadata
)

print("Documents indexed successfully!")
print("Total stored chunks:", collection.count())
