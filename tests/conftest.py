from pathlib import Path

import pytest

from regllm.schema import Provision

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples" / "corpus"


@pytest.fixture
def examples_dir() -> Path:
    return EXAMPLES


def make_provision(**overrides) -> Provision:
    data = {
        "jurisdiction": "US",
        "regulator": "TEST",
        "instrument": "Test Part 1",
        "provision_id": "1 TEST 1.1",
        "title": "Test provision",
        "source_url": "https://www.ecfr.gov/current/title-1",
        "source_licence": "Public domain",
        "text": "A covered firm shall keep a record of each transaction. "
        "The firm must not destroy a record before the retention period ends.",
    }
    data.update(overrides)
    return Provision(**data)


@pytest.fixture
def provision() -> Provision:
    return make_provision()


FIXTURES = ROOT / "tests" / "fixtures" / "sources"


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    """Tests must never open a network connection."""
    import socket

    def refuse(*args, **kwargs):
        raise AssertionError("a test tried to open a network connection")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES
