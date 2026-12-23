
import pytest
import requests

from unittest.mock import Mock
from fastapi.testclient import TestClient


@pytest.fixture
def api(load_module, stub_module):

    stub_module(
        "rag",
        ask_question=Mock(
            return_value=(
                "Encryption converts plaintext.",
                ["[S1] lecture.pdf, page 7"]
            )
        )
    )

    stub_module(
        "ingestion",
        ingest_pdf=Mock()
    )

    stub_module(
        "document_library",
        get_documents=Mock(return_value=[]),
        delete_document=Mock(return_value=0)
    )

    module = load_module("main")

    with TestClient(module.app) as client:
        yield client, module


def test_health_endpoint(api):

    client, module = api

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_ask_endpoint(api):

    client, module = api

    response = client.post(
        "/ask",
        json={
            "question": "What is encryption?",
            "document_id": "test-document"
        }
    )

    assert response.status_code == 200
    assert "answer" in response.json()
    assert "sources" in response.json()

    module.ask_question.assert_called_once_with(
        "What is encryption?",
        document_id="test-document"
    )


def test_empty_question(api):

    client, module = api

    response = client.post(
        "/ask",
        json={"question": ""}
    )

    assert response.status_code == 422


def test_whitespace_question(api):

    client, module = api

    response = client.post(
        "/ask",
        json={"question": "   "}
    )

    assert response.status_code == 400


def test_invalid_file_upload(api):

    client, module = api

    response = client.post(
        "/upload",
        files={
            "file": (
                "test.txt",
                b"Invalid file",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400

    module.ingest_pdf.assert_not_called()


def test_list_documents(api):

    client, module = api

    response = client.get("/documents")

    assert response.status_code == 200
    assert response.json() == {"documents": []}


def test_delete_missing_document(api):

    client, module = api

    response = client.delete(
        "/documents/unknown-document"
    )

    assert response.status_code == 404


def test_model_timeout(api):

    client, module = api

    module.ask_question.side_effect = requests.Timeout()

    response = client.post(
        "/ask",
        json={"question": "What is encryption?"}
    )

    assert response.status_code == 504
