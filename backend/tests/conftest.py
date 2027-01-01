"""Never run account tests on the developer's real account database."""

import mongomock
import pytest
from app.auth import accounts


@pytest.fixture(autouse=True)
def test_accounts(monkeypatch):
    # Never charge a developer's configured compiler while running tests.
    for name in (
        "ONLINECOMPILER_API_KEY",
        "CODERECALL_COMPILER",
        "JUDGE0_URL",
        "RUNNER_IMAGE",
    ):
        monkeypatch.delenv(name, raising=False)
    store = accounts.initialize(mongomock.MongoClient(tz_aware=True).account_tests)
    monkeypatch.setattr(accounts, "mongo", lambda: store)
    yield store
