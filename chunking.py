
def split_text(text, chunk_size=100, overlap=20):

    if not 0 <= overlap < chunk_size:
        raise ValueError(
            "Overlap must be smaller than chunk size."
        )

    words = text.split()
    chunks = []
    step = chunk_size - overlap

    for start in range(0, len(words), step):

        end = start + chunk_size

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        if end >= len(words):
            break

    return chunks


if __name__ == "__main__":

    sample_text = (
        "RAG retrieves relevant information before "
        "generating an answer using a language model."
    )

    chunks = split_text(
        sample_text,
        chunk_size=5,
        overlap=2
    )

    for index, chunk in enumerate(chunks, start=1):
        print(f"Chunk {index}: {chunk}")
