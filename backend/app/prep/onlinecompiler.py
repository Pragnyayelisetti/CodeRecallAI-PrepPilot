"""Authenticated OnlineCompiler.io adapter. No user programs run in the API process."""

import os
import re
import time
import threading
from collections import deque
import httpx
from fastapi import HTTPException

BASE = "https://api.onlinecompiler.io/api/"
COMPILERS = {
    "JavaScript": "nodejs-24",
    "Python": "python-3.14",
    "C++": "g++-15",
    "Java": "openjdk-25",
    "C": "gcc-15",
    "TypeScript": "typescript-deno",
    "Go": "go-1.26",
    "Rust": "rust-1.93",
    "C#": "dotnet-csharp-10",
    "Kotlin": "kotlin-2.4",
    "Ruby": "ruby-4.0",
    "PHP": "php-8.5",
    "Swift": "swift-6.4",
    "Scala": "scala-3.10",
}
UNAVAILABLE = "Compiler service unavailable. Your draft is safe. Try again in a moment."
INCOMPLETE = (
    "Compiler returned an incomplete result. No attempt was saved. Please try again."
)
MISSING = "The server needs an OnlineCompiler.io key. Ask the site owner to configure ONLINECOMPILER_API_KEY."
# A single Render worker can accept multiple concurrent FastAPI requests. This
# guard limits bursts in one process. Provider quotas apply across all workers.
_lock = threading.Lock()
_window = deque()


def selected():
    return (
        bool(os.getenv("ONLINECOMPILER_API_KEY", "").strip())
        or os.getenv("CODERECALL_COMPILER", "").strip().lower() == "onlinecompiler"
    )


def configured():
    return bool(os.getenv("ONLINECOMPILER_API_KEY", "").strip())


def _key():
    secret = os.getenv("ONLINECOMPILER_API_KEY", "").strip()
    if not secret or not secret.isascii() or not secret.isprintable() or " " in secret:
        raise HTTPException(503, MISSING)
    return secret


def _reserve(count):
    now = time.monotonic()
    with _lock:
        while _window and now - _window[0] >= 60:
            _window.popleft()
        if len(_window) + count > 60:
            delay = max(1, int(61 - (now - _window[0])))
            raise HTTPException(
                429,
                f"Shared compiler limit reached. Try again in {delay} seconds.",
                headers={"Retry-After": str(delay)},
            )
        _window.extend([now] * count)


def _request(endpoint, payload=None, units=0):
    key = _key()
    if units:
        _reserve(units)
    try:
        with httpx.Client(
            base_url=BASE,
            headers={"Authorization": key, "Accept": "application/json"},
            follow_redirects=False,
            timeout=httpx.Timeout(70 if endpoint == "run-tests/" else 38, connect=8),
        ) as client:
            response = (
                client.get(endpoint)
                if payload is None
                else client.post(endpoint, json=payload)
            )
        status = response.status_code
        if status in (401, 403):
            raise HTTPException(
                503,
                "OnlineCompiler.io rejected the server key. Check the key and its permissions.",
            )
        if status == 429:
            after = response.headers.get("Retry-After", "")
            if after.isdecimal() and len(after) <= 7:
                raise HTTPException(
                    429,
                    f"Compiler busy. Wait {after} seconds and retry.",
                    headers={"Retry-After": after},
                )
            raise HTTPException(
                429,
                "OnlineCompiler.io usage limit reached. Check the daily, monthly and API key limits. No alternate service was called.",
            )
        if status in (400, 413, 422):
            raise HTTPException(
                422,
                "The compiler rejected this code, input or compiler version. Check the size and language, then try again.",
            )
        if status != 200:
            raise HTTPException(502, UNAVAILABLE)
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError()
        return data
    except httpx.TimeoutException:
        raise HTTPException(
            504, "Compiler timed out. No attempt was saved. Try again later."
        ) from None
    except (ValueError, httpx.HTTPError):
        raise HTTPException(502, UNAVAILABLE) from None


def usage():
    # This is called by the operator's CLI only. Never return the API key.
    data = _request("usage/")
    if (
        type(data.get("remaining")) is not int
        or type(data.get("monthly_limit")) is not int
    ):
        raise HTTPException(502, "Could not verify the compiler quota.")
    remaining = data["remaining"]
    key = data.get("key")
    if isinstance(key, dict) and type(key.get("remaining")) is int:
        remaining = min(remaining, key["remaining"])
    return max(0, remaining), data["monthly_limit"]


# Node and Deno do not provide the browser lab's input helpers. Inject them
# only in the outgoing request. Keep the learner's saved code unchanged.
_JS = r"""globalThis.readline=(()=>{let lines,i=0;return ()=>{lines??=process.getBuiltinModule('fs').readFileSync(0,'utf8').trimEnd().split(/\r?\n/);return lines[i++]}})();globalThis.print=(...values)=>console.log(...values);globalThis.trace=v=>console.log('TRACE:'+String(v));"""
_TS = r"""globalThis.require=(name)=>{if(name!=='fs'&&name!=='node:fs')throw Error('Use Deno APIs for TypeScript');return {readFileSync(fd,enc){if(fd!==0)throw Error('Use standard input');const out=new Uint8Array(5242880);let used=0;while(used<out.length){const n=Deno.stdin.readSync(out.subarray(used));if(n===null)break;used+=n}const bytes=out.subarray(0,used);return enc?new TextDecoder().decode(bytes):bytes}}};"""


def adapt(code, lang):
    prefix = ""
    if lang == "JavaScript" and re.search(r"\b(?:readline|print|trace)\b", code):
        prefix = _JS
    elif lang == "TypeScript" and re.search(
        r"""\brequire\s*\(\s*['"](?:node:)?fs['"]""", code
    ):
        prefix = _TS
    if not prefix:
        return code
    if code.startswith("#!"):
        first, _, rest = code.partition("\n")
        return first + "\n" + prefix + "\n" + rest
    return prefix + "\n" + code


def _payload(code, lang):
    if lang not in COMPILERS:
        raise HTTPException(422, "Unsupported compiler language.")
    source = adapt(code, lang)
    if "\0" in source or len(source.encode()) > 100000:
        raise HTTPException(422, "Use UTF-8 code up to 100 KB without NUL characters.")
    return dict(compiler=COMPILERS[lang], code=source, time_limit=3)


def _out(row, compile_error=""):
    if not isinstance(row, dict):
        raise HTTPException(502, INCOMPLETE)
    verdict = row.get("verdict")
    if verdict in {"internal_error", "incomplete", "skipped"}:
        raise HTTPException(503, INCOMPLETE)
    if row.get("error") == "Internal error: code execution failed":
        raise HTTPException(503, UNAVAILABLE)
    problem = {
        "time_limit_exceeded": "Time limit exceeded.",
        "memory_limit_exceeded": "Memory limit exceeded.",
        "output_limit_exceeded": "Output limit exceeded.",
        "runtime_error": "Runtime error.",
        "compilation_error": "Compilation failed.",
    }
    if verdict not in (*problem, "wrong_answer", "accepted", None):
        raise HTTPException(502, INCOMPLETE)
    err = row.get("error") or ""
    output = row.get("output")
    if not isinstance(err, str) or not isinstance(compile_error, str):
        raise HTTPException(502, INCOMPLETE)
    if row.get("truncated"):
        return {"error": "Output was truncated. Reduce printed output and retry."}
    if (
        verdict in problem
        or row.get("status") == "error"
        or row.get("signal")
        or row.get("exit_code") not in (0, None)
    ):
        reason = (
            compile_error
            or err
            or problem.get(verdict)
            or {124: "Time limit exceeded.", 137: "Memory limit exceeded."}.get(
                row.get("exit_code"), "Program stopped."
            )
        )
        return {"error": reason[:8192]}
    if (
        not isinstance(output, str)
        or row.get("exit_code") != 0
        or (not verdict and row.get("status") != "success")
    ):
        raise HTTPException(502, INCOMPLETE)
    if len(output) > 8192:
        return {"error": "Output limit exceeded."}
    return {"stdout": output}


def run(code, stdin, lang):
    if "\0" in stdin:
        raise HTTPException(422, "Remove NUL characters from standard input.")
    result = _request("run-code-sync/", dict(_payload(code, lang), input=stdin), 1)
    return _out(result)


def run_tests(code, inputs, lang, expected, *, stop=True):
    if not inputs or len(inputs) != len(expected) or len(inputs) > 32:
        raise HTTPException(422, "Choose between 1 and 32 test cases.")
    if any("\0" in s or "\0" in str(t) for s, t in zip(inputs, expected)):
        raise HTTPException(422, "Remove NUL characters from test data.")
    # A trace changes the raw stdout seen remotely. Let CodeRecall remove it
    # before deciding the verdict, even if the provider marks it wrong.
    stop = stop and "TRACE:" not in code and not re.search(r"\btrace\b", code)
    out = []
    # Four execution slots on Free. Keep each request under the service's
    # 60-second budget even for Scala and Kotlin and long selected suites.
    for start in range(0, len(inputs), 16):
        tests = [
            dict(input=s, expected_output=str(t))
            for s, t in zip(inputs[start : start + 16], expected[start : start + 16])
        ]
        result = _request(
            "run-tests/",
            dict(
                _payload(code, lang),
                tests=tests,
                checker="trim",
                stop_on_failure=stop,
                scoring="all_or_nothing",
            ),
            len(tests),
        )
        rows = result.get("tests")
        if (
            not isinstance(rows, list)
            or len(rows) != len(tests)
            or result.get("verdict") in {"incomplete", "internal_error"}
        ):
            raise HTTPException(502, INCOMPLETE)
        for row in rows:
            if not isinstance(row, dict) or not row.get("verdict") or row.get("hidden"):
                raise HTTPException(502, INCOMPLETE)
            if row["verdict"] == "skipped" and result.get("compile_error"):
                out.append({"error": str(result["compile_error"])[:8192]})
                continue
            item = _out(row, result.get("compile_error") or "")
            out.append(item)
            if stop and ("error" in item or row["verdict"] == "wrong_answer"):
                # The provider compares raw output. Grade again after stripping trace lines.
                if (
                    "error" not in item
                    and "\n".join(
                        s
                        for s in item["stdout"].splitlines()
                        if not s.startswith("TRACE:")
                    ).strip()
                    == str(expected[len(out) - 1]).strip()
                ):
                    continue
                return out
    return out
