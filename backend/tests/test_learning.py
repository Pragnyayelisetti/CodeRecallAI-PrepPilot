"""Regression coverage for lessons, chat context and both kinds of extra practice."""

from unittest.mock import Mock
from itertools import product
import pytest
import quickjs
from app.prep.academy import COURSES, CHECKS, chapters
from app.prep.catalog import EXERCISES, BANK, LANGUAGES
from app.prep.practice_sets import new_set, resolve
from app.prep.solutions import solution_for
from app.prep.store import PracticeProblem
from app.rag import service
from tests.test_accounts import browser, create
from tests.test_auth import setup_test_database, TestingSessionLocal


def test_theory():
    assert set(chapters) == set(COURSES) and len(chapters["Arrays"]) >= 10
    assert all(len(keys) >= 15 for keys in BANK.values())
    for subject, blocks in chapters.items():
        for unit, correct, why in blocks:
            assert unit["reading"] and unit["snippet"] and len(unit["lesson"]) > 85
            assert CHECKS[unit["key"]] == (correct, why) and "correct" not in unit


def test_all_practice_sets():
    for topic, level in product(BANK, ["Easy", "Medium", "Hard"]):
        for _ in range(3):
            t = new_set(topic, level)
            assert not {"cases", "frames", "code"}.intersection(t)
            base, spec = resolve(t["id"])
            assert len(spec["cases"]) == 6
            assert [t["sample"], t["expected"]] == spec["cases"][0]
            assert resolve(t["id"])[1] == spec
            assert all(
                0 <= i < len(t["sample"]) for f in spec["frames"] for i in f["at"]
            )
            assert int(spec["frames"][-1]["state"]) == t["expected"]
            assert EXERCISES[base]["algorithm"] == t["algorithm"]
            for arr, want in spec["cases"]:
                ctx = quickjs.Context()
                ctx.set_time_limit(1)
                ctx.set("input", str(len(arr)) + "\n" + " ".join(map(str, arr)))
                result = ctx.eval(
                    'let lines=input.split("\\n"), output;function readline(){return lines.shift()}function print(v){output=v}\n'
                    + solution_for(base, "JavaScript")
                    + "\noutput"
                )
                assert result == want
    for invalid in (
        "practice1-54-123456789012",
        "practice1-4-nan",
        "practice1-1-" + "1" * 30,
    ):
        with pytest.raises(KeyError):
            resolve(invalid)


def test_fresh_submit_and_review(browser, monkeypatch):
    monkeypatch.delenv("RUNNER_IMAGE", raising=False)
    monkeypatch.delenv("JUDGE0_URL", raising=False)
    root = "/api/prep/"
    req = {"topic": "Arrays", "level": "Hard"}
    assert browser.post(root + "fresh", json=req).status_code == 401
    create(browser)
    assert (
        browser.post(root + "fresh", json=dict(req, topic="unknown")).status_code == 404
    )
    t = browser.post(root + "fresh", json=req).json()
    base, spec = resolve(t["id"])
    for language in LANGUAGES:
        result = browser.post(
            root + "run",
            json=dict(code="draft", topic=t["id"], action="review", language=language),
        )
        assert result.status_code == 200
        assert result.json()["reference"] == solution_for(base, language)
    inputs = browser.post(
        root + "practice-inputs", json=dict(topic=t["id"], language="C++")
    ).json()
    assert len(inputs["inputs"]) == 6 and all(
        isinstance(x, str) for x in inputs["inputs"]
    )
    result = browser.post(
        root + "run",
        json=dict(
            topic=t["id"],
            action="submit",
            language="JavaScript",
            code=solution_for(base, "JavaScript"),
        ),
    ).json()
    assert result["accepted"] and result["passed"] == 6


def test_own_problems(browser):
    root = "/api/prep/"
    assert browser.get(root + "my-problems").status_code == 401
    create(browser)
    payload = dict(
        title="Square",
        description="Square the integer",
        cases=[dict(stdin="7", expected="49"), dict(stdin="-3", expected="9")],
    )
    t = browser.post(root + "my-problems", json=payload).json()
    record = browser.get(root + "my-problems").json()
    assert record["items"] == [t]
    with TestingSessionLocal() as db:
        db.add(
            PracticeProblem(
                id="foreign",
                user_id="another",
                title="Private",
                description="Other",
                cases=payload["cases"],
            )
        )
        db.commit()
    assert browser.get(root + "my-problems").json() == record
    assert browser.delete(root + "my-problems/own-foreign").status_code == 404
    req = dict(action="submit", language="JavaScript", topic=t["id"], code="print(49)")
    assert (
        browser.post(root + "run", json=dict(req, topic="own-foreign")).status_code
        == 404
    )
    wrong = browser.post(root + "run", json=req).json()
    assert wrong["failed"] == 2
    req["code"] = "let x=Number(readline()); print(x*x)"
    done = browser.post(root + "run", json=req).json()
    assert done["accepted"] and done["passed"] == 2 and "reference" not in done
    assert browser.delete(root + "my-problems/" + t["id"]).status_code == 200
    assert browser.post(root + "run", json=req).status_code == 404
    assert not browser.get(root + "my-problems").json()["items"]


def test_follow_up(browser, monkeypatch):
    create(browser)
    retrieve = Mock(
        return_value=[
            {
                "submission_id": "s1",
                "problem_title": "Intervals",
                "platform": "coderecall",
                "language": "Python",
            }
        ]
    )
    model = Mock(provider="fake", model="fixture", api_key="fixture")
    model.generate_response.return_value = "Test response"
    monkeypatch.setattr(service, "get_hybrid_retrieved_submissions", retrieve)
    monkeypatch.setattr(service, "get_llm_service", lambda: model)
    monkeypatch.setattr(service, "build_user_analytics_context", lambda **kw: {})
    request = {"query": "Explain that again", "previous": "My greedy approach"}
    route = "/api/rag/query"
    result = browser.post(route, json=request)
    assert result.status_code == 200, result.text
    assert result.json()["query"] == request["query"]
    assert request["previous"] in retrieve.call_args.kwargs["query"]
    assert (
        request["previous"] in model.generate_response.call_args.kwargs["user_prompt"]
    )
    assert (
        browser.post(route, json=dict(request, previous="a" * 1601)).status_code == 422
    )
