"""User-scoped preparation tables. Registered at application startup."""

import time
import uuid
from sqlalchemy import Column, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from app.db import Base


def uid():
    return uuid.uuid4().hex


def now():
    return int(time.time())


def owner(**kwargs):
    return Column(String, ForeignKey("users.id"), nullable=False, index=True, **kwargs)


class Challenge(Base):
    __tablename__ = "email_challenges"
    email = Column(String, primary_key=True)
    digest = Column(String, nullable=False)
    sent = Column(Integer, nullable=False)
    attempts = Column(Integer, default=0)
    address = Column(String, nullable=False)


class Preferences(Base):
    __tablename__ = "prep_preferences"
    user_id = owner(primary_key=True)
    role = Column(String, default="Software Engineer")
    interests = Column(JSON, default=lambda: ["LLD", "System Design"])
    mode = Column(String, default="roadmap")
    start = Column(String)
    duration = Column(Integer, default=14)
    selected = Column(String, default="auto")
    oauth_state = Column(String)
    oauth_exp = Column(Integer)
    refresh = Column(Text)
    scanned = Column(Integer, default=0)


class Event(Base):
    __tablename__ = "prep_events"
    __table_args__ = (UniqueConstraint("user_id", "source"),)
    id = Column(String, primary_key=True, default=uid)
    user_id = owner()
    source = Column(String)
    title = Column(String, nullable=False)
    kind = Column(String, nullable=False)
    role = Column(String, nullable=False)
    languages = Column(JSON, default=list)
    topics = Column(JSON, default=list)
    day = Column(String)
    added = Column(String, nullable=False)
    status = Column(String, default="review")


class Activity(Base):
    __tablename__ = "prep_activity"
    __table_args__ = (UniqueConstraint("user_id", "day", "kind", "item"),)
    id = Column(String, primary_key=True, default=uid)
    user_id = owner()
    day = Column(String, nullable=False)
    kind = Column(String, nullable=False)
    item = Column(String, nullable=False)
    score = Column(Integer, default=0)
    notes = Column(Text, default="")


class Session(Base):
    __tablename__ = "prep_sessions"
    id = Column(String, primary_key=True, default=uid)
    user_id = owner()
    kind = Column(String, nullable=False)
    role = Column(String, nullable=False)
    opened = Column(Integer, default=now)
    deadline = Column(Integer, nullable=False)
    questions = Column(JSON, nullable=False)
    responses = Column(JSON, default=list)
    strikes = Column(JSON, default=list)
    status = Column(String, default="live")
    revision = Column(Integer, default=1, nullable=False)
    __mapper_args__ = {"version_id_col": revision}


def prefs(db, user):
    p = db.get(Preferences, user.id)
    if p is None:
        p = Preferences(user_id=user.id)
        db.add(p)
        db.commit()
    return p


class RoundGuard(Base):
    """Small, additive table. No camera frames or biometric data are stored."""

    __tablename__ = "prep_round_guards"
    session_id = Column(String, ForeignKey("prep_sessions.id"), primary_key=True)
    last_check = Column(Integer, nullable=False)
    paused = Column(Integer, default=0, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    __mapper_args__ = {"version_id_col": version}


class PracticeProblem(Base):
    """Private exercises are separate from verified submission statistics."""

    __tablename__ = "prep_private_problems"
    id = Column(String, primary_key=True, default=uid)
    user_id = owner()
    created = Column(Integer, default=now)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    cases = Column(JSON, nullable=False)


class PracticeCase(Base):
    __tablename__ = "prep_saved_cases"
    id = Column(String, primary_key=True, default=uid)
    user_id = owner()
    problem = Column(String, nullable=False, index=True)
    stdin = Column(Text, nullable=False)
    expected = Column(Text, nullable=False)
    created = Column(Integer, default=now)
