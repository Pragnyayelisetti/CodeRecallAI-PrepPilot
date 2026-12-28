from app.prep.academy import CHECKS, COURSES
from app.prep.catalog import EXERCISES, BANK, LESSONS
from tests.test_accounts import create, browser
from tests.test_auth import setup_test_database


def test_curriculum():
    assert len(COURSES) >= 32 and len(CHECKS) + len(LESSONS) >= 326
    assert all(len(keys) >= 12 for keys in BANK.values())
    ids = set()
    for topic, track in COURSES.items():
        assert len(track["units"]) >= 5
        for unit in track["units"]:
            right, why = CHECKS[unit["key"]]
            assert right and why and unit["lesson"] and unit["apply"]
            if "task" in unit:
                ids.add(unit["task"])
                q = EXERCISES[unit["task"]]
                assert any(str(r) == right for arr, r in q["cases"][1:])
                assert len(q["cases"]) >= 4 and len(set(x[1] for x in q["cases"])) >= 2
            else:
                assert len(set(unit["options"])) == 3 and right in unit["options"]
    assert ids == set(EXERCISES)


def test_course_and_activity(browser):
    create(browser)
    root = "/api/prep/"
    get = lambda: browser.get(root + "academy").json()
    subject = "Quantitative Aptitude"
    key = get()["courses"][subject]["units"][2]["key"]
    assert not browser.post(
        root + "unit", json={"key": key, "value": "No change"}
    ).json()["passed"]
    assert key not in get()["passed"]
    for _ in range(2):
        assert browser.post(
            root + "unit", json={"key": key, "value": "1% decrease"}
        ).json()["passed"]
    assert get()["passed"] == [key]
    assert (
        browser.post(
            root + "course-project", json={"key": subject, "value": "short"}
        ).status_code
        == 422
    )
    note = "I changed the base and computed the effect of two consecutive discounts using a second example."
    assert (
        browser.post(
            root + "course-project", json={"key": subject, "value": note}
        ).status_code
        == 200
    )
    assert get()["projects"][subject] == note
    for k in ["sudoku", "nim", "pitch", "listen", "brief"]:
        assert (
            browser.post(root + "game", json=dict(name=k, score=90)).status_code == 200
        )
        assert browser.get(root + "home").json()["bests"][k] == 90

    report = browser.get("/api/auth/statistics").json()
    assert {a["kind"] for a in report["activity"]} >= {"unit", "project", "game"}
    assert {a["item"] for a in report["activity"] if a["kind"] == "game"} >= {
        "sudoku", "nim", "pitch", "listen", "brief"
    }


def test_local_grading(browser, monkeypatch):
    for k in ("RUNNER_IMAGE", "JUDGE0_URL"):
        monkeypatch.delenv(k, raising=False)
    create(browser)
    r = "/api/prep/"
    j = {"language": "C++", "topic": "Hashing"}
    assert "C++" in browser.get(r + "home").json()["localCompiler"]
    example = browser.post(r + "practice-inputs", json=j).json()
    assert len(example["inputs"]) == 8
    j.update(action="submit", code="int main(){}", local_outputs=["2"])
    assert browser.post(r + "run", json=j).status_code == 422
    j.update(local_outputs=["2", "3", "4", "5"]+["0"]*4)
    d = browser.post(r + "run", json=j).json()
    assert d["practice_only"] and d["failed"] == 2 and not d["accepted"]
    j.update(local_outputs=[str(k) for a, k in EXERCISES["Hashing"]["cases"]])
    assert browser.post(r + "run", json=j).json()["accepted"]
    j.update(language="JavaScript")
    assert browser.post(r + "run", json=j).status_code == 422
    monkeypatch.setenv("RUNNER_IMAGE", "external")
    j.update(language="C++")
    assert browser.post(r + "run", json=j).status_code == 422
