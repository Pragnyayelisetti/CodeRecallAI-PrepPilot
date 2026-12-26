"""Check local settings without connecting to any remote service or printing secrets."""

import os
import re
from pathlib import Path
from collections import Counter
from cryptography.fernet import Fernet
from dotenv import load_dotenv, dotenv_values
from app.prep.mail_settings import mail_server, otp_mode

FIELDS = (
    "OTP_MODE",
    "SMTP_HOST",
    "SMTP_PORT",
    "SMTP_FROM",
    "SMTP_USER",
    "SMTP_PASSWORD",
    "GOOGLE_CLIENT_ID",
    "GOOGLE_CLIENT_SECRET",
    "GMAIL_ENCRYPTION_KEY",
    "GMAIL_REDIRECT_URI",
)
DEFAULT = "http://127.0.0.1:8000/"


def check(path):
    print("Offline check only. This does not send mail or sign in to Google.")
    if not path.is_file():
        print(
            "Fix: Rename backend/.env.txt to backend/.env."
            if path.with_name(".env.txt").is_file()
            else "Fix: Create backend/.env from backend/.env.example and edit the copy."
        )
        return 1
    errors = []
    try:
        source = path.read_text(encoding="utf-8")
        if source.startswith("\ufeff"):
            errors.append("Save backend/.env as UTF-8 without BOM.")
        names = Counter(
            re.findall(r"^[ \t]*(?:export[ \t]+)?([A-Z_]+)[ \t]*=", source, re.M)
        )
        values = dotenv_values(path)
        for key in FIELDS:
            if names[key] > 1:
                errors.append(f"Keep only one {key} entry in backend/.env.")
            if key in os.environ and key in values and os.environ[key] != values[key]:
                errors.append(
                    f"Terminal variable {key} overrides backend/.env. Check it and restart from the same terminal."
                )
        load_dotenv(path, override=False)
    except (OSError, ValueError, UnicodeError):
        print("Fix: Check that backend/.env is readable and saved as UTF-8.")
        return 1
    if otp_mode() != "smtp":
        errors.append(
            "Set OTP_MODE=smtp for email. Console mode prints the code in the backend terminal."
        )
    try:
        settings = mail_server()
        if (
            settings.host == "smtp.gmail.com"
            and settings.sender.lower() != settings.username.lower()
        ):
            print(
                "Check: SMTP_FROM should match SMTP_USER unless you use an authorized alias."
            )
        if otp_mode() == "smtp":
            print(
                "OTP: SMTP fields look complete. Only a real sign-in can confirm delivery."
            )
    except ValueError as exc:
        errors.append(str(exc))
    print("Connect Gmail is optional for OTP sign-in.")
    oauth = []
    if not os.getenv("GOOGLE_CLIENT_ID", "").endswith(".apps.googleusercontent.com"):
        oauth.append("Check GOOGLE_CLIENT_ID from the Google Web client.")
    if not os.getenv("GOOGLE_CLIENT_SECRET", "").strip():
        oauth.append("Set GOOGLE_CLIENT_SECRET to the active Google Web client secret.")
    try:
        Fernet(os.getenv("GMAIL_ENCRYPTION_KEY", "").encode())
    except (ValueError, TypeError):
        oauth.append(
            "Check GMAIL_ENCRYPTION_KEY. See README.md. Keep a working key unchanged."
        )
    if (os.getenv("GMAIL_REDIRECT_URI") or DEFAULT) != DEFAULT:
        print(
            "Check: Custom redirect URI. For the default launcher use "
            + DEFAULT
            + " in backend/.env and in Google Cloud."
        )
    if not oauth:
        print(
            "Gmail: OAuth fields present. Also check Gmail API, test users and Gmail read permission in Google Cloud."
        )
    for msg in errors:
        print("Fix:", msg)
    for msg in oauth:
        print("Connect Gmail:", msg)
    return int(bool(errors or oauth))


if __name__ == "__main__":
    raise SystemExit(check(Path(__file__).resolve().with_name(".env")))
