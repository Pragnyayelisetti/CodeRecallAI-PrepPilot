"""Account actions and per-user progress. Never export solutions, tokens or mail."""

from collections import defaultdict, Counter
from datetime import datetime, timezone
from pathlib import Path
import csv, io, re, shutil
from typing import Literal
from fastapi import Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field, SecretStr
from app.auth import accounts as a
from app.auth.dependencies import get_current_user
from app.auth.passwords import check_login, strong_hash, normalized
from app.config import USERS_DATA_DIR, CHROMA_PERSIST_DIR
from app.db import get_db
from app.models.user import User
from app.models.submission import SubmissionRecord as Submission
from app.models.profile import PlatformProfile
from app.models.source_code import SubmissionSourceCode
from .store import (
    PracticeProblem,
    Preferences,
    Activity,
    Session,
    Event,
    Challenge,
    RoundGuard,
    now,
)


class Current(BaseModel):
    current: SecretStr = Field(min_length=1, max_length=128)


class Change(Current):
    password: SecretStr = Field(max_length=128)


class Erase(Current):
    confirmation: Literal["DELETE"]


def recheck(req, request, user):
    row = a.mongo().users.find_one({"_id": user.id})
    check_login(row, req.current, user.email, request.client.host)
    return {"_id": user.id, "version": row["version"]}


def expire(user, response):
    m = a.mongo()
    m.sessions.delete_many({"user_id": user.id})
    m.enrollment.delete_many({"email": user.email})
    for key in (a.SESSION, a.SETUP, a.FLOW):
        response.delete_cookie(key)


def change_password(
    req: Change,
    request: Request,
    response: Response,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    key = recheck(req, request, user)
    if normalized(req.password.get_secret_value()) == normalized(
        req.current.get_secret_value()
    ):
        raise HTTPException(422, "Choose a different password.")
    update = {
        "$inc": {"version": 1},
        "$set": {
            "password_hash": strong_hash(req.password, user.email),
            "password_changed_at": a.utc(),
        },
    }
    if not a.mongo().users.update_one(key, update).matched_count:
        raise HTTPException(409, "Your session changed. Please log in again.")
    expire(user, response)
    db.query(Challenge).filter_by(email=user.email).delete()
    db.commit()
    return {"changed": True}


def erase_account(
    req: Erase,
    request: Request,
    response: Response,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    from .inbox import disconnect
    from .store import PracticeCase

    key = recheck(req, request, user)
    uid = user.id
    folder = Path(USERS_DATA_DIR) / uid
    if (
        not re.fullmatch(r"[a-zA-Z0-9_-]+", uid)
        or folder.is_symlink()
        or folder.resolve().parent != Path(USERS_DATA_DIR).resolve()
    ):
        raise HTTPException(409, "Cannot safely locate your practice files.")
    if (Path(CHROMA_PERSIST_DIR) / "chroma.sqlite3").exists():
        from app.vectorstore.chroma_client import get_chroma_store

        store = get_chroma_store()
        try:
            store.delete_user_vectors(uid)
            if store._collection.get(where={"user_id": uid}, limit=1, include=[])[
                "ids"
            ]:
                raise ValueError()
        except Exception:
            raise HTTPException(
                503, "Could not clear your search index. Check ChromaDB and retry."
            ) from None
    revoked = True
    pref = db.get(Preferences, uid)
    if pref and pref.refresh:
        revoked = disconnect(user, db)["revoked"]
    if folder.exists():
        shutil.rmtree(folder)
    if not a.mongo().users.find_one(key):
        raise HTTPException(409, "Your session changed. Please log in again.")
    expire(user, response)
    db.query(RoundGuard).filter(
        RoundGuard.session_id.in_(db.query(Session.id).filter_by(user_id=uid))
    ).delete(synchronize_session=False)
    for table in (
        PracticeCase,
        PracticeProblem,
        SubmissionSourceCode,
        Submission,
        PlatformProfile,
        Session,
        Activity,
        Event,
        Preferences,
    ):
        db.query(table).filter_by(user_id=uid).delete(synchronize_session=False)
    db.query(Challenge).filter_by(email=user.email).delete()
    db.query(User).filter_by(id=uid).delete(synchronize_session=False)
    db.commit()
    if not a.mongo().users.delete_one(key).deleted_count:
        raise HTTPException(409, "Account changed during cleanup. Sign in and retry.")
    return {"deleted": True, "revoked": revoked}


def progress(user, db):
    from .mock import evaluate
    from .hub import mastery

    platforms = defaultdict(lambda: {"attempts": 0, "accepted": 0, "solved": set()})
    languages = Counter()
    problems = []
    for sub in (
        db.query(Submission)
        .filter_by(user_id=user.id)
        .order_by(Submission.submitted_at.desc())
    ):
        p = platforms[sub.platform]
        p["attempts"] += 1
        languages[sub.language] += 1
        if sub.verdict in ("ACCEPTED", "OK", "AC"):
            p["accepted"] += 1
            p["solved"].add(sub.problem_id)
        problems.append(
            dict(
                platform=sub.platform,
                problem=sub.problem_title,
                language=sub.language,
                date=sub.submitted_at,
                verdict=sub.verdict,
                grading="Personal examples"
                if sub.code_source == "example_practice"
                else "Browser practice"
                if sub.code_source == "local_practice"
                else "Runner or imported",
                difficulty=sub.difficulty,
            )
        )
    for name in ["coderecall", "leetcode", "codeforces", "codechef"]:
        platforms[name]
    coding = [
        dict(
            platform=name,
            attempts=p["attempts"],
            accepted=p["accepted"],
            solved=len(p["solved"]),
            rate=round(100 * p["accepted"] / max(1, p["attempts"])),
        )
        for name, p in platforms.items()
    ]
    rounds = []
    for s in (
        db.query(Session).filter_by(user_id=user.id).order_by(Session.opened.desc())
    ):
        status = "expired" if s.status == "live" and now() >= s.deadline else s.status
        n = len(s.questions)
        total = sum(evaluate(q, r)[0] for q, r in zip(s.questions, s.responses))
        rounds.append(
            dict(
                kind=s.kind,
                date=datetime.fromtimestamp(s.opened, timezone.utc).isoformat(),
                role=s.role,
                status=status,
                score=round(total / max(1, n)),
                answered=len(s.responses),
                questions=n,
                violations=len(s.strikes),
                reasons=" | ".join(s.strikes),
                topics=", ".join(dict.fromkeys(q["topic"] for q in s.questions)),
            )
        )
    activity = [
        dict(day=a.day, kind=a.kind, item=a.item, score=a.score)
        for a in db.query(Activity)
        .filter_by(user_id=user.id)
        .order_by(Activity.day.desc())
    ]
    return dict(
        platforms=coding,
        rounds=rounds,
        topics=mastery(db, user)[0],
        languages=[dict(language=k, count=v) for k, v in languages.most_common()],
        activity=activity,
        submissions=problems,
    )


def statistics(user=Depends(get_current_user), db=Depends(get_db)):
    data = progress(user, db)
    return {
        k: data[k] for k in ("platforms", "rounds", "topics", "languages", "activity")
    }


def export(user=Depends(get_current_user), db=Depends(get_db)):
    data = progress(user, db)
    out = io.StringIO(newline="")
    writer = csv.writer(out, quoting=csv.QUOTE_ALL)

    def safe(val):
        s = str(val if val is not None else "")
        return (
            "'" + s
            if s.startswith(("\r", "\n", "\t"))
            or s.lstrip().startswith(("=", "+", "-", "@", "＝", "＋", "－", "＠"))
            else s
        )

    fields = list(
        dict.fromkeys(key for rows in data.values() for row in rows for key in row)
    )
    writer.writerow(["section", *fields])
    for name, rows in data.items():
        for row in rows:
            writer.writerow([name, *[safe(row.get(key)) for key in fields]])
    return Response(
        content="\ufeff" + out.getvalue(),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=CodeRecall-progress.csv",
            "Cache-Control": "no-store",
        },
    )


def pdf_report(user=Depends(get_current_user), db=Depends(get_db)):
    from .report import build_report
    from .hub import target
    from .store import prefs
    from .inbox import today

    pref = prefs(db, user)
    invitation = target(db, user, pref)
    role = invitation.role if invitation else pref.role
    report = build_report(
        progress(user, db),
        getattr(user, "full_name", None) or user.username,
        role,
        today(),
        (invitation.topics or []) if invitation else [],
    )
    return Response(
        content=report,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="CodeRecall-Progress-Report.pdf"',
            "Cache-Control": "private, no-store",
        },
    )
