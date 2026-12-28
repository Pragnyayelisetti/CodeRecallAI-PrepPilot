"""End-to-end service tests for reference selection and learner-only PDF exports."""

from datetime import date
from app.prep.catalog import BANK, LANGUAGES, EXERCISES
from app.prep.solutions import solution_for
from app.prep.report import analyse, build_report
from tests.test_accounts import browser, create
from tests.test_auth import setup_test_database


def test_bank_coverage():
    assert len(BANK) >= 18 and len(EXERCISES) >= 225
    assert len({x["title"] for x in EXERCISES.values()}) == len(EXERCISES)
    for key in EXERCISES:
        codes = [solution_for(key, lang) for lang in LANGUAGES]
        assert len(set(codes)) == len(LANGUAGES) and min(map(len, codes)) > 70
        assert max(map(len, codes)) < 24000
    assert len(EXERCISES["Backtracking|Reserved squares"]["cases"]) >= 6


def test_language_switch_and_submit(browser, monkeypatch):
    monkeypatch.delenv("RUNNER_IMAGE", raising=False)
    monkeypatch.delenv("JUDGE0_URL", raising=False)
    create(browser)
    for language in LANGUAGES:
        payload = {
            "code": "student attempt",
            "topic": "Hashing",
            "action": "review",
            "language": language,
        }
        response = browser.post("/api/prep/run", json=payload)
        assert response.status_code == 200, response.text
        data = response.json()
        assert data["reference_language"] == language
        assert data["reference"] == solution_for("Hashing", language)
    payload.update(action="submit", language="C++", local_outputs=["2", "3", "2", "0"]+["0"]*4)
    r = browser.post("/api/prep/run", json=payload).json()
    assert (
        not r["accepted"]
        and "#include" in r["reference"]
        and r["reference_language"] == "C++"
    )
    payload.update(language="unknown")
    assert browser.post("/api/prep/run", json=payload).status_code == 403


def test_private_download(browser):
    url = "/api/auth/statistics.pdf"
    assert browser.get(url).status_code in (401, 403)
    create(browser)
    r = browser.get(url)
    assert r.headers["content-type"] == "application/pdf"
    assert (
        "attachment" in r.headers["content-disposition"]
        and "no-store" in r.headers["cache-control"]
    )
    assert r.content.startswith(b"%PDF") and r.content.rstrip().endswith(b"%%EOF")
    assert b"coder@example.org" not in r.content
    assert browser.get("/api/auth/statistics.csv").status_code == 200


def test_analysis_streak_priority_and_low_data():
    day = date(2026, 12, 26)
    data = dict(submissions=[], platforms=[], rounds=[], topics=[], activity=[])
    a = analyse(data, "Software Engineer", day, [])
    assert len(a["plan"]) == 7 and a["weak"] == [] and a["total"] == 0
    data["topics"] = [
        dict(topic="Arrays", rate=0, total=1, accepted=0),
        dict(topic="Graphs", rate=25, total=4, accepted=1),
    ]
    data["submissions"] = [
        dict(
            language="Java",
            date="2026-12-26T02:00:00+00:00",
            platform="coderecall",
            difficulty="Medium",
            problem="Lowest fare",
            verdict="WRONG_ANSWER",
            grading="Runner or imported",
        )
    ]
    data["activity"] = [
        dict(kind="game", item="sudoku", score=score, day=d)
        for d, score in [("2026-12-26", 70), ("2026-12-25", 90)]
    ]
    data["rounds"] = [
        dict(
            kind="test",
            status=state,
            violations=1,
            score=score,
            answered=10,
            questions=12,
            date=str(day),
        )
        for state, score in [("completed", 80), ("expired", 10)]
    ]
    a = analyse(data, "Software Engineer", day, [])
    assert a["primary"] == "Graphs" and a["plan"][0][0] == "Retry Lowest fare"
    assert len(a["weak"]) == 1 and a["streak"] == 2 and a["games"]["sudoku"] == 90
    assert a["rounds"][0]["mean"] == 80 and a["rounds"][0]["flags"] == 2
    assert analyse(data, "Software Engineer", day, ["Trees"])["primary"] == "Trees"
    assert build_report(data, "A" * 130, "Software Engineer", day).startswith(b"%PDF")
    data["submissions"] = []
    assert build_report(data, "Student", "Software Engineer", day).startswith(b"%PDF")
