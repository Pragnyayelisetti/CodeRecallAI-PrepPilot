"""No live SMTP, Google account or user database required."""

from datetime import timedelta
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.auth import accounts as a
from app.prep.store import Preferences, Activity
from app.models.user import User
from app.models.profile import PlatformProfile
from tests.otp_helper import PASSWORD, registration, proof
from tests.test_auth import setup_test_database, TestingSessionLocal

EMAIL = "coder@example.org"


@pytest.fixture
def browser():
    return TestClient(app)


def create(client, **changes):
    assert proof(client, EMAIL).json()["next"] == "register"
    payload = registration(EMAIL, **changes)
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 200, response.text
    return response


def test_account_fields_goals_cookie_and_client_privacy(browser, test_accounts):
    handles = dict(leetcode="lee_test", codechef="chef_test", codeforces="cf_test")
    response = create(
        browser,
        **handles,
        organization="Demo College",
        role="Data Analyst",
        interests=["LLD"],
    )
    assert "password" not in response.text and "access_token" not in response.text
    row = test_accounts.users.find_one({"email": EMAIL})
    assert row["handles"] == handles and row["organization"] == "Demo College"
    assert row["password_hash"].startswith("$argon2id$") and PASSWORD not in str(row)
    assert row["terms"]["version"] == a.TERMS and not row["gmail"]["allowed"]
    session = test_accounts.sessions.find_one()
    assert session["_id"] == a.fingerprint(browser.cookies[a.SESSION])
    assert 2591980 < (session["expires_at"] - a.utc()).total_seconds() <= 2592000
    header = response.headers["set-cookie"].lower()
    assert (
        "max-age=2592000" in header
        and "httponly" in header
        and "samesite=lax" in header
    )
    home = browser.get("/api/prep/home").json()
    assert home["profiles"] == 3 and home["role"] == "Data Analyst"
    assert home["preferences"]["interests"] == ["LLD"]
    assert (
        browser.post(
            "/api/prep/preferences", json={**home["preferences"], "role": "QA Engineer"}
        ).status_code
        == 200
    )
    assert test_accounts.users.find_one()["role"] == "QA Engineer"


def test_signup_validation_and_enrollment_binding(browser, test_accounts):
    assert proof(browser, EMAIL).status_code == 200
    data = registration(EMAIL)
    for options in [
        {"terms": False},
        {"terms_version": "old"},
        {"password": "weak"},
        {"password": "Password1234567890!"},
        {"password": "12345678901234567890"},
        {"role": "invalid"},
        {"codechef": "../../x"},
        {"full_name": "  "},
    ]:
        assert (
            browser.post("/api/auth/register", json={**data, **options}).status_code
            == 422
        )
    assert (
        browser.post(
            "/api/auth/register", json={**data, "email": "other@example.org"}
        ).status_code
        == 401
    )
    assert test_accounts.users.count_documents({}) == 0
    key = browser.cookies[a.SETUP]
    assert browser.post("/api/auth/register", json=data).status_code == 200
    replay = TestClient(app)
    replay.cookies.set(a.SETUP, key)
    assert replay.post("/api/auth/register", json=data).status_code == 401
    assert proof(replay, EMAIL).status_code == 409
    assert replay.get("/api/auth/me").status_code == 401


def test_expired_setup_and_wrong_flow(browser, test_accounts):
    req = dict(email=EMAIL, purpose="signup")
    with patch("app.prep.otp.deliver", return_value="email") as mock:
        assert browser.post("/api/auth/request", json=req).status_code == 200
        code = mock.call_args.args[1]
    assert (
        TestClient(app).post("/api/auth/verify", json={**req, "code": code}).status_code
        == 401
    )
    assert (
        browser.post(
            "/api/auth/verify", json={**req, "purpose": "login", "code": code}
        ).status_code
        == 401
    )
    assert (
        browser.post("/api/auth/verify", json={**req, "code": code}).status_code == 200
    )
    test_accounts.enrollment.update_one(
        {}, {"$set": {"expires_at": a.utc() - timedelta(seconds=1)}}
    )
    assert (
        browser.post("/api/auth/register", json=registration(EMAIL)).status_code == 401
    )


def test_legacy_upgrade_keeps_same_progress_and_previous_handles(
    browser, test_accounts
):
    with TestingSessionLocal() as db:
        db.add(
            User(
                id="existing", username="previous", email=EMAIL, hashed_password="!old"
            )
        )
        db.add(
            Preferences(
                user_id="existing",
                role="ML Engineer",
                interests=["LLD"],
                refresh="old_link",
            )
        )
        db.add(PlatformProfile(user_id="existing", platform="leetcode", handle="first"))
        db.add(
            Activity(
                user_id="existing",
                day="2026-12-25",
                kind="game",
                item="stack",
                score=90,
            )
        )
        db.commit()
    info = proof(browser, EMAIL, "recover").json()
    assert (
        info["legacy"]
        and info["role"] == "ML Engineer"
        and info["handles"] == {"leetcode": "first"}
    )
    data = registration(
        EMAIL,
        leetcode="overwrite",
        codechef="new",
        role="ML Engineer",
        interests=["LLD"],
    )
    result = browser.post("/api/auth/register", json=data)
    assert result.json()["user"]["id"] == "existing"
    assert test_accounts.users.find_one()["handles"] == {
        "leetcode": "first",
        "codechef": "new",
        "codeforces": "forces_1",
    }
    home = browser.get("/api/prep/home").json()
    assert home["bests"]["stack"] == 90
    assert not home["gmail"]["connected"]
    assert browser.post("/api/prep/gmail/scan").status_code == 403
    with TestingSessionLocal() as db:
        assert db.query(User).count() == 1


def test_gmail_choice_and_revocation(browser, test_accounts):
    create(browser, gmail=True)
    assert browser.get("/api/prep/home").json()["gmail"]["consent"]
    assert browser.delete("/api/prep/gmail").status_code == 200
    assert not test_accounts.users.find_one()["gmail"]["allowed"]
    for endpoint, body in [
        ("start", {}),
        ("finish", dict(code="abcde", state="x")),
        ("scan", {}),
    ]:
        assert browser.post("/api/prep/gmail/" + endpoint, json=body).status_code == 403


def test_session_expiry_and_logout(browser, test_accounts):
    response = create(browser, remember=False)
    assert "max-age" not in response.headers.get_list("set-cookie")[0].lower()
    raw = browser.cookies[a.SESSION]
    assert browser.post("/api/auth/logout").status_code == 200
    assert (
        browser.get(
            "/api/auth/me", headers={"Authorization": "Bearer " + raw}
        ).status_code
        == 401
    )
    assert proof(browser, EMAIL, "login").status_code == 200
    test_accounts.sessions.update_many(
        {}, {"$set": {"expires_at": a.utc() - timedelta(seconds=5)}}
    )
    assert browser.get("/api/auth/me").status_code == 401


def test_recovery_revokes_sessions_and_requires_proof(browser, test_accounts):
    create(browser)
    second = TestClient(app)
    data = {"email": EMAIL, "password": "Another very different phrase.7"}
    assert second.post("/api/auth/reset", json=data).status_code == 401
    assert proof(second, EMAIL, "recover").json()["next"] == "reset"
    assert second.post("/api/auth/reset", json=data).status_code == 200
    assert second.get("/api/auth/me").status_code == 200
    assert browser.get("/api/auth/me").status_code == 401
    with patch("app.prep.otp.deliver") as send:
        assert (
            browser.post(
                "/api/auth/request",
                json={"purpose": "login", "password": PASSWORD, "email": EMAIL},
            ).status_code
            == 401
        )
        send.assert_not_called()
        send.return_value = "email"
        assert (
            browser.post(
                "/api/auth/request", json={"purpose": "login", **data}
            ).status_code
            == 200
        )
        assert browser.get("/api/auth/me").status_code == 401


def test_validation_does_not_echo_credentials_and_origin_checked(browser):
    invalid = "A-long-invalid-private-value" * 10
    r = browser.post(
        "/api/auth/request",
        json={"email": "x", "password": invalid, "purpose": "login"},
    )
    assert r.status_code == 422 and invalid not in r.text
    assert (
        browser.post(
            "/api/auth/logout",
            headers={"Origin": "https://outside.invalid", "X-CodeRecall": "web"},
        ).status_code
        == 403
    )
    assert (
        browser.post(
            "/api/auth/logout", headers={"Origin": "http://testserver"}
        ).status_code
        == 403
    )
    assert (
        browser.post(
            "/api/auth/logout",
            headers={"Origin": "http://testserver", "X-CodeRecall": "web"},
        ).status_code
        == 200
    )


def test_session_probe_and_failed_login_limit(browser):
    assert browser.get("/api/auth/session").json() is None
    create(browser)
    assert browser.get("/api/auth/session").json()["email"] == EMAIL
    wrong = dict(email=EMAIL, password="an incorrect password", purpose="login")
    with patch("app.prep.otp.deliver") as deliver:
        for _ in range(10):
            assert browser.post("/api/auth/request", json=wrong).status_code == 401
        assert browser.post("/api/auth/request", json=wrong).status_code == 429
        deliver.assert_not_called()


def test_profile_requirements_github_and_password_rules(browser, test_accounts):
    assert proof(browser, EMAIL).status_code == 200
    data = registration(EMAIL, password="Ru5!pion")

    def register(**updates):
        return browser.post("/api/auth/register", json={**data, **updates})

    for key in ("leetcode", "codeforces", "codechef", "github_url"):
        assert (
            browser.post(
                "/api/auth/register", json={k: v for k, v in data.items() if k != key}
            ).status_code
            == 422
        )
        assert register(**{key: "   "}).status_code == 422
    for url in (
        "http://github.com/test",
        "https://github.com/t/e",
        "https://github.com/",
        "https://github.com@login.com/user",
        "https://github.com/a--b",
        "https://github.com/settings",
        "https://github.com/ab?ref=123",
    ):
        assert register(github_url=url).status_code == 422
    for password in (
        "Ro5!pin",
        "RO5!PION",
        "ro5!pion",
        "Ros!pion",
        "Ru5 pion",
        "Ru5apion",
    ):
        assert register(password=password).status_code == 422
    response = register()
    assert response.status_code == 200, response.text
    url = "https://github.com/lea-one"
    assert test_accounts.users.find_one()["github_url"] == url
    assert response.json()["user"]["github_url"] == url
    assert browser.get("/api/auth/me").json()["github_url"] == url


def test_settings_and_export(browser, test_accounts):
    create(browser)
    url = "/api/auth/"
    old = browser.cookies[a.SESSION]
    new = "T0pic$81x"
    assert (
        browser.post(
            url + "change-password", json=dict(current="bad", password=new)
        ).status_code
        == 401
    )
    assert (
        browser.post(
            url + "change-password", json=dict(current=PASSWORD, password="bad")
        ).status_code
        == 422
    )
    assert (
        browser.post(
            url + "change-password", json=dict(current=PASSWORD, password=new)
        ).status_code
        == 200
    )
    assert (
        browser.get(url + "me", headers={"Authorization": "Bearer " + old}).status_code
        == 401
    )
    assert (
        browser.post(
            url + "request", json=dict(purpose="login", email=EMAIL, password=PASSWORD)
        ).status_code
        == 401
    )
    doc = test_accounts.users.find_one()
    browser.cookies.set(a.SESSION, a.new_session(doc, True)[0])
    assert browser.get(url + "statistics.csv").status_code == 200
    assert (
        browser.post(
            url + "delete-account", json=dict(current=new, confirmation="delete")
        ).status_code
        == 422
    )
    assert (
        browser.post(
            url + "delete-account", json=dict(current=PASSWORD, confirmation="DELETE")
        ).status_code
        == 401
    )
    assert (
        browser.post(
            url + "delete-account", json=dict(current=new, confirmation="DELETE")
        ).status_code
        == 200
    )
    assert not test_accounts.users.find_one() and not test_accounts.sessions.find_one()
    with TestingSessionLocal() as db:
        assert not db.query(User).first() and not db.query(PlatformProfile).first()
