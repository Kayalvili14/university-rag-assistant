
import pytest

from chunking import split_text


def test_text_chunking():

    text = "one two three four five"

    chunks = split_text(
        text,
        chunk_size=3,
        overlap=1
    )

    assert chunks == [
        "one two three",
        "three four five"
    ]


def test_empty_text():

    assert split_text("") == []


def test_invalid_overlap():

    with pytest.raises(ValueError):

        split_text(
            "Sample text",
            chunk_size=5,
            overlap=5
        )


def test_short_text():

    chunks = split_text(
        "Hello world",
        chunk_size=100,
        overlap=20
    )

    assert chunks == ["Hello world"]
