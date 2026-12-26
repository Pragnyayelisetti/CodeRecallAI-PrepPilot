"""Passwords are verified here only. The legacy SQLite password field is unused."""

import re
import secrets
import unicodedata
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import HTTPException
from .accounts import limit

hasher = PasswordHasher(time_cost=3, memory_cost=32768, parallelism=1)
DUMMY = hasher.hash(secrets.token_urlsafe(40))


def normalized(text):
    return unicodedata.normalize("NFC", text)


def strong_hash(secret, email):
    pwd = normalized(secret.get_secret_value())
    flat = re.sub(r"[^a-z0-9]", "", pwd.lower())
    local = email.split("@")[0].lower()
    simple = re.fullmatch(
        r"(?:password|passw0rd|qwerty|letmein|welcome|iloveyou|coderecall|admin|abcdef|changeme|1234567890)[0-9]*",
        flat,
    )
    repeated = re.fullmatch(r"(.{1,8})\1+", pwd, re.S)
    if (
        not 8 <= len(pwd) <= 128
        or not re.search("[A-Z]", pwd)
        or not re.search("[a-z]", pwd)
        or not re.search("[0-9]", pwd)
        or not any(unicodedata.category(c)[0] in {"P", "S"} for c in pwd)
        or repeated
        or simple
        or (len(local) >= 5 and local in pwd.lower())
        or flat
        in (
            "12345678901234567890",
            "abcdefghijklmnopqrstuvwxyz",
            "qwertyuiopasdfghjklzxcvbnm",
        )
    ):
        raise HTTPException(
            422,
            "Use 8–128 characters with uppercase, lowercase, a digit and a special character. Avoid common passwords, repeated patterns and your email name.",
        )
    return hasher.hash(pwd)


def check_login(account, password, email, ip):
    limit("login-ip:" + ip, 60)
    limit("login:" + email, 10)
    try:
        hasher.verify(
            account["password_hash"] if account else DUMMY,
            normalized(password.get_secret_value() if password else ""),
        )
        if account:
            return
    except (VerificationError, InvalidHashError):
        pass
    raise HTTPException(
        401,
        "Email or password is incorrect. If you used email codes before, choose Set or reset password.",
    )
