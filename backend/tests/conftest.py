import os
import shutil
import tempfile

import pytest

_TEST_DATA_DIR = tempfile.mkdtemp(prefix="verixa-test-")
os.environ["VERIXA_DATA_DIR"] = _TEST_DATA_DIR
os.environ["VERIXA_SQLITE_PATH"] = os.path.join(_TEST_DATA_DIR, "verixa.db")
os.environ["VERIXA_QDRANT_PATH"] = os.path.join(_TEST_DATA_DIR, "qdrant")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


def pytest_sessionfinish(session, exitstatus):
    shutil.rmtree(_TEST_DATA_DIR, ignore_errors=True)
