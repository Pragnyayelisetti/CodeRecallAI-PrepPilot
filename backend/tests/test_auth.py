import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # Ensures all SQLAlchemy models are registered with Base.metadata!
from app.main import app
from app.db import Base, get_db

# Use StaticPool so in-memory SQLite database persists across sessions during tests
TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_test_database():
    """Create fresh database tables before each test and drop them afterwards."""
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0.0"}


from tests.otp_helper import signin, registration
from unittest.mock import patch
from app.prep.store import Challenge, Session
from app.models.user import User
from app.prep.inbox import today
from datetime import timedelta

EMAIL = "alice@example.com"


def request():
    with patch("app.prep.otp.deliver", return_value="email") as delivery:
        res = client.post(
            "/api/auth/request", json={"purpose": "signup", "email": EMAIL}
        )
        assert res.status_code == 200
        assert set(res.json()) == {"channel", "expires_in"}
        return delivery.call_args.args[1]


def verify(code):
    return client.post(
        "/api/auth/verify", json={"purpose": "signup", "email": EMAIL, "code": code}
    )


def test_no_legacy_bypass_or_anonymous_access():
    assert client.post("/api/auth/login", json={}).status_code == 404
    assert (
        client.post("/api/auth/register", json=registration(EMAIL)).status_code == 401
    )
    for path in ["auth/me", "prep/home"]:
        assert client.get("/api/" + path).status_code == 401


def test_code_is_single_use_and_signin_preserves_account():
    code = request()
    with TestingSessionLocal() as db:
        assert db.query(User).count() == 0
        assert db.get(Challenge, EMAIL).digest != code
    assert (
        client.post(
            "/api/auth/request", json={"purpose": "signup", "email": EMAIL}
        ).status_code
        == 429
    )
    assert verify(code).json()["next"] == "register"
    assert client.get("/api/auth/me").status_code == 401
    r = client.post("/api/auth/register", json=registration(EMAIL))
    assert r.status_code == 200 and r.json()["user"]["email"] == EMAIL
    assert "hashed_password" not in r.text
    assert verify(code).status_code == 401
    assert signin(client, EMAIL).json()["user"] == r.json()["user"]


def test_five_attempts_and_expiry():
    code = request()
    for _ in range(5):
        assert verify("000001" if code == "000000" else "000000").status_code == 401
    assert verify(code).status_code == 401
    with TestingSessionLocal() as db:
        row = db.get(Challenge, EMAIL)
        row.attempts = 0
        row.sent -= 301
        db.commit()
    assert verify(code).status_code == 401


def test_delivery_failure_rolls_back():
    with patch("app.prep.otp.deliver", side_effect=OSError("failure")):
        assert (
            client.post(
                "/api/auth/request", json={"purpose": "signup", "email": EMAIL}
            ).status_code
            == 503
        )
    request()


def auth(email=EMAIL):
    return {"Authorization": "Bearer " + signin(client, email).json()["access_token"]}


def home(h):
    res = client.get("/api/prep/home", headers=h)
    assert res.status_code == 200, res.text
    return res.json()


def post(h, path, **obj):
    return client.post("/api/prep/" + path, headers=h, json=obj)


def test_invite_confirm_language_scope_and_user_isolation():
    a = auth()
    b = auth("another@example.com")
    next_day = today() + timedelta(days=3)
    invite = post(
        a,
        "extract",
        text=f"Backend engineer interview on {next_day}. Allowed C++ and Java.",
    ).json()
    assert invite["role"] == "Backend Engineer" and set(invite["languages"]) == {
        "C++",
        "Java",
    }
    ident = post(a, "events", **invite).json()["id"]
    d = home(a)
    assert len(d["plan"]) == 3 and d["plan"][-1]["day"] == str(
        next_day - timedelta(days=1)
    )
    assert {"test", "interview"} <= {x["kind"] for x in d["plan"][-1]["tasks"]}
    assert (
        post(
            a, "run", action="run", language="Python", code="print(1)", topic="Arrays"
        ).status_code
        == 403
    )
    assert home(b)["event"] is None
    assert client.delete("/api/prep/events/" + ident, headers=b).status_code == 404
    assert post(b, "events", **invite, id=ident).status_code == 404
    assert (
        post(a, "events", **dict(invite, id=ident, day=str(today()))).status_code == 200
    )
    assert home(a)["plan"] == []
    assert (
        post(
            a, "events", **dict(invite, id=ident, day=str(today() - timedelta(days=1)))
        ).status_code
        == 422
    )
    assert client.delete("/api/prep/events/" + ident, headers=a).status_code == 200
    assert home(a)["event"] is None


def test_personal_plan_lesson_design_streak_and_play():
    h = auth()
    assert (
        post(
            h,
            "preferences",
            role="Frontend Engineer",
            duration=7,
            mode="practice",
            interests=["LLD"],
            selected="personal",
        ).status_code
        == 200
    )
    d = home(h)
    assert d["role"] == "Frontend Engineer" and d["streak"] == 0 and len(d["plan"]) == 7
    assert all(t["kind"] != "lesson" for x in d["plan"] for t in x["tasks"])
    assert not post(h, "lesson", item="Arrays", answer="6").json()["passed"]
    assert post(h, "lesson", item="Arrays", answer="7").json()["passed"]
    assert post(h, "game", name="stack", score=60).status_code == 200
    assert post(h, "game", name="stack", score=20).status_code == 200
    assert (
        post(
            h,
            "design",
            item="LLD|0",
            answer="Each member records a loan for a copy with an atomic return and fee.",
        ).json()["score"]
        == 100
    )
    d = home(h)
    assert (
        d["bests"]["stack"] == 60 and d["streak"] == 1 and "lesson|Arrays" in d["done"]
    )


def test_real_js_submission_and_recommendation():
    h = auth()
    run = dict(action="submit", topic="Hashing", language="JavaScript")
    assert not post(h, "run", **run, code="print(1)").json()["accepted"]
    assert home(h)["plan"][0]["topic"] == "Hashing"
    code = 'readline();let s=new Set(),ans=-1;for(let v of readline().split(" ")){trace(v);if(s.has(v)){ans=v;break}s.add(v)}print(ans)'
    r = post(h, "run", **run, code=code).json()
    assert (
        r["accepted"]
        and r["passed"] == r["count"] >= 8
        and r["frames"] == ["5", "2", "8", "2"]
    )
    d = home(h)
    assert d["mastery"][0]["rate"] == 50 and d["total"] == 2 and d["streak"] == 1
    subs = client.get("/api/submissions", headers=h).json()
    assert (
        client.get(
            "/api/submissions/" + subs[0]["id"] + "/source-code", headers=h
        ).status_code
        == 200
    )
    assert "error" in post(h, "run", **run, code="while(true){}").json()


READY = dict(
    face="single", fullscreen=True, camera_match=True, audio=True, phone_clear=True
)


@pytest.mark.parametrize("kind", ["interview", "test"])
def test_three_strikes_end_round_and_no_cross_user_access(kind):
    h = auth()
    started = post(h, "mock/start", **READY, kind=kind).json()
    path = "mock/" + started["id"]
    assert "correct" not in started
    assert post(auth("bob@example.com"), path, action="status").status_code == 404
    for i in range(3):
        if i:
            assert "prompt" in post(h, path, action="resume", ready=READY).json()
        r = post(h, path, action="strike", reason="Fullscreen closed").json()
        assert len(r["strikes"]) == i + 1
        assert r["status"] == ("terminated" if i == 2 else "live")
    assert (
        post(h, path, action="answer", ready=READY, answer="anything").json()["index"]
        == 0
    )
    assert home(h)["streak"] == 0


def test_mock_lock_complete_and_expire():
    h = auth()
    s = post(h, "mock/start", **READY, kind="test").json()
    path = "mock/" + s["id"]
    assert s["count"] == 12 and s["seconds"] > 1060
    for i in range(12):
        answer = s["options"][0]
        s = post(h, path, action="answer", ready=READY, answer=answer, index=i).json()
        if i == 0:
            assert (
                post(
                    h, path, action="answer", ready=READY, answer=answer, index=i
                ).status_code
                == 409
            )
    assert (
        s["status"] == "completed" and len(s["review"]) == 12 and home(h)["streak"] == 1
    )
    s = post(h, "mock/start", **READY, kind="interview").json()
    with TestingSessionLocal() as db:
        db.get(Session, s["id"]).deadline = 1
        db.commit()
    assert (
        post(h, "mock/" + s["id"], action="answer", ready=READY, answer="hello").json()[
            "status"
        ]
        == "expired"
    )


def test_gmail_mocked_oauth_scan_and_disconnect(monkeypatch):
    from cryptography.fernet import Fernet
    from urllib.parse import urlparse, parse_qs
    from app.prep.store import Preferences

    for k in ["GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"]:
        monkeypatch.setenv(k, "dev")
    monkeypatch.setenv("GMAIL_ENCRYPTION_KEY", Fernet.generate_key().decode())
    h = auth()

    assert post(h, "gmail/start").status_code == 403
    assert post(h, "gmail/consent").status_code == 200

    def start():
        url = post(h, "gmail/start").json()["url"]
        return parse_qs(urlparse(url).query)["state"][0]

    with (
        patch(
            "app.prep.inbox.exchange",
            return_value={"access_token": "test", "refresh_token": "refresh_value"},
        ),
        patch("app.prep.inbox.httpx.get") as profile,
    ):
        state = start()
        assert post(h, "gmail/finish", code="abcde", state="invalid").status_code == 400
        profile.return_value.json.return_value = {"emailAddress": "other@example.com"}
        assert post(h, "gmail/finish", code="abcde", state=state).status_code == 403
        profile.return_value.json.return_value = {"emailAddress": EMAIL}
        assert post(h, "gmail/finish", code="abcde", state=start()).status_code == 200
        with patch(
            "app.prep.inbox.candidates",
            return_value=[
                ("id1", "Test", "Online test on 21 May 2035 in Python"),
                ("id2", "News", "Lunch plan"),
            ],
        ):
            assert post(h, "gmail/scan").json()["added"] == 1
            with TestingSessionLocal() as db:
                p = db.query(Preferences).one()
                assert p.refresh != "refresh_value"
                p.scanned = 0
                db.commit()
            assert post(h, "gmail/scan").json()["added"] == 0
    assert len(home(h)["events"]) == 1
    with patch("app.prep.inbox.httpx.post") as revoke:
        revoke.return_value.is_success = True
        assert client.delete("/api/prep/gmail", headers=h).json()["revoked"]
    assert home(h)["events"] == []


def test_mime_and_extraction():
    from app.prep.inbox import message_body, analyse
    import base64

    def encoded(text):
        return base64.urlsafe_b64encode(text.encode()).decode()

    date_value = str(today() + timedelta(days=5))
    body = message_body(
        {
            "parts": [
                {
                    "mimeType": "text/html",
                    "body": {
                        "data": encoded(
                            f"<p>Frontend interview on {date_value}.</p><b>JavaScript or C++17</b>"
                        )
                    },
                },
                {
                    "mimeType": "text/plain",
                    "filename": "ignore.txt",
                    "body": {"data": encoded("Python")},
                },
            ]
        }
    )
    data = analyse(body, "QA Engineer")
    assert data["day"] == date_value and set(data["languages"]) == {"JavaScript", "C++"}
    assert data["role"] == "Frontend Engineer" and data["kind"] == "Interview"
    assert analyse("Your interview has been cancelled", "ML Engineer") is None
    assert analyse("Order delivered", "Data Analyst") is None


def test_smtp_starttls_transport(monkeypatch):
    from app.prep.otp import deliver

    for k, v in dict(
        OTP_MODE="smtp",
        SMTP_HOST="mail.example.com",
        SMTP_PORT="587",
        SMTP_FROM="sender@example.com",
        SMTP_USER="sender",
        SMTP_PASSWORD="test",
    ).items():
        monkeypatch.setenv(k, v)
    with patch("app.prep.otp.smtplib.SMTP") as smtp:
        assert deliver(EMAIL, "975310", False) == "email"
        connection = smtp.return_value.__enter__.return_value
        connection.starttls.assert_called_once()
        mail = connection.send_message.call_args.args[0]
        assert mail["To"] == EMAIL and "975310" in mail.get_content()


def test_judge_transport_and_trace(monkeypatch):
    from app.prep.runner import execute
    import base64

    monkeypatch.setenv("JUDGE0_URL", "https://judge.example.com")
    with (
        patch("app.prep.runner.httpx.Client") as client,
        patch("app.prep.runner.time.sleep"),
    ):
        judge = client.return_value.__enter__.return_value
        judge.post.return_value.json.return_value = {"token": "task"}
        judge.get.return_value.json.side_effect = [
            {"status": {"id": 2}},
            {"status": {"id": 3}, "stdout": base64.b64encode(b"TRACE:7\n9\n").decode()},
        ]
        assert execute("source", "1\n9", "C++") == {"stdout": "9\n", "frames": ["7"]}
        payload = judge.post.call_args.kwargs["json"]
        assert not payload["enable_network"] and payload["language_id"] == 54


def test_optional_coach_validates_line_numbers(monkeypatch):
    from app.prep.tutor import explain
    from app.prep.catalog import TASKS
    from fastapi import HTTPException
    import json

    monkeypatch.setenv("ENABLE_CODE_COACH", "true")
    with patch("app.prep.tutor.get_llm_service") as get:
        service = get.return_value
        service.provider = "groq"
        service.api_key = "test"
        move = {
            "line": 1,
            "prompt": "What prints?",
            "choices": ["0", "1"],
            "correct": 0,
            "why": "Literal zero.",
        }
        service.generate_response.return_value = json.dumps(
            dict(moves=[move], improvement="Read input.")
        )
        assert explain("print(0)", "Python", TASKS["Hashing"]).moves[0].line == 1
        move["line"] = 4
        service.generate_response.return_value = json.dumps(
            dict(moves=[move], improvement="Read input.")
        )
        with pytest.raises(HTTPException) as error:
            explain("print(0)", "Python", TASKS["Hashing"])
        assert error.value.status_code == 502


def test_local_runner_has_no_host_callbacks():
    from app.prep.runner import javascript

    assert (
        javascript("print(typeof require, typeof process,typeof fetch)", "")[
            "stdout"
        ].strip()
        == "undefined undefined undefined"
    )


def test_personal_mastery_depends_on_user():
    from app.models.submission import SubmissionRecord

    record = signin(client, "streak@example.com").json()
    h = {"Authorization": "Bearer " + record["access_token"]}
    with TestingSessionLocal() as db:
        db.add(
            SubmissionRecord(
                id="rec",
                user_id=record["user"]["id"],
                platform="codeforces",
                problem_id="1A",
                problem_title="Practice",
                problem_url="https://example.com",
                submission_id="100",
                language="cpp",
                verdict="WRONG_ANSWER",
                tags=["dp"],
                submitted_at="2026-12-01T10:00:00Z",
                code="",
            )
        )
        db.commit()
    d = home(h)
    assert d["mastery"][0]["topic"] == "Dynamic Programming"
    assert d["plan"][0]["topic"] == "Dynamic Programming"
    assert home(auth("streak2@example.com"))["mastery"] == []


def test_presence_required_and_no_answers_during_loss():
    from app.prep.store import RoundGuard

    h = auth()
    for data in (
        {},
        {"face": "none", "fullscreen": True},
        {"face": "single", "fullscreen": False},
    ):
        assert post(h, "mock/start", kind="test", **data).status_code == 422
    s = post(h, "mock/start", kind="test", **READY).json()
    path = "mock/" + s["id"]
    answer = s["options"][0]
    assert post(h, path, action="answer", answer=answer).status_code == 422
    for reason in ("Face not visible", "Multiple faces"):
        r = post(h, path, action="strike", reason=reason).json()
        assert r["paused"] and "prompt" not in r
        dupe = post(h, path, action="strike", reason=reason).json()
        assert dupe["strikes"] == r["strikes"]
        held = post(h, path, action="answer", answer=answer, ready=READY).json()
        assert held["index"] == 0 and held["paused"]
        assert post(h, path, action="resume").status_code == 422
        assert (
            post(h, path, action="resume", ready=READY).json()["prompt"] == s["prompt"]
        )
    with TestingSessionLocal() as db:
        db.get(RoundGuard, s["id"]).last_check -= 20
        db.commit()
    ended = post(h, path, action="answer", answer=answer, ready=READY).json()
    assert ended["status"] == "terminated" and ended["index"] == 0
    assert ended["strikes"] == [
        "Face not visible",
        "Multiple faces",
        "Monitoring interrupted",
    ]


def test_stats_and_topic_selection():
    h = auth()
    b = auth("bob@example.org")
    p = "mock/start"
    assert post(h, p, kind="test", face="single", fullscreen=True).status_code == 422
    s = post(h, p, kind="test", topic="SQL", **READY).json()
    assert s["topic"] == "SQL"
    for _ in range(12):
        assert s["topic"] == "SQL"
        s = post(
            h,
            "mock/" + s["id"],
            action="answer",
            index=s["index"],
            answer=s["options"][0],
            ready=READY,
        ).json()
    assert s["status"] == "completed"
    evt = dict(
        title="New",
        day=str(today() + timedelta(days=5)),
        kind="Interview",
        role="Frontend Engineer",
        languages=[],
        topics=["Graphs", "Strings"],
    )
    assert post(h, "events", **evt).status_code == 200
    s = post(h, p, kind="interview", topic="SQL", **READY).json()
    assert s["count"] == 10 and s["seconds"] >= 1490
    with TestingSessionLocal() as db:
        assert {"Graphs", "Strings"} == {
            q["topic"] for q in db.get(Session, s["id"]).questions[3:]
        }
    for reason in ("Phone visible", "Face mismatch", "Unexpected speech"):
        post(h, "mock/" + s["id"], action="strike", reason=reason)
        post(h, "mock/" + s["id"], action="resume", ready=READY)
    data = client.get("/api/auth/statistics", headers=h).json()
    assert (
        len(data["rounds"]) == 2
        and data["rounds"][0]["violations"] == 3
        or len(data["rounds"]) == 2
        and data["rounds"][1]["violations"] == 3
    )
    assert "Phone visible" in client.get("/api/auth/statistics.csv", headers=h).text
    assert "Phone visible" not in client.get("/api/auth/statistics.csv", headers=b).text


def test_curriculum_and_reference_solutions():
    import quickjs
    from app.prep.catalog import BANK, EXERCISES, LESSONS
    from app.prep.rounds import build
    from app.prep.mock import QUIZ, ROUNDS

    for t in LESSONS:
        qs = build("test", "Backend Engineer", [t], QUIZ, ROUNDS)
        assert len(qs) == 12 and all(
            q["topic"] == t and q["correct"] in q["options"] for q in qs
        )
    for t, keys in BANK.items():
        assert {EXERCISES[k]["level"] for k in keys} == {"Easy", "Medium", "Hard"}
        for k in keys:
            e = EXERCISES[k]
            assert e["frames"] and int(e["frames"][-1]["state"]) == e["cases"][0][1]
            for a, expected in e["cases"]:
                ctx = quickjs.Context()
                ctx.set_time_limit(1)
                ctx.set("input", str(len(a)) + "\n" + " ".join(map(str, a)))
                result = ctx.eval(
                    'let lines=input.split("\\n"), output;function readline(){return lines.shift()}function print(v){output=v}\n'
                    + e["code"]
                    + "\noutput"
                )
                assert result == expected, k
