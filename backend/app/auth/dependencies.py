from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.user import User
from . import accounts


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    # Non-browser API clients may also send their opaque session ID as a bearer.
    header = request.headers.get("authorization", "")
    token = (
        header[7:]
        if header.lower().startswith("bearer ")
        else request.cookies.get(accounts.SESSION)
    )
    identity = accounts.authenticate(token)
    user = db.get(User, identity["_id"])
    if not user or user.email.lower() != identity["email"]:
        raise HTTPException(401, "Please sign in to open this workspace.")
    user.full_name = identity.get("full_name", user.username)
    user.github_url = identity.get("github_url", "")
    user.gmail_allowed = identity.get("gmail", {}).get("allowed", False)
    return user
