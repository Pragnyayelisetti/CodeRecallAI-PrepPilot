"""Email verification for account creation, password login and recovery."""

import re, secrets, smtplib, ssl, hmac
from email.message import EmailMessage
from fastapi import APIRouter, Depends, Request, Response, HTTPException
from datetime import timedelta
from pymongo.errors import DuplicateKeyError
from pymongo import ReturnDocument
from sqlalchemy import select, delete, update
from sqlalchemy.exc import IntegrityError
from app.config import SECRET_KEY
from app.auth import accounts as a
from app.auth.passwords import strong_hash, check_login
from .catalog import ROLES, DESIGNS
from app.db import get_db
from app.models.user import User
from app.schema.auth import (
    UserResponse,
    CodeRequest,
    Proof,
    PasswordSetup,
    Registration,
)
from .store import Challenge, now, Preferences
from .mail_settings import otp_mode, mail_server, send_error

router = APIRouter(prefix="/api/auth")


def digest(address, code, purpose, flow, version):
    data = f"{address}|{purpose}|{flow}|{version}|{code}"
    return hmac.digest(SECRET_KEY.encode(), data.encode(), "sha256").hex()


def deliver(email, code, local):
    mode = otp_mode()
    if mode == "console" and local:
        print(f"[LOCAL ONLY] OTP for {email} = {code}", flush=True)
        return "console"
    if mode != "smtp":
        raise HTTPException(
            503, "Set OTP_MODE=smtp in backend/.env and restart for email delivery."
        )
    try:
        server_settings = mail_server()
    except ValueError as exc:
        raise HTTPException(503, str(exc)) from None
    host, port, sender = (
        server_settings.host,
        server_settings.port,
        server_settings.sender,
    )
    msg = EmailMessage()
    msg["Subject"] = "Your CodeRecall sign-in code"
    msg["From"] = sender
    msg["To"] = email
    msg.set_content(
        f"Your CodeRecall verification code is {code}. It expires in 5 minutes. Do not share it. If you did not request this code, ignore this email."
    )
    context = ssl.create_default_context()
    server = (
        smtplib.SMTP_SSL(host, port, timeout=12, context=context)
        if port == 465
        else smtplib.SMTP(host, port, timeout=12)
    )
    with server as smtp:
        if port != 465:
            smtp.starttls(context=context)
        if server_settings.username:
            smtp.login(server_settings.username, server_settings.password)
        smtp.send_message(msg)
    return "email"


@router.post("/request")
def request_code(
    req: CodeRequest, request: Request, response: Response, db=Depends(get_db)
):
    email = req.email.strip().lower()
    t = now()
    ip = request.client.host
    account = a.mongo().users.find_one({"email": email})
    if req.purpose == "login":
        check_login(account, req.password, email, ip)
    a.limit("send:" + ip, 40)
    a.limit("send-account:" + email, 10)
    flow = secrets.token_urlsafe(32)
    code = f"{secrets.randbelow(1000000):06d}"
    db.query(Challenge).filter(Challenge.sent <= t - 600).delete()
    if db.query(Challenge).filter_by(address=ip).count() >= 20:
        raise HTTPException(429, "Too many requests. Please wait ten minutes.")
    old = db.get(Challenge, email)
    if old and t - old.sent < 60:
        raise HTTPException(429, "Wait 60 seconds before requesting another code.")
    value = digest(email, code, req.purpose, flow, account["version"] if account else 0)
    if old:
        n = db.execute(
            update(Challenge)
            .where(Challenge.email == email, Challenge.sent <= t - 60)
            .values(sent=t, attempts=0, digest=value, address=ip)
        ).rowcount
        if not n:
            raise HTTPException(429, "A code was already requested.")
    else:
        db.add(Challenge(email=email, sent=t, digest=value, address=ip))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(429, "A code was already requested.")
    try:
        channel = deliver(email, code, ip in ("127.0.0.1", "::1"))
    except Exception as exc:
        db.execute(
            delete(Challenge).where(Challenge.email == email, Challenge.digest == value)
        )
        db.commit()
        if isinstance(exc, HTTPException):
            raise
        raise HTTPException(503, send_error(exc)) from None
    a.cookie(response, request, a.FLOW, flow, 300)
    response.delete_cookie(a.SETUP)
    return {"channel": channel, "expires_in": 300}


@router.post("/verify")
def verify(req: Proof, request: Request, response: Response, db=Depends(get_db)):
    email = req.email.lower().strip()
    t = now()
    clause = (
        Challenge.email == email,
        Challenge.sent > t - 300,
        Challenge.attempts < 5,
    )
    row = db.scalar(select(Challenge).where(*clause))
    bad = HTTPException(
        401, "Invalid or expired code. Request a new code after five failed attempts."
    )
    if not row:
        raise bad
    account = a.mongo().users.find_one({"email": email})
    flow = request.cookies.get(a.FLOW, "")
    expected = digest(
        email, req.code, req.purpose, flow, account["version"] if account else 0
    )
    if not flow or not hmac.compare_digest(row.digest, expected):
        db.execute(
            update(Challenge)
            .where(*clause, Challenge.digest == row.digest)
            .values(attempts=Challenge.attempts + 1)
        )
        db.commit()
        raise bad
    if not db.execute(
        delete(Challenge).where(*clause, Challenge.digest == row.digest)
    ).rowcount:
        raise bad
    db.commit()
    response.delete_cookie(a.FLOW)
    if req.purpose == "login":
        if not account:
            raise bad
        return signed_in(request, response, db, account, req.remember)
    if account and req.purpose == "signup":
        raise HTTPException(
            409, "This email is registered. Choose Log in or Set or reset password."
        )
    user = db.scalar(select(User).where(User.email == email))
    if req.purpose == "recover" and not account and not user:
        raise HTTPException(404, "No account found. Choose Sign up.")
    op = "reset" if account else "register"
    token = secrets.token_urlsafe(36)
    a.mongo().enrollment.insert_one(
        {
            "_id": a.fingerprint(token),
            "email": email,
            "action": op,
            "version": account["version"] if account else 0,
            "expires_at": a.utc() + timedelta(minutes=15),
        }
    )
    a.cookie(response, request, a.SETUP, token, 900)
    if op == "reset":
        return {"next": "reset"}
    prefs = db.get(Preferences, user.id) if user else None
    return {
        "next": "register",
        "legacy": bool(user),
        "handles": a.read_handles(db, user.id) if user else {},
        "roles": list(ROLES),
        "role": prefs.role if prefs else "",
        "interests": prefs.interests if prefs else list(DESIGNS),
        "terms_version": a.TERMS,
    }


def signed_in(request, response, db, account, remember):
    user = a.bind_workspace(db, account)
    raw, age = a.new_session(account, remember)
    old = request.cookies.get(a.SESSION)
    if old:
        a.mongo().sessions.delete_one({"_id": a.fingerprint(old)})
    a.cookie(response, request, a.SESSION, raw, age if remember else None)
    response.delete_cookie(a.SETUP)
    user.full_name = account["full_name"]
    user.github_url = account.get("github_url", "")
    return {"user": UserResponse.model_validate(user)}


def ticket(request, action, email, consume=False):
    key = a.fingerprint(request.cookies.get(a.SETUP, ""))
    collection = a.mongo().enrollment
    find = collection.find_one_and_delete if consume else collection.find_one
    doc = find(
        {
            "_id": key,
            "email": email.lower(),
            "action": action,
            "expires_at": {"$gt": a.utc()},
        }
    )
    if not doc:
        raise HTTPException(401, "Setup expired. Start again and verify your email.")
    return doc


@router.post("/register")
def register(
    req: Registration, request: Request, response: Response, db=Depends(get_db)
):
    email = ticket(request, "register", req.email)["email"]
    if not req.terms or req.terms_version != a.TERMS:
        raise HTTPException(422, "Read and accept the current terms to continue.")
    if (
        not req.full_name.strip()
        or req.role not in ROLES
        or not set(req.interests) <= DESIGNS.keys()
    ):
        raise HTTPException(422, "Enter your name and select a valid target role.")
    user = db.scalar(select(User).where(User.email == email))
    handles = a.read_handles(db, user.id) if user else {}
    for platform in a.PLATFORMS:
        handle = getattr(req, platform).strip()
        if handles.get(platform):
            continue
        if (
            not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]{0,49}", handle)
            or not re.search(r"[A-Za-z0-9]", handle)
            or ".." in handle
        ):
            raise HTTPException(
                422, f"Enter the {platform} username only, without a URL or spaces."
            )
        handles[platform] = handle
    base = re.sub(r"[^a-z0-9_]", "", email.split("@")[0])[:20] or "coder"
    if not user and db.scalar(select(User.id).where(User.username == base)):
        base += "_" + secrets.token_hex(4)
    when = a.utc()
    account = {
        "_id": user.id if user else "usr_" + secrets.token_hex(12),
        "email": email,
        "username": user.username if user else base,
        "full_name": req.full_name.strip(),
        "organization": req.organization.strip(),
        "stage": req.stage,
        "password_hash": strong_hash(req.password, email),
        "version": 1,
        "handles": handles,
        "github_url": req.github_url,
        "role": req.role,
        "interests": list(dict.fromkeys(req.interests)),
        "created_at": when,
        "terms": {"version": a.TERMS, "accepted_at": when},
        "gmail": {"allowed": req.gmail, "updated_at": when, "notice_version": a.TERMS},
        "onboarding_pending": True,
    }
    ticket(request, "register", req.email, True)
    try:
        a.mongo().users.insert_one(account)
    except DuplicateKeyError:
        raise HTTPException(
            409, "This account already exists. Choose Log in."
        ) from None
    return signed_in(request, response, db, account, req.remember)


@router.post("/reset")
def reset(req: PasswordSetup, request: Request, response: Response, db=Depends(get_db)):
    record = ticket(request, "reset", req.email)
    password = strong_hash(req.password, record["email"])
    ticket(request, "reset", req.email, True)
    account = a.mongo().users.find_one_and_update(
        {"email": record["email"], "version": record["version"]},
        {
            "$set": {"password_hash": password, "password_changed_at": a.utc()},
            "$inc": {"version": 1},
        },
        return_document=ReturnDocument.AFTER,
    )
    if not account:
        raise HTTPException(401, "Request a fresh password reset code.")
    a.mongo().sessions.delete_many(
        {"user_id": account["_id"], "version": {"$lt": account["version"]}}
    )
    return signed_in(request, response, db, account, req.remember)


@router.post("/logout")
def logout(request: Request, response: Response):
    session = request.cookies.get(a.SESSION)
    header = request.headers.get("authorization", "")
    if header.lower().startswith("bearer "):
        session = header[7:]
    if session:
        a.mongo().sessions.delete_one({"_id": a.fingerprint(session)})
    for key in (a.SESSION, a.FLOW, a.SETUP):
        response.delete_cookie(key)
    return {"signed_out": True}


from . import personal

router.add_api_route("/change-password", personal.change_password, methods=["POST"])
router.add_api_route("/delete-account", personal.erase_account, methods=["POST"])
router.add_api_route("/statistics", personal.statistics, methods=["GET"])
router.add_api_route("/statistics.pdf", personal.pdf_report, methods=["GET"])
router.add_api_route("/statistics.csv", personal.export, methods=["GET"])
