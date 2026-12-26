"""Never run account tests on the developer's real account database."""

import mongomock
import pytest
from app.auth import accounts


@pytest.fixture(autouse=True)
def test_accounts(monkeypatch):
    store = accounts.initialize(mongomock.MongoClient(tz_aware=True).account_tests)
    monkeypatch.setattr(accounts, "mongo", lambda: store)
    yield store
