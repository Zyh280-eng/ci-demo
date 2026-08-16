"""Shared fixtures for the API test suite."""

import os

import pytest

from app.server import DemoApiServer
from core.config import settings
from core.http_client import HttpClient


@pytest.fixture(scope="session")
def base_url() -> str:
    """Return the API base url, starting a local demo server when needed.

    Set the ``API_BASE_URL`` environment variable to point the tests at an
    externally deployed service instead.
    """
    external = os.getenv("API_BASE_URL")
    if external:
        yield external
        return
    server = DemoApiServer()
    server.start()
    try:
        yield server.base_url
    finally:
        server.stop()


@pytest.fixture(scope="session")
def client(base_url: str) -> HttpClient:  # pylint: disable=redefined-outer-name
    """A requests-based API client pointed at the target service."""
    return HttpClient(base_url=base_url, timeout=settings.timeout)
