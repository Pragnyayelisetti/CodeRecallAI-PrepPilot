"""Contract checks for the free runner. No credentials or real compiler requests."""

import json
from unittest.mock import Mock
import httpx
import pytest
from fastapi import HTTPException
from app.prep import runner, onlinecompiler as cloud, check_compilers
from app.prep.solutions import solution_for
from app.prep.catalog import LANGUAGES
from app.models.submission import SubmissionRecord
from tests.test_accounts import browser, create
from tests.test_auth import TestingSessionLocal, setup_test_database
from setup_free_compiler import save_key

KEY = "fake-server-only-value"
ROOT = "/api/prep/"


def install(monkeypatch, respond):
    monkeypatch.setenv("ONLINECOMPILER_API_KEY", KEY)
    monkeypatch.setenv("JUDGE0_URL", "https://do-not-use.example/")
    monkeypatch.setenv("RUNNER_IMAGE", runner.FULL_RUNNER)
    monkeypatch.setattr(
        runner, "judge", Mock(side_effect=AssertionError("Paid fallback"))
    )
    monkeypatch.setattr(
        runner, "docker", Mock(side_effect=AssertionError("Docker fallback"))
    )
    monkeypatch.setattr(
        runner, "javascript", Mock(side_effect=AssertionError("Unexpected local JS"))
    )

    def send(self, req, *a, **kw):
        assert req.url.host == "api.onlinecompiler.io"
        assert req.url.scheme == "https"
        assert req.headers["Authorization"] == KEY
        assert KEY not in str(req.url) and KEY.encode() not in req.content
        return respond(req)

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", send)
    cloud._window.clear()


def result(out, **fields):
    return {
        **dict(output=out, error="", exit_code=0, signal=None, truncated=False),
        **fields,
    }


def test_sample_all_14(monkeypatch, capsys):
    ids = []

    def reply(req):
        if req.url.path == "/api/usage/":
            return httpx.Response(
                200, json={"remaining": 49001, "monthly_limit": 50000}
            )
        assert req.url.path == "/api/run-code-sync/"
        data = json.loads(req.content)
        assert set(data) == {"compiler", "code", "input", "time_limit"}
        assert data["input"] == "5\n5 2 8 2 5\n"
        ids.append(data["compiler"])
        return httpx.Response(200, json=result("2\n", status="success"))

    install(monkeypatch, reply)
    monkeypatch.setattr("builtins.input", lambda _: "RUN")
    assert set(runner.available()) == set(LANGUAGES) == set(cloud.COMPILERS)
    assert check_compilers.main() == 0
    assert len(set(ids)) == len(ids) == 14 and "14 of 14" in capsys.readouterr().out
    for lang in ("JavaScript", "TypeScript"):
        origin = solution_for("Hashing", lang)
        assert cloud.adapt(origin, lang).endswith(origin)
        assert origin == solution_for("Hashing", lang)


def test_run_submit_reference_and_history(browser, monkeypatch):
    create(browser)
    calls = []

    def reply(req):
        data = json.loads(req.content)
        calls.append(req.url.path)
        assert data["compiler"] == "g++-15"
        if req.url.path.endswith("run-code-sync/"):
            return httpx.Response(200, json=result("TRACE:4\n11\n", status="success"))
        assert req.url.path == "/api/run-tests/"
        tests = data["tests"]
        assert tests[0]["expected_output"] == "11"
        rows = [result(t["expected_output"], verdict="accepted") for t in tests]
        if data["code"] == "incorrect":
            rows[1] = result("777", verdict="wrong_answer")
            rows[2:] = [dict(verdict="skipped") for _ in rows[2:]]
        return httpx.Response(
            200,
            json={
                "tests": rows,
                "verdict": "wrong_answer"
                if data["code"] == "incorrect"
                else "accepted",
            },
        )

    install(monkeypatch, reply)
    info = browser.get(ROOT + "home")
    assert (
        info.json()["cloudCompiler"]
        and not info.json()["localCompiler"]
        and KEY not in info.text
    )
    req = dict(topic="Arrays", code="sample", language="C++", stdin="5\n3 1 7 4 2\n")
    post = lambda **k: browser.post(ROOT + "run", json={**req, **k})
    assert post(action="review").json()["reference_language"] == "C++" and not calls
    r = post(action="run").json()
    assert r["frames"] == ["4"] and r["stdout"].strip() == "11"
    assert post(action="submit", local_outputs=["11"]).status_code == 422
    failed = post(action="submit", code="incorrect").json()
    assert (
        not failed["accepted"] and failed["failed"] == 2 and failed["actual"] == "777"
    )
    r = post(action="submit").json()
    assert r["accepted"] and r["passed"] == r["count"] >= 8
    assert len(calls) == 3
    with TestingSessionLocal() as db:
        assert db.query(SubmissionRecord).count() == 2
    assert (
        browser.post(
            ROOT + "run-selected",
            json={**req, "cases": [dict(stdin="x", expected="11")]},
        ).json()[0]["stdout"]
        == "11"
    )


def test_my_problems_and_profile(browser, monkeypatch):
    create(browser)

    def reply(req):
        data = json.loads(req.content)
        if "tests" not in data:
            return httpx.Response(200, json=result("2", status="success"))
        assert data["tests"][0] == dict(input="1", expected_output="2")
        return httpx.Response(200, json=dict(tests=[result("2", verdict="accepted")]))

    install(monkeypatch, reply)
    cases = [dict(stdin="1", expected="2")]
    item = browser.post(
        ROOT + "my-problems",
        json=dict(title="Double", description="Double it.", cases=cases),
    ).json()
    req = dict(language="Scala", code="demo")
    for x in [
        dict(topic=item["id"]),
        dict(topic="public-examples", practice_id="friend-test", examples=cases),
    ]:
        assert (
            browser.post(
                ROOT + "run", json=dict(**req, **x, action="run", stdin="1")
            ).json()["stdout"]
            == "2"
        )
        assert browser.post(
            ROOT + "run", json=dict(**req, **x, action="submit")
        ).json()["accepted"]
    assert browser.get(ROOT + "home").json()["adaptive"]["solved"] == 2


@pytest.mark.parametrize(
    "status,expected",
    [(401, 503), (403, 503), (429, 429), (500, 502), (302, 502), (422, 422)],
)
def test_rejections_not_recorded(browser, monkeypatch, status, expected):
    create(browser)
    install(
        monkeypatch,
        lambda req: httpx.Response(
            status, json={"detail": KEY}, headers={"Retry-After": "15"}
        ),
    )
    r = browser.post(
        ROOT + "run",
        json=dict(language="Kotlin", topic="Arrays", action="submit", code="demo"),
    )
    assert r.status_code == expected and KEY not in r.text
    with TestingSessionLocal() as db:
        assert not db.query(SubmissionRecord).count()


def test_malformed_and_timeout(monkeypatch):
    def reply(req):
        raise httpx.ReadTimeout(KEY)

    install(monkeypatch, reply)
    with pytest.raises(HTTPException) as ex:
        runner.execute("source", "1", "Swift")
    assert ex.value.status_code == 504 and KEY not in ex.value.detail
    install(monkeypatch, lambda req: httpx.Response(200, json={"tests": []}))
    with pytest.raises(HTTPException):
        runner.batch("source", ["1"], "Swift", ["2"])
    with pytest.raises(HTTPException):
        runner.execute("source", "1", "Swift")
    with pytest.raises(HTTPException):
        cloud._out({"verdict": "internal_error"})
    assert (
        "syntax"
        in cloud._out({"verdict": "compilation_error"}, "syntax failure")["error"]
    )
    assert cloud._out(result("", verdict="time_limit_exceeded", exit_code=124))["error"]
    assert (
        cloud._out(result("", status="error", exit_code=1, error="bad input"))["error"]
        == "bad input"
    )


def test_traces_and_separate_batches(monkeypatch):
    calls = []

    def reply(req):
        obj = json.loads(req.content)
        assert not obj["stop_on_failure"]
        calls.append(len(obj["tests"]))
        return httpx.Response(
            200,
            json={
                "tests": [
                    result("TRACE:a\n7", verdict="wrong_answer") for _ in obj["tests"]
                ]
            },
        )

    install(monkeypatch, reply)
    out = runner.batch("trace(7)", ["1"] * 20, "JavaScript", ["7"] * 20)
    assert (
        calls == [16, 4]
        and len(out) == 20
        and out[-1] == dict(stdout="7", frames=["a"])
    )
    cloud._reserve(40)
    with pytest.raises(HTTPException) as ex:
        cloud._reserve(1)
    assert ex.value.status_code == 429


def test_key_and_old_settings(tmp_path, monkeypatch):
    monkeypatch.setenv("JUDGE0_URL", "https://do-not-use.example")
    monkeypatch.setenv("CODERECALL_COMPILER", "onlinecompiler")
    assert runner.available() == ["JavaScript"]
    with pytest.raises(HTTPException):
        runner.execute("code", "", "Java")
    path = tmp_path / ".env"
    path.write_bytes(b"# test\r\nLLM_API_KEY=keep\r\nONLINECOMPILER_API_KEY=old\r\n")
    save_key(path, KEY)
    save_key(path, KEY)
    assert path.read_bytes().startswith(b"# test\r\nLLM_API_KEY=keep\r\n")
    assert path.read_text().count(KEY) == 1 and "old" not in path.read_text()


def test_key_quota_caps_preflight(monkeypatch):
    def reply(req):
        assert req.method == "GET" and req.url.path == "/api/usage/"
        return httpx.Response(
            200,
            json={
                "remaining": 38000,
                "monthly_limit": 50000,
                "key": {"remaining": 8, "monthly_limit": 100},
            },
        )

    install(monkeypatch, reply)
    assert cloud.usage() == (8, 50000)
    assert check_compilers.main() == 1


def test_cli_saves_only_after_verification(monkeypatch, tmp_path):
    import setup_free_compiler as setup

    class Terminal:
        def isatty(self):
            return True

    path = tmp_path / ".env"
    path.write_bytes(b"LLM_API_KEY=keep\n")
    monkeypatch.setattr(setup, "ROOT", tmp_path)
    monkeypatch.setattr(setup.sys, "stdin", Terminal())
    monkeypatch.setattr(setup, "getpass", lambda prompt: KEY)
    monkeypatch.setenv("ONLINECOMPILER_API_KEY", "")
    monkeypatch.setattr(cloud, "usage", lambda: (80000, 100000))
    assert setup.main() == 1 and path.read_bytes() == b"LLM_API_KEY=keep\n"
    monkeypatch.setattr(cloud, "usage", lambda: (45000, 50000))
    assert setup.main() == 0
    assert path.read_bytes() == (
        b"LLM_API_KEY=keep\nCODERECALL_COMPILER=onlinecompiler\nONLINECOMPILER_API_KEY="
        + KEY.encode()
        + b"\n"
    )
