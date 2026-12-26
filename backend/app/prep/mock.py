"""Server-owned timers, one-way questions, persisted strikes, and scored review."""

import random, re
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm.exc import StaleDataError
from app.db import get_db
from app.auth.dependencies import get_current_user
from .catalog import LESSONS, ROLES
from .rounds import build
from .hub import focus, target, activity
from .store import Session, RoundGuard, prefs, now

router = APIRouter(prefix="/api/prep/mock")
QUIZ = {
    "Hashing": (
        "IDs arrive in order 9, 2, 7, 9, 2. Which repeats first?",
        "9",
        "2",
        "7",
        "9 repeats at position four. A set detects it before inserting.",
    ),
    "Arrays": (
        "A length-10 array has how many complete windows of width 4?",
        "7",
        "6",
        "4",
        "Window starts range from index 0 through 6.",
    ),
    "Binary Search": (
        "In [−9, −3, −1, 0, 0, 2], what is the first non-negative index, starting at 0?",
        "3",
        "4",
        "2",
        "The lower bound is the first zero, at index 3.",
    ),
    "Stacks": (
        "Push 4, push 7, pop, push 2, pop. What remains on top?",
        "4",
        "7",
        "2",
        "The latest pushes, 7 and 2, were each undone.",
    ),
    "Queues": (
        "Enqueue A, enqueue B, remove once, enqueue C. What leaves next?",
        "B",
        "C",
        "A",
        "A has left. B is now the oldest entry.",
    ),
    "Graphs": (
        "A reaches B and C directly. B and C both reach D. What is the shortest hop count from A to D?",
        "2",
        "3",
        "1",
        "Both paths to D require two edges.",
    ),
    "Dynamic Programming": (
        "For non-adjacent rewards [5, 1, 1, 5], what is the best total?",
        "10",
        "11",
        "6",
        "Take the two ends. Both inner neighbours are excluded.",
    ),
    "Strings": (
        "How many maximal runs occur in aaabbaa?",
        "3",
        "2",
        "7",
        "The runs are aaa, bb and aa.",
    ),
    "Sorting": (
        "What is the smallest absolute pair gap in [8, 2, 20, 5]?",
        "3",
        "2",
        "12",
        "Sort to get gaps 3, 3 and 12.",
    ),
    "SQL": (
        "An order of 50 joins to four detail rows. What is SUM(order_total) on these rows?",
        "200",
        "50",
        "4",
        "The join repeats the original total four times.",
    ),
    "APIs": (
        "A payment timed out. What should a safe client retry reuse?",
        "The operation key",
        "A new order ID",
        "An expired credential",
        "A stable key lets the service recognize duplicate writes.",
    ),
    "UI State": (
        "A cancelled request resolves after a newer search. Which result belongs on screen?",
        "Newest query",
        "Last response received",
        "Both combined",
        "The query version determines which data is relevant.",
    ),
    "Statistics": (
        "The median of [1, 2, 3, 100] is what?",
        "2.5",
        "26.5",
        "3",
        "Sort, then average the middle pair.",
    ),
}
ROUNDS = {
    "Software Engineer": (
        "Two clients reserve the last seat simultaneously. Explain how your service prevents double booking.",
        [
            "transaction|atomic",
            "lock|unique|constraint",
            "retry|conflict",
            "test|concurren",
        ],
    ),
    "Backend Engineer": (
        "A payment endpoint times out after the database commit. Design a retry strategy that avoids double charges.",
        ["key|idempoten", "transaction|atomic", "store|database", "retry|replay"],
    ),
    "Frontend Engineer": (
        "Search suggestions flicker when typing quickly. Diagnose the race and explain loading and error states.",
        ["cancel|abort", "request|version", "loading", "error"],
    ),
    "Full Stack Engineer": (
        "A cart update succeeds on the server but the browser shows an older total. Trace the bug across both layers.",
        ["state|render", "request|api", "version|cache", "rollback|refresh|retry"],
    ),
    "Data Analyst": (
        "Revenue doubles after joining payments to orders. Walk me through your investigation and validation.",
        ["join", "group|aggregat", "duplicate|grain", "check|validat|reconcil"],
    ),
    "ML Engineer": (
        "Your validation score is high but recommendations fail in production. How would you investigate?",
        [
            "leak|split",
            "drift|distribution",
            "metric|precision|recall",
            "monitor|experiment",
        ],
    ),
    "Mobile Engineer": (
        "A commuter edits notes offline from two devices. Explain how you would synchronize changes.",
        ["local|storage", "sync|queue", "conflict|version", "retry|backoff"],
    ),
    "DevOps Engineer": (
        "Latency tripled after a release. Decide when to roll back and how you would isolate the cause.",
        ["metric|latency", "log|trace", "rollback|roll back", "alert|monitor"],
    ),
    "QA Engineer": (
        "Design a test plan for resetting a password with an expiring code. Which cases would you automate first?",
        ["expir", "invalid|wrong", "reuse|replay", "limit|attempt"],
    ),
}


def evaluate(question, answer):
    if "correct" in question:
        return (100 if answer == question["correct"] else 0), question[
            "correct"
        ] + ". " + question["why"]
    missing = [k for k in question["keys"] if not re.search(k, answer, re.I)]
    score = round(
        (1 - len(missing) / len(question["keys"]))
        * 100
        * min(1, len(answer.split()) / 25)
    )
    tips = {
        "Introduction": "State your personal decision, reasoning and measurable result.",
        "Follow-up": "Give the setup, failure, test and expected outcome.",
        "Collaboration": "Discuss trade-offs and a measurable test with your teammate.",
    }
    hint = (
        question.get("why")
        or tips.get(question["topic"])
        or "Consider " + ", ".join(k.split("|")[0] for k in question["keys"]) + "."
    )
    return score, hint


def present(s, guard=None):
    info = dict(
        id=s.id,
        kind=s.kind,
        role=s.role,
        status=s.status,
        strikes=s.strikes,
        index=len(s.responses),
        count=len(s.questions),
        seconds=max(0, s.deadline - now()),
    )
    if s.status == "live":
        if guard and guard.paused:
            return dict(**info, paused=True)
        q = s.questions[len(s.responses)]
        return dict(
            **info, prompt=q["prompt"], options=q.get("options"), topic=q["topic"]
        )
    rows = []
    for i, q in enumerate(s.questions):
        a = s.responses[i] if i < len(s.responses) else ""
        score, hint = evaluate(q, a)
        rows.append(dict(prompt=q["prompt"], answer=a, score=score, hint=hint))
    return dict(
        **info, score=round(sum(x["score"] for x in rows) / len(rows)), review=rows
    )


def persist(db, user, s, guard):
    try:
        result = present(s, guard)
        if s.status == "completed":
            activity(db, user, s.kind, s.kind, result["score"])
        db.commit()
        return result
    except StaleDataError:
        db.rollback()
        raise HTTPException(
            409, "This round changed in another tab. Reopen the session."
        )


# These are browser reports, not attestation. Server checks timing, pause
# state and strike count. A modified client can still misreport presence.
class Ready(BaseModel):
    face: Literal["single"]
    fullscreen: Literal[True]
    camera_match: Literal[True]
    audio: Literal[True]
    phone_clear: Literal[True]


def interrupt(s, guard, reason):
    if not guard.paused:
        s.strikes = [*s.strikes, reason]
        guard.paused = 1
        if len(s.strikes) >= 3:
            s.status = "terminated"


def check_guard(db, s):
    guard = db.get(RoundGuard, s.id)
    if not guard:
        # An unfinished session created before the upgrade.
        guard = RoundGuard(session_id=s.id, last_check=now(), paused=1)
        db.add(guard)
    elif now() - guard.last_check > 15:
        interrupt(s, guard, "Monitoring interrupted")
    return guard


class Start(Ready):
    kind: Literal["test", "interview"]
    topic: str = Field(default="", max_length=80)


@router.post("/start")
def begin(req: Start, user=Depends(get_current_user), db=Depends(get_db)):
    existing = db.query(Session).filter_by(user_id=user.id, status="live").first()
    if existing:
        if existing.deadline <= now():
            existing.status = "expired"
        else:
            # A fresh tab has no reference image. Do not let it replace
            # the enrolled student and keep the previous attempt.
            existing.status = "ended"
    p = prefs(db, user)
    event = target(db, user, p)
    role, topics, *_ = focus(db, user, p, event)
    if req.topic and req.topic not in LESSONS:
        raise HTTPException(422, "Select a known interview topic.")
    if event:
        topics = (event.topics or ROLES[role])[:7]
    elif req.topic:
        topics = [req.topic]
    else:
        topics = topics[:7]
    s = Session(
        user_id=user.id,
        role=role,
        kind=req.kind,
        deadline=now() + (1080 if req.kind == "test" else 1500),
        questions=build(req.kind, role, topics, QUIZ, ROUNDS),
    )
    db.add(s)
    db.flush()
    db.add(RoundGuard(session_id=s.id, last_check=now()))
    db.commit()
    return present(s)


class Action(BaseModel):
    action: Literal["answer", "strike", "end", "status", "resume", "check"]
    ready: Ready | None = None
    index: int = 0
    answer: str = Field(default="", max_length=5000)
    reason: Literal[
        "Fullscreen closed",
        "Tab or window changed",
        "Camera interrupted",
        "Clipboard used",
        "Page left",
        "Face not visible",
        "Multiple faces",
        "Face mismatch",
        "Phone visible",
        "Unexpected speech",
        "Microphone interrupted",
        "Camera frame stalled",
        "Face check unavailable",
        "Restricted shortcut",
        "Context menu used",
        "Monitoring interrupted",
    ] = "Page left"


@router.post("/{id}")
def update(id: str, req: Action, user=Depends(get_current_user), db=Depends(get_db)):
    s = db.query(Session).filter_by(id=id, user_id=user.id).first()
    if not s:
        raise HTTPException(404, "Session not found.")
    if s.status != "live":
        return present(s)
    if now() >= s.deadline:
        s.status = "expired"
        return persist(db, user, s, None)
    guard = check_guard(db, s)
    if s.status != "live":
        return persist(db, user, s, guard)
    if req.action == "end":
        s.status = "ended"
    elif req.action == "strike":
        interrupt(s, guard, req.reason)
    elif req.action in ("check", "answer", "resume"):
        if not req.ready:
            raise HTTPException(422, "A fresh camera and fullscreen check is required.")
        if guard.paused and req.action != "resume":
            return persist(db, user, s, guard)
        guard.paused = 0
        guard.last_check = now()
    if req.action == "answer":
        if req.index != len(s.responses):
            raise HTTPException(409, "Answer already locked.")
        q = s.questions[req.index]
        text = req.answer.strip()
        if not text or ("options" in q and text not in q["options"]):
            raise HTTPException(422, "Provide a valid answer.")
        s.responses = s.responses + [text]
        if s.kind == "interview" and req.index == 1:
            score, _ = evaluate(q, text)
            prompt = (
                "What breaks if traffic increases tenfold? Outline a test with an expected outcome."
                if score >= 50
                else "Walk through one failure in that scenario. What automated test would catch it, and what result do you expect?"
            )
            s.questions = [
                *s.questions[:2],
                dict(s.questions[2], prompt=prompt),
                *s.questions[3:],
            ]
        if len(s.responses) == len(s.questions):
            s.status = "completed"
    return persist(db, user, s, guard)
