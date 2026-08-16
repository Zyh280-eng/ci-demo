"""Project configuration loaded from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Runtime settings for the API test framework.

    Values can be overridden via environment variables:

    - ``API_BASE_URL``: target API base url (defaults to the local demo server)
    - ``API_TIMEOUT``:  default request timeout in seconds
    """

    base_url: str = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
    timeout: int = int(os.getenv("API_TIMEOUT", "10"))


settings = Settings()
