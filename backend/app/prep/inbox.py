"""Read only candidate invitations, persist review fields, and never follow mail links."""

import base64, hashlib, html, os, re, secrets
from datetime import date, datetime
from urllib.parse import urlencode
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
import httpx
from cryptography.fernet import Fernet, InvalidToken
from dateutil.parser import parse
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from app.db import get_db
from app.auth.dependencies import get_current_user
from app.auth.accounts import consent, require_consent
from .store import Event, prefs, now
from .catalog import LANGUAGES, ROLES, LESSONS
from .gmail_errors import READ, check_grant, google_error

router = APIRouter(prefix="/api/prep")
GMAIL = "https://gmail.googleapis.com/gmail/v1/users/me"
TOKEN = "https://oauth2.googleapis.com/token"
TZ = ZoneInfo(os.getenv("PREP_ZONE") or "Asia/Kolkata")


def today():
    return datetime.now(TZ).date()


def configured():
    return all(
        os.getenv(x)
        for x in ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GMAIL_ENCRYPTION_KEY")
    )


def vault():
    if not configured():
        raise HTTPException(
            503, "Set the Google OAuth and encryption settings in backend/.env first."
        )
    try:
        return Fernet(os.environ["GMAIL_ENCRYPTION_KEY"].encode())
    except (ValueError, TypeError):
        raise HTTPException(503, "Generate a valid GMAIL_ENCRYPTION_KEY. See README.")


def redirect():
    return os.getenv("GMAIL_REDIRECT_URI") or "http://127.0.0.1:8000/"


MONTH = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
DATE = rf"\b(?:\d{{4}}-\d{{1,2}}-\d{{1,2}}|\d{{1,2}}[./-]\d{{1,2}}[./-]\d{{2,4}}|\d{{1,2}}(?:st|nd|rd|th)?[ -]+{MONTH}(?:,?[ -]+\d{{4}})?|{MONTH}\s+\d{{1,2}}(?:st|nd|rd|th)?(?:,?\s+\d{{4}})?)\b"


def detect_day(text):
    for found in re.finditer(DATE, text, re.I):
        value = found.group()
        try:
            d = parse(
                value,
                dayfirst=not re.match(r"^\d{4}", value),
                default=datetime.combine(today(), datetime.min.time()),
            ).date()
            if (
                d < today()
                and not re.search(r"\d{4}|[./-]\d{2}$", value)
                and today().month == 12
                and d.month == 1
            ):
                d = d.replace(year=d.year + 1)
            if d >= today():
                return d.isoformat()
        except (ValueError, OverflowError):
            continue
    return None


def analyse(text, fallback):
    text = " ".join(text.split())
    if not re.search(
        r"\b(interviews?|assessment|test|coding round|hiring challenge|technical round|screening|online exam)\b",
        text,
        re.I,
    ):
        return None
    if re.search(
        r"\b(cancelled|canceled|unsuccessful|regret to inform|interview tips)\b",
        text,
        re.I,
    ):
        return None
    kind = (
        "Interview" if re.search(r"interview|technical round", text, re.I) else "Test"
    )
    variants = {
        "C": r"C(?![+#])",
        "C++": r"C\+\+(?:\d+)?",
        "C#": r"C#",
        "JavaScript": "javascript|node[.]?js",
        "Go": r"golang|Go(?=\s*(?:,|/|\.|$|or |and ))",
        "Python": r"python(?:\s?3)?",
    }
    langs = [
        n
        for n in LANGUAGES
        if re.search(
            r"(?<![\w+#])(?:" + variants.get(n, re.escape(n)) + r")(?![\w+#])",
            text,
            re.I,
        )
    ]
    variants = [
        ("Front[ -]?end", "Frontend Engineer"),
        ("Back[ -]?end", "Backend Engineer"),
        ("Full[ -]?stack", "Full Stack Engineer"),
        ("Data (?:Analyst|Analytics)", "Data Analyst"),
        ("ML|machine learning|data scientist", "ML Engineer"),
        ("Android|iOS|mobile", "Mobile Engineer"),
        ("DevOps|SRE", "DevOps Engineer"),
        ("QA|quality assurance", "QA Engineer"),
        ("SDE|software (?:developer|engineer)", "Software Engineer"),
    ]
    role = next(
        (r for exp, r in variants if re.search(r"\b(?:" + exp + r")\b", text, re.I)),
        fallback,
    )
    aliases = {
        "Dynamic Programming": "dp",
        "Graphs": "bfs|dfs|graph",
        "System Design": "hld",
        "LLD": "low.level design",
        "APIs": "api|rest",
        "Trees": "binary tree|tree",
        "Stacks": "stack",
        "Queues": "queue",
        "Strings": "string",
        "Arrays": "array",
        "Hashing": "hash map|hash table",
        "Linked Lists": "linked list",
        "UI State": "react",
        "Statistics": "probability",
    }
    topics = [
        t
        for t in LESSONS
        if re.search(
            r"\b(?:" + re.escape(t) + "|" + aliases.get(t, "(?!)") + r")\b",
            text.replace("-", " "),
            re.I,
        )
    ]
    return dict(
        kind=kind, role=role, languages=langs, day=detect_day(text), topics=topics[:7]
    )


def message_body(part):
    if part.get("filename"):
        return ""
    if part.get("mimeType") in ("text/plain", "text/html"):
        data = part.get("body", {}).get("data", "")
        value = base64.urlsafe_b64decode(data + "===").decode("utf8", "replace")[:30000]
        return html.unescape(re.sub(r"<[^>]*>", " ", value))
    return " ".join(message_body(p) for p in part.get("parts", []))[:30000]


def exchange(**fields):
    try:
        r = httpx.post(
            TOKEN,
            data=dict(
                client_id=os.environ["GOOGLE_CLIENT_ID"],
                client_secret=os.environ["GOOGLE_CLIENT_SECRET"],
                **fields,
            ),
            timeout=12,
        )
        r.raise_for_status()
        return check_grant(r.json())
    except (httpx.HTTPError, ValueError) as exc:
        stage = "refresh" if fields.get("grant_type") == "refresh_token" else "token"
        raise google_error(exc, stage) from None


@router.post("/gmail/consent")
def grant_consent(user=Depends(get_current_user)):
    consent(user, True)
    return {"allowed": True}


@router.post("/gmail/start")
def start(user=Depends(get_current_user), db=Depends(get_db)):
    require_consent(user)
    vault()
    p = prefs(db, user)
    p.oauth_state = secrets.token_urlsafe(32)
    p.oauth_exp = now() + 600
    db.commit()
    return {
        "url": "https://accounts.google.com/o/oauth2/v2/auth?"
        + urlencode(
            dict(
                client_id=os.environ["GOOGLE_CLIENT_ID"],
                redirect_uri=redirect(),
                response_type="code",
                access_type="offline",
                prompt="consent",
                scope=READ,
                login_hint=user.email,
                state=p.oauth_state,
            )
        )
    }


class OAuth(BaseModel):
    code: str = Field(min_length=5, max_length=4096)
    state: str = Field(max_length=128)


@router.post("/gmail/finish")
def finish(req: OAuth, user=Depends(get_current_user), db=Depends(get_db)):
    require_consent(user)
    cipher = vault()
    p = prefs(db, user)
    if (
        not p.oauth_state
        or not secrets.compare_digest(p.oauth_state, req.state)
        or p.oauth_exp <= now()
    ):
        raise HTTPException(400, "This connection expired. Please connect again.")
    p.oauth_state = None
    db.commit()
    data = exchange(
        code=req.code, grant_type="authorization_code", redirect_uri=redirect()
    )
    try:
        r = httpx.get(
            GMAIL + "/profile",
            headers={"Authorization": "Bearer " + data["access_token"]},
            timeout=12,
        )
        r.raise_for_status()
        address = r.json()["emailAddress"]
        if not isinstance(address, str) or not address:
            raise ValueError()
    except (httpx.HTTPError, KeyError, ValueError, TypeError) as exc:
        raise google_error(exc, "profile") from None
    if address.lower() != user.email.lower():
        raise HTTPException(403, "Connect the same address you verified at sign-in.")
    if not data.get("refresh_token"):
        raise HTTPException(400, "Offline consent missing. Please reconnect.")
    p.refresh = cipher.encrypt(data["refresh_token"].encode()).decode()
    p.scanned = 0
    db.commit()
    return {"connected": True}


@router.delete("/gmail")
def disconnect(user=Depends(get_current_user), db=Depends(get_db)):
    p = prefs(db, user)
    consent(user, False)
    token = p.refresh
    p.refresh = p.oauth_state = None
    p.scanned = 0
    db.query(Event).filter(
        Event.user_id == user.id, Event.source != None, Event.status != "active"
    ).delete()
    db.commit()
    revoked = False
    if token:
        try:
            r = httpx.post(
                "https://oauth2.googleapis.com/revoke",
                data={"token": vault().decrypt(token.encode()).decode()},
                timeout=8,
            )
            revoked = r.is_success
        except (HTTPException, httpx.HTTPError, InvalidToken):
            pass
    return {"revoked": revoked or not token}


def candidates(access):
    with httpx.Client(
        timeout=12, headers={"Authorization": "Bearer " + access}
    ) as client:
        r = client.get(
            GMAIL + "/messages",
            params={
                "q": 'in:inbox newer_than:60d {interview assessment "coding round" "technical round" "online test" "coding test" "online exam" "hiring challenge"}',
                "maxResults": 25,
            },
        )
        r.raise_for_status()

        def read(item):
            response = client.get(
                GMAIL + "/messages/" + item["id"], params={"format": "full"}
            )
            response.raise_for_status()
            msg = response.json()
            part = msg.get("payload", {})
            title = next(
                (
                    h["value"]
                    for h in part.get("headers", [])
                    if h["name"].lower() == "subject"
                ),
                "Recruiting invitation",
            )
            return (
                item["id"],
                title[:120],
                title + " " + (message_body(part) or msg.get("snippet", "")),
            )

        with ThreadPoolExecutor(max_workers=4) as pool:
            return list(pool.map(read, r.json().get("messages", [])))


@router.post("/gmail/scan")
def scan(user=Depends(get_current_user), db=Depends(get_db)):
    require_consent(user)
    p = prefs(db, user)
    if not p.refresh:
        raise HTTPException(400, "Connect Gmail first.")
    if p.scanned > now() - 45:
        return {"added": 0, "recent": True}
    try:
        token = vault().decrypt(p.refresh.encode()).decode()
        items = candidates(
            exchange(grant_type="refresh_token", refresh_token=token)["access_token"]
        )
    except InvalidToken:
        raise HTTPException(
            400,
            "Saved Gmail connection cannot be decrypted. Disconnect and reconnect Gmail.",
        ) from None
    except (httpx.HTTPError, KeyError, ValueError, TypeError) as exc:
        raise google_error(exc, "inbox") from None
    added = 0
    for mid, title, body in items:
        source = hashlib.sha256((user.id + mid).encode()).hexdigest()
        if db.query(Event).filter_by(user_id=user.id, source=source).first():
            continue
        fields = analyse(body, p.role)
        if fields:
            db.add(
                Event(
                    user_id=user.id,
                    source=source,
                    title=title,
                    added=str(today()),
                    **fields,
                )
            )
            added += 1
    p.scanned = now()
    db.commit()
    return {"added": added}


class Paste(BaseModel):
    text: str = Field(min_length=2, max_length=30000)


@router.post("/extract")
def extract(req: Paste, user=Depends(get_current_user), db=Depends(get_db)):
    result = analyse(req.text, prefs(db, user).role)
    if not result:
        raise HTTPException(
            422, "No interview or test found. You can fill in the details directly."
        )
    return dict(title=req.text.strip().splitlines()[0][:120], **result)


class Invite(BaseModel):
    id: str | None = None
    title: str = Field(min_length=1, max_length=120)
    kind: Literal["Interview", "Test"]
    role: str
    languages: list[str]
    topics: list[str] = Field(default_factory=list, max_length=7)
    day: date


def event_for(db, user, id):
    event = db.query(Event).filter_by(id=id, user_id=user.id).first()
    if not event:
        raise HTTPException(404, "Invitation not found.")
    return event


@router.post("/events")
def confirm(req: Invite, user=Depends(get_current_user), db=Depends(get_db)):
    p = prefs(db, user)
    if (
        req.role not in ROLES
        or not set(req.topics) <= LESSONS.keys()
        or not set(req.languages) <= LANGUAGES.keys()
        or not req.title.strip()
    ):
        raise HTTPException(422, "Check role, title and languages.")
    if (req.day - today()).days > 1095:
        raise HTTPException(422, "Choose an event within the next three years.")
    if req.day < today():
        raise HTTPException(422, "Choose today or a future date.")
    event = (
        event_for(db, user, req.id)
        if req.id
        else Event(user_id=user.id, added=str(today()))
    )
    for k, v in req.model_dump(mode="json", exclude={"id"}).items():
        setattr(event, k, v)
    event.status = "active"
    db.add(event)
    db.flush()
    p.selected = event.id
    db.commit()
    return {"id": event.id}


@router.delete("/events/{id}")
def remove(id: str, user=Depends(get_current_user), db=Depends(get_db)):
    e = event_for(db, user, id)
    p = prefs(db, user)
    if p.selected == id:
        p.selected = "auto"
    if e.source:
        e.title = "Dismissed"
        e.day = None
        e.languages = []
        e.status = "dismissed"
    else:
        db.delete(e)
    db.commit()
    return {"deleted": True}
