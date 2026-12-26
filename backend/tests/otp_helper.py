from unittest.mock import patch
from types import SimpleNamespace
from app.auth import accounts as a
from app.main import app, get_db
from app.models.user import User

PASSWORD = "River on a quiet hill 472!"


def create_access_token(subject):
    # Fixtures for older collector tests start with a seeded practice user.
    source = app.dependency_overrides.get(get_db, get_db)()
    try:
        user = next(source).get(User, subject)
        doc = {"_id": subject, "email": user.email.lower(), "version": 1}
        a.mongo().users.replace_one({"_id": subject}, doc, upsert=True)
        return a.new_session(doc, False)[0]
    finally:
        source.close()


def registration(email, **values):
    return dict(
        {
            "email": email,
            "full_name": "Alice Student",
            "stage": "Student",
            "leetcode": "lea_1",
            "codechef": "chef_1",
            "codeforces": "forces_1",
            "github_url": "https://github.com/lea-one/",
            "password": PASSWORD,
            "role": "Software Engineer",
            "interests": ["LLD", "System Design"],
            "terms": True,
            "terms_version": a.TERMS,
            "gmail": False,
        },
        **values,
    )


def proof(client, email, purpose="signup", remember=True):
    payload = {"email": email, "purpose": purpose}
    with patch("app.prep.otp.deliver", return_value="email") as delivery:
        res = client.post(
            "/api/auth/request",
            json={**payload, "password": PASSWORD} if purpose == "login" else payload,
        )
        assert res.status_code == 200, res.text
    return client.post(
        "/api/auth/verify",
        json={**payload, "remember": remember, "code": delivery.call_args.args[1]},
    )


def signin(client, email):
    client.cookies.clear()
    existing = a.mongo().users.find_one({"email": email})
    res = proof(client, email, "login" if existing else "signup")
    assert res.status_code == 200, res.text
    if not existing:
        res = client.post("/api/auth/register", json=registration(email))
    assert res.status_code == 200, res.text
    # Feed the session from the cookie into existing non-browser client tests.
    record = {**res.json(), "access_token": res.cookies[a.SESSION]}
    client.cookies.clear()
    return SimpleNamespace(
        json=lambda: record, status_code=res.status_code, text=res.text
    )
