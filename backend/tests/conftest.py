import os
import tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp(prefix="scamshield_test_")
os.environ["DATABASE_URL"] = f"sqlite:///{Path(_tmp) / 'test.db'}"
os.environ["ENABLE_EXTERNAL_REPUTATION"] = "false"
os.environ["SAFE_BROWSING_API_KEY"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c
