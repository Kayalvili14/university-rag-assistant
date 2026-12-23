
from retriever import retrieve, collection

document_id = input("Enter document ID: ").strip()

records = collection.get(
    where={"document_id": document_id},
    include=["documents", "metadatas"]
)

print("\n--- DOCUMENT INFORMATION ---")

print("Total chunks:", len(records["ids"]))

filenames = {
    metadata["source"]
    for metadata in records["metadatas"]
}

print("Filenames:", filenames)

print("\n--- EXPECTED SOURCE CONTENT ---")

for text, metadata in zip(
    records["documents"],
    records["metadatas"]
):

    if metadata["page"] in [2, 7]:

        print("\nPage:", metadata["page"])
        print(text)

print("\n--- SEARCH RESULTS ---")

results = retrieve(
    "What is encryption?",
    top_k=5,
    document_id=document_id
)

for text, metadata, distance in zip(
    results["documents"][0],
    results["metadatas"][0],
    results["distances"][0]
):

    print("\nSource:", metadata["source"])
    print("Page:", metadata["page"])
    print("Distance:", distance)
    print("Text:", text)
    print("-" * 50)
