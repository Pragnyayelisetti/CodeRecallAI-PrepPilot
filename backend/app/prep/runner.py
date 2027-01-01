"""Isolated execution adapters. Never compile a learner's source on the application host."""

import base64, json, os, re, subprocess, sys, time, uuid
from pathlib import Path
import httpx
from fastapi import HTTPException
from .catalog import LANGUAGES

from .box import PROGRAMS
from . import onlinecompiler as oc

DOCKER = PROGRAMS
FULL_RUNNER = "coderecall-runner:adaptive"


def full():
    return os.getenv("RUNNER_IMAGE") == FULL_RUNNER


def available():
    if oc.selected():
        return list(oc.COMPILERS) if oc.configured() else ["JavaScript"]
    if os.getenv("JUDGE0_URL"):
        return list(LANGUAGES)
    if full():
        return list(LANGUAGES)
    return ["JavaScript"] + (list(DOCKER)[:7] if os.getenv("RUNNER_IMAGE") else [])


def javascript(code, stdin):
    payload = json.dumps({"code": code, "stdin": stdin})
    try:
        proc = subprocess.run(
            [sys.executable, "-E", str(Path(__file__).with_name("js_worker.py"))],
            input=payload.encode(),
            capture_output=True,
            timeout=4,
            env={
                k: v
                for k, v in os.environ.items()
                if k.upper()
                in {
                    "PATH",
                    "SYSTEMROOT",
                    "HOME",
                    "USERPROFILE",
                    "APPDATA",
                    "LOCALAPPDATA",
                    "TEMP",
                    "TMP",
                }
            },
        )
        return json.loads(proc.stdout)
    except (subprocess.TimeoutExpired, ValueError):
        return {"error": "Script stopped. Check the time, memory and output limits."}


def docker_many(code, inputs, lang):
    name = "recall-" + uuid.uuid4().hex
    args = [
        "docker",
        "run",
        "--rm",
        "--pull=never",
        "--name",
        name,
        "--network=none",
        "--user=65534:65534",
        "--read-only",
        "--tmpfs=/work:rw,exec,nosuid,nodev,size=384m,mode=1777",
        "--tmpfs=/tmp:rw,exec,nosuid,nodev,size=128m,mode=1777",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--pids-limit=128",
        "--memory=1024m",
        "--cpus=1",
        "-i",
        FULL_RUNNER,
    ]
    try:
        res = subprocess.run(
            args,
            input=json.dumps(dict(language=lang, source=code, inputs=inputs)).encode(),
            capture_output=True,
            timeout=65 + 6 * len(inputs),
        )
        if res.returncode:
            raise ValueError()
        data = json.loads(res.stdout)
        if not data or not isinstance(data, list):
            raise ValueError()
        return data
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=6)
        raise HTTPException(
            504, "Compiler timed out. Check Docker resources and retry."
        )
    except (ValueError, OSError):
        raise HTTPException(
            503,
            "Start Docker Desktop and run Start-With-Compilers.cmd to prepare all 14 languages.",
        )


def docker(code, stdin, lang):
    if full():
        return docker_many(code, [stdin], lang)[0]
    filename, build, launch = PROGRAMS[lang]
    # Fixed commands only. No bind mounts, environment secrets or network access.
    data = base64.b64encode(code.encode()).decode()
    program = (
        f'read -r src; printf "%s" "$src" | base64 -d > {filename}; '
        + ((build + " && ") if build else "")
        + launch
    )
    name = "recall-" + uuid.uuid4().hex
    cmd = [
        "docker",
        "run",
        "--rm",
        "--pull=never",
        "--name",
        name,
        "--network=none",
        "--user=65534:65534",
        "--read-only",
        "--tmpfs=/work:rw,exec,nosuid,size=192m,mode=1777",
        "--tmpfs=/tmp:rw,nosuid,size=64m,mode=1777",
        "-w",
        "/work",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--pids-limit=96",
        "--memory=512m",
        "--cpus=1",
        "-i",
        os.environ["RUNNER_IMAGE"],
        "sh",
        "-c",
        program,
    ]
    try:
        proc = subprocess.Popen(
            cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
        )
        import threading

        out = bytearray()

        def drain():
            while buf := proc.stdout.read(4096):
                if len(out) < 8192:
                    out.extend(buf)

        thread = threading.Thread(target=drain, daemon=True)
        thread.start()
        try:
            proc.stdin.write((data + "\n" + stdin).encode())
            proc.stdin.close()
            proc.wait(timeout=15)
            thread.join(timeout=1)
        except (BrokenPipeError, subprocess.TimeoutExpired):
            proc.kill()
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=5)
            return {"error": "Time limit or container failure."}
        if proc.returncode == 125:
            raise HTTPException(
                503, "Check Docker Desktop and build the runner image first."
            )
        return {
            "error" if proc.returncode else "stdout": out[:8192].decode(
                errors="replace"
            )
        }
    except OSError:
        raise HTTPException(
            503, "Docker is unavailable. Check RUNNER_IMAGE and Docker Desktop."
        )


def judge(code, stdin, lang):
    headers = {}
    if os.getenv("JUDGE0_TOKEN"):
        headers["X-Auth-Token"] = os.environ["JUDGE0_TOKEN"]
    if os.getenv("RAPIDAPI_KEY"):
        headers.update(
            {
                "X-RapidAPI-Key": os.environ["RAPIDAPI_KEY"],
                "X-RapidAPI-Host": httpx.URL(os.environ["JUDGE0_URL"]).host,
            }
        )

    def enc(s):
        return base64.b64encode(s.encode()).decode()

    def dec(s):
        return base64.b64decode(s or "").decode(errors="replace")[:8192]

    try:
        ids = {**LANGUAGES, **json.loads(os.getenv("JUDGE0_IDS") or "{}")}
        with httpx.Client(
            base_url=os.environ["JUDGE0_URL"].rstrip("/") + "/",
            headers=headers,
            timeout=12,
        ) as client:
            data = dict(
                source_code=enc(code),
                stdin=enc(stdin),
                language_id=ids[lang],
                cpu_time_limit=3,
                wall_time_limit=8,
                enable_network=False,
            )
            res = client.post("submissions?base64_encoded=true&wait=false", json=data)
            res.raise_for_status()
            token = res.json()["token"]
            for _ in range(35):
                time.sleep(0.5)
                result = client.get("submissions/" + token + "?base64_encoded=true")
                result.raise_for_status()
                obj = result.json()
                sid = obj["status"]["id"]
                if sid <= 2:
                    continue
                if sid == 3:
                    return {"stdout": dec(obj.get("stdout"))}
                return {
                    "error": dec(obj.get("compile_output") or obj.get("stderr"))
                    or obj["status"]["description"]
                }
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        raise HTTPException(
            502,
            "Compiler service unavailable. Check Judge0 URL, quota and language IDs.",
        )
    return {"error": "Compilation timed out."}


def _execute(code, stdin, lang):
    if oc.selected() and (oc.configured() or lang != "JavaScript"):
        return oc.run(code, stdin, lang)
    if lang == "JavaScript":
        return javascript(code, stdin)
    if lang not in available():
        raise HTTPException(
            503, "Ask the site owner to set ONLINECOMPILER_API_KEY on the server and restart CodeRecall."
        )
    return (
        judge(code, stdin, lang)
        if os.getenv("JUDGE0_URL")
        else docker(code, stdin, lang)
    )


def review(code, topic, key=None):
    lines = code.splitlines()
    loops = [
        (i + 1, l.strip()[:150])
        for i, l in enumerate(lines)
        if re.search(r"\b(for|while)\s*[(\w]", l)
    ]
    suspect = False
    if (
        topic == "Hashing"
        and re.search(r"\b(includes|indexOf|count)\s*\(", code)
        and loops
    ):
        suspect = True
        tip = "If each lookup scans the list, the total work can grow quadratically. Compare a map or set with the reference run."
    elif len(re.findall(r"\bfor\s*[(\w]", code)) >= 2 and topic in (
        "Hashing",
        "Arrays",
        "Two Pointers",
        "Sliding Window",
    ):
        suspect = True
        tip = "A scan inside a scan can repeat work. Compare how much state the reference keeps when it advances. Separate loops can still be linear."
    elif re.search(r"\b(sort|sorted)\s*\(", code):
        tip = (
            "I found a sort. Check whether ordering is needed before paying for it."
            if topic != "Sorting"
            else "Compare the order before and after sorting. Check how ties affect the result."
        )
    elif len(loops) > 1:
        tip = "Check these loops. If the inner scan repeats for every item, try reusing previous work. Separate passes can still be linear."
    elif topic == "Hashing" and re.search(
        r"\b(includes|indexOf|find|count)\s*\(", code
    ):
        tip = "Repeated searches in a list can rescan earlier IDs. A set makes membership checks cheaper on average."
    elif (
        topic == "Binary Search"
        and "Two delivery vans" not in (key or "")
        and not re.search(r"\b(mid|middle|bisect|lower_bound)|/\s*2|>>", code)
    ):
        suspect = True
        tip = "The list is already sorted. Try discarding half of the remaining range at each step."
    else:
        tip = "Compare your changing variables to the reference run. These checks cannot prove your code is optimal."
    return {"tip": tip, "loops": loops[:5], "possible_improvement": suspect}


def execute(code, stdin, lang):
    # Preserve debug steps separately so learners can use the replay in any language.
    return split_trace(_execute(code, stdin, lang))


def batch(code, inputs, lang, expected=None, *, stop=True):
    if oc.selected():
        if not oc.configured() and lang == "JavaScript":
            return None
        if expected is None:
            raise HTTPException(422, "Cloud grading needs test cases.")
        return [
            split_trace(row)
            for row in oc.run_tests(code, inputs, lang, expected, stop=stop)
        ]

    if not full() or os.getenv("JUDGE0_URL") or lang == "JavaScript":
        return None
    return [split_trace(r) for r in docker_many(code, inputs, lang)]


def split_trace(result):
    if "stdout" in result and "frames" not in result:
        frames = []
        output = []
        for line in result["stdout"].splitlines(keepends=True):
            if line.startswith("TRACE:"):
                frames.append(line[6:].strip()[:120])
            else:
                output.append(line)
        result.update(stdout="".join(output), frames=frames[:40])
    return result
