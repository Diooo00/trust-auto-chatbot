import os

# API Key dummy khusus automated testing.
# Tidak digunakan untuk request Gemini.
os.environ.setdefault(
    "GEMINI_API_KEY",
    "test-api-key"
)

os.environ.setdefault(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client