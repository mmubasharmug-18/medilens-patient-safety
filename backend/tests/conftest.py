import os

os.environ.setdefault("MEDILENS_SECRET", "test-secret-for-the-test-suite")

import pytest

from app.db import connect
from app.seed import build_database


@pytest.fixture(autouse=True)
def no_real_ollama(monkeypatch):
    from app.services import llm

    def unreachable():
        raise OSError("Ollama is switched off in the test suite")

    monkeypatch.setattr(llm, "_ollama_models", unreachable)
    llm.reset()
    yield
    llm.reset()


@pytest.fixture(scope="session")
def db_path(tmp_path_factory):
    return build_database(tmp_path_factory.mktemp("db") / "test.db")


@pytest.fixture()
def conn(db_path):
    connection = connect(db_path)
    yield connection
    connection.close()


@pytest.fixture()
def fresh(tmp_path):
    connection = connect(build_database(tmp_path / "fresh.db"))
    yield connection
    connection.close()
