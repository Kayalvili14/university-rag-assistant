
import importlib.util
import sys
import pytest

from pathlib import Path
from types import ModuleType
from unittest.mock import Mock


BASE_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture
def load_module(monkeypatch):

    def load(filename):

        path = BASE_DIR / f"{filename}.py"

        name = f"isolated_{filename}"

        spec = importlib.util.spec_from_file_location(
            name,
            path
        )

        module = importlib.util.module_from_spec(spec)

        monkeypatch.setitem(
            sys.modules,
            name,
            module
        )

        spec.loader.exec_module(module)

        return module

    return load


@pytest.fixture
def stub_module(monkeypatch):

    def stub(name, **attributes):

        module = ModuleType(name)

        for key, value in attributes.items():
            setattr(module, key, value)

        monkeypatch.setitem(
            sys.modules,
            name,
            module
        )

        return module

    return stub


@pytest.fixture
def rag_module(load_module, stub_module):

    stub_module(
        "retriever",
        retrieve=Mock()
    )

    stub_module(
        "llm",
        generate_answer=Mock()
    )

    return load_module("rag")
