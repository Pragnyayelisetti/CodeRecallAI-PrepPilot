"""MongoDB is the account and session store. SQL keeps the existing practice history."""

import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from fastapi import HTTPException
from pymongo import MongoClient, ReturnDocument
from pymongo.errors import PyMongoError
from app.models.profile import PlatformProfile
from app.models.user import User
from app.prep.store import Preferences

SESSION = "cr_session"
SETUP = "cr_setup"
FLOW = "cr_flow"
TERMS = "2026-12-v2"
PLATFORMS = ("leetcode", "codechef", "codeforces")
MONGO_HINT = "Cannot connect to MongoDB. Start MongoDB or check MONGODB_URI and MONGODB_DB in backend/.env, then restart."


def utc():
    return datetime.now(timezone.utc)


def fingerprint(value):
    return hashlib.sha256(value.encode()).hexdigest()


def initialize(store):
    store.users.create_index("email", unique=True)
    store.sessions.create_index("user_id")
    for c in (store.sessions, store.enrollment, store.limits):
        c.create_index("expires_at", expireAfterSeconds=0)
    return store


@lru_cache(maxsize=1)
def mongo():
    try:
        uri = os.getenv("MONGODB_URI") or "mongodb://127.0.0.1:27017"
        client = MongoClient(
            uri,
            tz_aware=True,
            serverSelectionTimeoutMS=4000,
            connectTimeoutMS=4000,
            socketTimeoutMS=10000,
        )
        return initialize(client[os.getenv("MONGODB_DB") or "coderecall"])
    except (ValueError, TypeError, PyMongoError):
        raise HTTPException(503, MONGO_HINT) from None


def limit(key, maximum, seconds=600):
    # Fixed windows expire automatically. A fresh window is independent of TTL cleanup.
    t = utc()
    tag = fingerprint(key) + "-" + str(int(t.timestamp()) // seconds)
    row = mongo().limits.find_one_and_update(
        {"_id": tag},
        {
            "$inc": {"tries": 1},
            "$setOnInsert": {"expires_at": t + timedelta(seconds=seconds * 2)},
        },
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )
    if row["tries"] > maximum:
        raise HTTPException(
            429, "Too many attempts. Please wait a few minutes and try again."
        )


def cookie(response, request, key, value, age):
    response.set_cookie(
        key,
        value,
        max_age=age,
        httponly=True,
        secure=request.url.scheme == "https"
        or request.url.hostname not in {"127.0.0.1", "localhost", "::1", "testserver"},
        samesite="lax",
        path="/",
    )


def new_session(account, remember):
    seconds = 30 * 86400 if remember else 12 * 3600
    raw = secrets.token_urlsafe(36)
    mongo().sessions.insert_one(
        {
            "_id": fingerprint(raw),
            "user_id": account["_id"],
            "version": account["version"],
            "expires_at": utc() + timedelta(seconds=seconds),
        }
    )
    return raw, seconds


def authenticate(raw):
    if raw and len(raw) <= 128:
        row = mongo().sessions.find_one(
            {"_id": fingerprint(raw), "expires_at": {"$gt": utc()}}
        )
        if row:
            account = mongo().users.find_one(
                {"_id": row["user_id"], "version": row["version"]}, {"password_hash": 0}
            )
            if account:
                return account
    raise HTTPException(401, "Sign in again to continue.")


def read_handles(db, user_id):
    return {
        p.platform: p.handle
        for p in db.query(PlatformProfile).filter_by(user_id=user_id)
        if p.platform in PLATFORMS
    }


def bind_workspace(db, account):
    # Only restore missing rows. Never replace a different user's local history.
    uid = account["_id"]
    user = db.get(User, uid)
    if not user:
        if db.query(User).filter_by(email=account["email"]).first():
            raise HTTPException(
                409,
                "The existing workspace uses a different account ID. Check the configured databases.",
            )
        user = User(
            id=uid,
            email=account["email"],
            username=account["username"],
            hashed_password="!managed-by-mongodb",
        )
        if db.query(User).filter_by(username=user.username).first():
            user.username = user.username[:19] + "_" + secrets.token_hex(4)
        db.add(user)
        db.flush()
    if user.email.lower() != account["email"]:
        raise HTTPException(409, "Account and workspace do not match.")
    p = db.get(Preferences, uid)
    # onboarding_pending allows a retry if the process stopped between the two stores.
    if not p or account.get("onboarding_pending"):
        if not p:
            p = Preferences(user_id=uid)
            db.add(p)
        p.role = account["role"]
        p.interests = account["interests"]
    handles = read_handles(db, uid)
    for platform, handle in account.get("handles", {}).items():
        if platform in PLATFORMS and handle and platform not in handles:
            db.add(PlatformProfile(user_id=uid, platform=platform, handle=handle))
    db.commit()
    if account.get("onboarding_pending"):
        mongo().users.update_one({"_id": uid}, {"$unset": {"onboarding_pending": ""}})
    sync_workspace(db, user)
    return user


def sync_workspace(db, user):
    p = db.get(Preferences, user.id)
    values = {"handles": read_handles(db, user.id)}
    if p:
        values.update(role=p.role, interests=p.interests)
    mongo().users.update_one({"_id": user.id}, {"$set": values})


def consent(user, allow):
    choice = {"allowed": allow, "updated_at": utc(), "notice_version": TERMS}
    result = mongo().users.update_one({"_id": user.id}, {"$set": {"gmail": choice}})
    if not result.matched_count:
        raise HTTPException(401, "Sign in again.")
    user.gmail_allowed = allow


def require_consent(user):
    if not getattr(user, "gmail_allowed", False):
        raise HTTPException(
            403,
            "Choose whether CodeRecall can read recruiting emails before connecting Gmail.",
        )
