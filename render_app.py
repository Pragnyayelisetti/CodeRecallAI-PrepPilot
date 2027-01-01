"""Render entry point for CodeRecall. The regular local launcher stays unchanged."""

import logging
import os
import time
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlsplit

import httpx
from fastapi import HTTPException
from fastapi.responses import JSONResponse

log = logging.getLogger("uvicorn.error")
BREVO_ENDPOINT = "https://api.brevo.com/v3/smtp/email"


def required(name):
    value = os.environ.get(name, "").strip()
    if not value or any(ch in value for ch in "\r\n"):
        raise RuntimeError(f"Check {name} in the Render environment settings.")
    return value


def configure_environment():
    # The Neon dashboard supplies a standard PostgreSQL URL. Keep TLS options.
    url = required("DATABASE_URL")
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    if not url.startswith("postgresql+psycopg://"):
        raise RuntimeError(
            "Paste the full PostgreSQL connection string in DATABASE_URL."
        )
    params = parse_qs(urlsplit(url).query, keep_blank_values=True)
    if params.get("sslmode", ["require"])[-1] not in {
        "require",
        "verify-ca",
        "verify-full",
    }:
        raise RuntimeError("Use Neon's TLS-enabled connection string.")
    if "sslmode" not in params:
        url += ("&" if "?" in url else "?") + "sslmode=require"
    os.environ["DATABASE_URL"] = url
    mongo = required("MONGODB_URI")
    if not mongo.startswith("mongodb+srv://") or "<" in mongo or ">" in mongo:
        raise RuntimeError(
            "Paste the Atlas SRV URI with its database password in MONGODB_URI."
        )
    os.environ["MONGODB_URI"] = mongo
    required("MONGODB_DB")
    required("BREVO_API_KEY")
    if "@" not in required("OTP_FROM_EMAIL"):
        raise RuntimeError("Use a verified sender address in OTP_FROM_EMAIL.")
    if len(required("SECRET_KEY")) < 32:
        raise RuntimeError(
            "Use a persistent Render-generated SECRET_KEY of at least 32 characters."
        )


def deliver_email(email, code, local=False):
    """Replace the email transport only. The existing OTP checks remain in charge."""
    payload = {
        "sender": {"name": "CodeRecall", "email": required("OTP_FROM_EMAIL")},
        "to": [{"email": email}],
        "subject": "Your CodeRecall verification code",
        "textContent": (
            f"Your CodeRecall verification code is {code}. It expires in 5 minutes. "
            "Do not share this code. If you did not request it, ignore this email."
        ),
    }
    failure = "The email service could not send the code. Please try again later."
    try:
        response = httpx.post(
            BREVO_ENDPOINT,
            headers={
                "api-key": required("BREVO_API_KEY"),
                "accept": "application/json",
            },
            json=payload,
            timeout=12.0,
            follow_redirects=False,
        )
    except httpx.HTTPError:
        log.warning("Brevo delivery could not connect. Check provider availability.")
        raise HTTPException(503, failure) from None
    if response.status_code != 201:
        # Do not log addresses, codes, provider payloads or credentials.
        log.warning(
            "Brevo rejected the email request (HTTP %s). Check key, sender, permissions and quota.",
            response.status_code,
        )
        raise HTTPException(503, failure)
    return "email"


class RenderHTTPS:
    """Set the public scheme only for this service's assigned Render hostname."""

    def __init__(self, app, hostname):
        self.app = app
        self.hostname = hostname.lower().encode("ascii")

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            host = dict(scope["headers"]).get(b"host", b"").lower()
            if host in (self.hostname, self.hostname + b":443"):
                scope = {**scope, "scheme": "https"}
        await self.app(scope, receive, send)


def create_app():
    configure_environment()
    public_host = required("RENDER_EXTERNAL_HOSTNAME")
    if not (Path(__file__).resolve().parent / "frontend/dist/index.html").is_file():
        raise RuntimeError(
            "The React build is missing. Verify the build command in render.yaml."
        )

    # Configure the pool before CodeRecall imports the session factory.
    from sqlalchemy import create_engine, text
    from app import db

    db.engine.dispose()
    db.engine = create_engine(
        os.environ["DATABASE_URL"],
        pool_pre_ping=True,
        pool_size=3,
        max_overflow=2,
        connect_args={"connect_timeout": 12},
        hide_parameters=True,
    )
    db.SessionLocal.configure(bind=db.engine)
    from app.main import app
    from app.auth import accounts
    from app.prep import otp, onlinecompiler

    otp.deliver = deliver_email
    app.add_middleware(RenderHTTPS, hostname=public_host)

    # Only the operator opens this URL. Render's periodic /health checks stay cheap.
    lock = Lock()
    last = {}

    @app.get("/setup-check", include_in_schema=False)
    def setup_check():
        with lock:
            if time.monotonic() >= last.get("expires", 0):
                states = {}
                try:
                    with db.engine.connect() as conn:
                        conn.execute(text("SELECT 1"))
                    states["postgres"] = "ok"
                except Exception:
                    states["postgres"] = "check connection"
                try:
                    accounts.mongo().command("ping")
                    states["mongodb"] = "ok"
                except Exception:
                    states["mongodb"] = "check connection"
                last.update(states=states, expires=time.monotonic() + 15)
            status = 200 if all(v == "ok" for v in last["states"].values()) else 503
            report = dict(
                last["states"],
                compiler="key configured"
                if onlinecompiler.configured()
                else "missing ONLINECOMPILER_API_KEY",
            )
            return JSONResponse(
                report, status_code=status, headers={"Cache-Control": "no-store"}
            )

    return app
