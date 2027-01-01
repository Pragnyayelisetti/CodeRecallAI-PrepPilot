"""One known reference against each configured compiler. No learner source or credentials printed."""

from app import config
from .catalog import LANGUAGES
from .runner import execute, available
from . import onlinecompiler as oc
from .solutions import solution_for
from fastapi import HTTPException
import os


def main():
    if oc.selected():
        try:
            remaining, limit = oc.usage()
        except HTTPException as error:
            print(error.detail)
            return 1
        print(
            f"OnlineCompiler.io - {remaining} runs available to this key. Monthly account limit is {limit}."
        )
        if remaining < len(LANGUAGES):
            print("There are not enough remaining runs for a complete check.")
            return 1
        print(
            "Checks all 14 languages with built-in examples only. This consumes up to 14 runs."
        )
        if input("Type RUN to proceed: ").strip() != "RUN":
            return 1
    elif os.getenv("JUDGE0_URL"):
        print(
            "Judge0 is configured. This check sends one sample per available remote language and can use your quota."
        )
        if input("Type RUN to proceed: ").strip() != "RUN":
            return 1
    passed = 0
    for lang in LANGUAGES:
        if lang not in available():
            print(
                lang,
                "browser compiler available"
                if lang in ("C", "C++")
                else "needs Setup-Free-Compiler.cmd or another configured runner",
            )
            continue
        try:
            out = execute(solution_for("Hashing", lang), "5\n5 2 8 2 5\n", lang)
            good = out.get("stdout", "").strip() == "2"
            passed += int(good)
            print(
                lang,
                "PASS"
                if good
                else "FAILED " + str(out.get("error", "Unexpected output"))[:240],
                flush=True,
            )
        except HTTPException as exc:
            print(lang, exc.detail)
            if exc.status_code in (429, 503):
                break
    print(passed, "of", len(LANGUAGES), "server languages passed.")
    return int(passed != len(LANGUAGES))


if __name__ == "__main__":
    raise SystemExit(main())
