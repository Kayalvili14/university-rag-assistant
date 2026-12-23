
from hashlib import sha256
from retriever import collection


def migrate_legacy_documents():
    records = collection.get(include=["metadatas"])

    for record_id, metadata in zip(
        records["ids"], records["metadatas"]
    ):
        if not metadata.get("document_id"):

            source = metadata["source"]

            document_id = "legacy_" + sha256(
                source.encode("utf-8")
            ).hexdigest()

            metadata["document_id"] = document_id

            collection.update(
                ids=[record_id],
                metadatas=[metadata]
            )


def get_documents():

    records = collection.get(include=["metadatas"])

    documents = {}

    for metadata in records["metadatas"]:

        document_id = metadata["document_id"]

        if document_id not in documents:

            documents[document_id] = {
                "document_id": document_id,
                "filename": metadata["source"],
                "chunks": 0
            }

        documents[document_id]["chunks"] += 1

    return sorted(
        documents.values(),
        key=lambda doc: doc["filename"].lower()
    )


def delete_document(document_id):

    records = collection.get(
        where={"document_id": document_id},
        include=["metadatas"]
    )

    if not records["ids"]:
        return 0

    collection.delete(
        where={"document_id": document_id}
    )

    return len(records["ids"])


if __name__ == "__main__":

    migrate_legacy_documents()

    print("Document migration completed.")

    for document in get_documents():
        print(document)
