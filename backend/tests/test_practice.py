"""Upgrade, practice history and algorithm review regressions."""

from types import SimpleNamespace
from datetime import timedelta
from sqlalchemy import create_engine, text
from app.db import run_migrations
from app.prep.hub import plan, mastery
from app.prep.inbox import today, analyse
from app.prep.runner import review
from app.prep.catalog import BANK, EXERCISES, LESSONS, ROLES
from app.prep.rounds import build
from app.prep.mock import QUIZ, ROUNDS


def test_studio_upgrade_keeps_event():
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE prep_events (id TEXT PRIMARY KEY, title TEXT)"))
        conn.execute(
            text("INSERT INTO prep_events VALUES ('abc', 'Backend interview')")
        )
    run_migrations(engine)
    run_migrations(engine)
    with engine.connect() as conn:
        assert conn.execute(
            text("SELECT id, title, topics FROM prep_events")
        ).one() == ("abc", "Backend interview", None)


def test_tags_for_every_lab_topic_are_mapped():
    class Mock:
        def query(self, *a):
            return self

        def filter(self, *args):
            return self

        def filter_by(self, **kw):
            return self

        def all(self):
            return [([t], "Test", "ACCEPTED") for t in BANK]

    values, tagged, attempts = mastery(Mock(), SimpleNamespace(id="a"))
    assert {v["topic"] for v in values} == set(BANK)
    assert all(v["total"] == 1 and v["rate"] == 100 for v in values)
    assert tagged == attempts == len(BANK) == 18


def test_weaker_topics_take_priority_and_completed_work_is_visible():
    p = SimpleNamespace(start=str(today()), duration=9, mode="roadmap", interests=[])
    ts = ["Arrays", "Graphs", "Stacks", "Trees", "Queues", "Hashing"]
    key = BANK["Graphs"][0]
    rows, _ = plan(p, None, ts, ["Graphs"], [key], [key])
    codes = [row["tasks"][1]["item"] for row in rows]
    assert codes[0] == key and codes[1] != key
    assert sum(EXERCISES[k]["topic"] == "Graphs" for k in codes) >= 6


def test_invite_topics_and_strict_round_coverage():
    fields = analyse(
        "Backend technical interview. Focus on Graphs, SQL, DP and low-level design.",
        "Frontend Engineer",
    )
    assert set(fields["topics"]) == {"Graphs", "SQL", "Dynamic Programming", "LLD"}
    for kind in ("test", "interview"):
        rows = build(kind, fields["role"], fields["topics"], QUIZ, ROUNDS)
        assert {r["topic"] for r in rows} >= set(fields["topics"])
    for role in ROLES:
        for t in LESSONS:
            rows = build("interview", role, [t], QUIZ, ROUNDS)
            assert len({r["prompt"] for r in rows}) == 10 and all(
                r["topic"] == t for r in rows[3:]
            )


def test_loop_hint_is_advisory():
    assert review("for (let i of a){for(let j of a)print(j)}", "Arrays")[
        "possible_improvement"
    ]
    assert not review("let x=0; for (let y of a) x+=y;", "Arrays")[
        "possible_improvement"
    ]
    assert (
        "already sorted"
        not in review("print(0)", "Binary Search", "Binary Search|Two delivery vans")[
            "tip"
        ]
    )


def test_event_progress_does_not_restart_each_day():
    p = SimpleNamespace(mode="roadmap", interests=[])
    event = SimpleNamespace(
        added=str(today() - timedelta(days=1)),
        day=str(today() + timedelta(days=3)),
        topics=["Graphs", "SQL", "Trees"],
    )
    rows, last = plan(p, event, ["Graphs", "SQL", "Trees"], [])
    assert rows[0]["topic"] == "SQL" and rows[1]["topic"] == "Trees"
    assert last == str(today() + timedelta(days=2))
