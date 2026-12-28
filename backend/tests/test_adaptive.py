"""Regression coverage for adaptive practice, stored code and private test cases."""

from types import SimpleNamespace
import json
from app.prep import adaptive, hub, tutor, runner
from app.prep.academy import COURSES, LESSONS, CHECKS
from app.prep.catalog import EXERCISES, LANGUAGES
from app.rag import study
from app.models.submission import SubmissionRecord
from tests.test_accounts import browser, create
from tests.test_auth import setup_test_database, TestingSessionLocal


def test_adaptive_and_revision(browser):
    create(browser)
    assert adaptive.estimate([]) == 0
    assert adaptive.estimate([("same", True, 2)] * 15) == 0
    assert adaptive.estimate([(i, True, 0) for i in range(4)]) == 1
    assert adaptive.estimate([(i, True, 1) for i in range(7)]) == 2
    initial = browser.get("/api/prep/home").json()
    assert len(initial["designs"]) == 144
    assert len(CHECKS) + len(LESSONS) == 520
    assert all(len(q["cases"]) >= 8 for q in EXERCISES.values())
    assert (
        sum(x.get("workshop", False) for c in COURSES.values() for x in c["units"])
        == 51
    )
    for topic in ("Arrays", "LLD", "Communication"):
        deck = browser.post(
            "/api/prep/revision", json=dict(topic=topic, level="Easy")
        ).json()
        assert len(deck) == 5
        for row in deck:
            check = browser.post(
                "/api/prep/revision-check",
                json=dict(key=row["key"], value="?", index=row.get("index")),
            ).json()
            assert check["explanation"] and not check["passed"]
    assert browser.post("/api/prep/game", json=dict(name="debug", score=91)).is_success
    assert browser.get("/api/prep/home").json()["adaptive"]["gameLevels"]["debug"] == 1


def test_example_history_and_saved_case(browser):
    create(browser)
    pid = browser.post(
        "/api/prep/my-problems",
        json=dict(
            title="Double delivery",
            description="Double a number.",
            cases=[dict(stdin="21", expected="42")],
        ),
    ).json()["id"]
    req = dict(topic=pid, language="JavaScript", action="submit", code="print(0)")
    assert not browser.post("/api/prep/run", json=req).json()["accepted"]
    req["code"] = "print(+readline()*2)"
    for _ in range(2):
        assert browser.post("/api/prep/run", json=req).json()["accepted"]
    info = browser.get("/api/prep/home").json()["adaptive"]
    assert info["attempts"] == 3 and info["solved"] == 1 and info["evidence"] == 0
    assert browser.post(
        "/api/prep/save-case", json=dict(topic=pid, stdin="9", expected="18")
    ).is_success
    suite = browser.post("/api/prep/cases", json=dict(topic=pid)).json()
    assert suite["total"] == 3 and suite["saved"][0]["expected"] == "18"
    assert browser.delete("/api/prep/cases/" + suite["saved"][0]["id"]).is_success
    matches = browser.post("/api/prep/find", json=dict(query="Double delivery")).json()[
        "items"
    ]
    assert len(matches) == 3
    with TestingSessionLocal() as db:
        uid = db.query(SubmissionRecord).first().user_id
        results, stats, _ = study.context(
            uid, db, "explain my double delivery submission", [], 5
        )
        assert stats["accepted"] == 2 and req["code"] in results[0]["excerpt"]
        assert any(r["failed_case"] for r in results)
        assert not adaptive.search_records(db, "unrelated", "Double delivery")
    assert (
        browser.post("/api/prep/source", json=dict(topic="wrong-user-id")).status_code
        == 404
    )


def test_relevant_source():
    with TestingSessionLocal() as db:
        for key, title, code in [
            (
                "1038",
                "Binary Search Tree To Greater Sum Tree",
                "int go(TreeNode* root) {return 0;}",
            ),
            ("7", "First position", "int mid=(lo+hi)/2;"),
        ]:
            db.add(
                SubmissionRecord(
                    id="find" + key,
                    user_id="test",
                    platform="github",
                    problem_id=key,
                    problem_title=title,
                    problem_url="/test",
                    submission_id=key,
                    language="cpp",
                    verdict="ACCEPTED",
                    tags=[],
                    submitted_at="2026-01-01",
                    code=code,
                    code_source="github",
                )
            )
        db.commit()
        hits = adaptive.search_records(db, "test", "How did I implement binary search?")
        assert [r["submission"] for r in hits] == ["7"]
        assert adaptive.search_records(db, "test", "1038")[0]["submission"] == "1038"


def test_runner_protocol(monkeypatch):
    monkeypatch.delenv("JUDGE0_URL", raising=False)
    monkeypatch.setenv("RUNNER_IMAGE", runner.FULL_RUNNER)
    assert (
        set(LANGUAGES)
        == set(runner.PROGRAMS) | {"JavaScript"}
        == set(runner.available())
    )

    def fake_run(args, **kwargs):
        assert "--network=none" in args and "--read-only" in args
        payload = json.loads(kwargs["input"])
        assert len(payload["inputs"]) == 2
        return SimpleNamespace(returncode=0, stdout=b'[{"stdout":"5"},{"stdout":"2"}]')

    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    for language in runner.PROGRAMS:
        assert runner.batch("demo", ["a", "b"], language)[1]["stdout"] == "2"


def test_opt_in_draft(browser, monkeypatch):
    create(browser)
    req = dict(
        title="Double",
        description="Double the number",
        language="Java",
        cases=[dict(stdin="2", expected="4")],
    )
    monkeypatch.setattr(hub, "provider", lambda: None)
    assert browser.post("/api/prep/example-draft", json=req).status_code == 503
    monkeypatch.setattr(hub, "provider", lambda: "test")

    def response(payload, prompt):
        assert set(json.loads(payload)) == {"title", "description", "cases"}
        return json.dumps(
            dict(
                language="Java",
                code="class Main {}",
                reasoning="Double input",
                complexity="O(1)",
            )
        )

    monkeypatch.setattr(
        tutor, "get_llm_service", lambda: SimpleNamespace(generate_response=response)
    )
    assert (
        browser.post("/api/prep/example-draft", json=req).json()["language"] == "Java"
    )


def test_imported_history_changes_recommendations():
    with TestingSessionLocal() as db:
        for i in range(8):
            db.add(
                SubmissionRecord(
                    id="skill" + str(i),
                    user_id="experienced",
                    platform="leetcode",
                    problem_id=str(200 + i),
                    problem_title="Array task " + str(i),
                    problem_url="/test",
                    submission_id="solved-" + str(i),
                    language="Java",
                    verdict="ACCEPTED",
                    tags=["Arrays"],
                    difficulty="Hard",
                    submitted_at="2026-12-18",
                    code="class Demo {}",
                )
            )
        db.commit()

        def plan(uid):
            return adaptive.plan_for(db, uid, hub.TAGS, ["Arrays"], [], set(), [])

        beginner, advanced = plan("new"), plan("experienced")
        assert beginner["level"] == "Easy" and advanced["level"] == "Hard"
        assert beginner["selected"][0] != advanced["selected"][0]
        assert advanced["perTopic"]["Arrays"]["count"] == 8
        assert all(
            k in advanced["order"]["Arrays"] for k in beginner["order"]["Arrays"]
        )
