
import pytest

from io import BytesIO
from unittest.mock import Mock
from pypdf import PdfWriter


@pytest.fixture
def ingestion_module(load_module, stub_module):

    stub_module(
        "sentence_transformers",
        SentenceTransformer=Mock()
    )

    stub_module(
        "retriever",
        collection=Mock()
    )

    return load_module("ingestion")


def test_invalid_pdf(ingestion_module):

    with pytest.raises(ValueError):

        ingestion_module.ingest_pdf(
            b"Invalid PDF data",
            "invalid.pdf"
        )


def test_empty_pdf(ingestion_module):

    writer = PdfWriter()

    writer.add_blank_page(
        width=200,
        height=200
    )

    buffer = BytesIO()

    writer.write(buffer)

    with pytest.raises(
        ValueError,
        match="No readable text"
    ):
        ingestion_module.ingest_pdf(
            buffer.getvalue(),
            "empty.pdf"
        )

    ingestion_module.collection.upsert.assert_not_called()
