"""API test framework core package."""

from core.config import settings
from core.http_client import HttpClient

__all__ = ["settings", "HttpClient"]
