
def sample_retrieval(distance=0.3):

    return {
        "documents": [[
            "Encryption converts plaintext into ciphertext."
        ]],
        "metadatas": [[
            {
                "source": "lecture.pdf",
                "page": 7
            }
        ]],
        "distances": [[distance]]
    }


def test_valid_answer(rag_module):

    rag_module.retrieve.return_value = sample_retrieval()

    rag_module.generate_answer.return_value = (
        "Encryption converts plaintext into ciphertext. [S1]"
    )

    answer, sources = rag_module.ask_question(
        "What is encryption?"
    )

    assert "[S1]" in answer
    assert sources == ["[S1] lecture.pdf, page 7"]


def test_no_documents(rag_module):

    rag_module.retrieve.return_value = {
        "documents": [[]],
        "metadatas": [[]],
        "distances": [[]]
    }

    answer, sources = rag_module.ask_question(
        "What is encryption?"
    )

    assert answer == rag_module.NO_ANSWER
    assert sources == []

    rag_module.generate_answer.assert_not_called()


def test_distance_filtering(rag_module):

    rag_module.retrieve.return_value = sample_retrieval(
        distance=0.95
    )

    answer, sources = rag_module.ask_question(
        "How to bake a cake?"
    )

    assert answer == rag_module.NO_ANSWER

    rag_module.generate_answer.assert_not_called()


def test_invalid_citation(rag_module):

    rag_module.retrieve.return_value = sample_retrieval()

    rag_module.generate_answer.return_value = (
        "Encryption protects information. [S99]"
    )

    answer, sources = rag_module.ask_question(
        "What is encryption?"
    )

    assert answer == rag_module.NO_ANSWER


def test_insufficient_context(rag_module):

    rag_module.retrieve.return_value = sample_retrieval()

    rag_module.generate_answer.return_value = (
        "INSUFFICIENT_CONTEXT"
    )

    answer, sources = rag_module.ask_question(
        "Explain quantum computing."
    )

    assert answer == rag_module.NO_ANSWER
