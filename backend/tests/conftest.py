import os

os.environ.update(ENV="dev", DATABASE_URL="sqlite://", WA_ENABLED="false", GEMINI_API_KEY="", WA_APP_SECRET="")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.whatsapp import client as wa  # noqa: E402

HEADERS = {"X-Requested-With": "scamsaathi"}


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    wa.OUTBOX.clear()
    yield


@pytest.fixture
def db():
    s = SessionLocal()
    yield s
    s.close()


@pytest.fixture
def api():
    with TestClient(app) as c:
        c.headers.update(HEADERS)
        yield c
