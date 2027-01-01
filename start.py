"""One-command local launcher. Run with Python 3.11 or newer."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
ENV = BACKEND / ".venv"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
URL = "http://127.0.0.1:8000/"


def open_browser():
    for _ in range(45):
        try:
            with urllib.request.urlopen(URL + "health", timeout=1) as res:
                if res.status == 200:
                    webbrowser.open(URL)
                    return
        except OSError:
            time.sleep(1)


def main():
    if sys.version_info < (3, 11):
        raise SystemExit("Use Python 3.11 or newer. Python 3.12 is recommended.")
    if not (ROOT / "frontend/dist/index.html").is_file():
        raise SystemExit(
            "Build the frontend with npm ci and npm run build. See README.md."
        )
    os.chdir(BACKEND)
    image = "coderecall-runner:adaptive"
    if shutil.which("docker") and not os.getenv("RUNNER_IMAGE"):
        try:
            if (
                subprocess.run(
                    ["docker", "image", "inspect", image],
                    capture_output=True,
                    timeout=4,
                ).returncode
                == 0
                and subprocess.run(
                    ["docker", "info"], capture_output=True, timeout=4
                ).returncode
                == 0
            ):
                os.environ["RUNNER_IMAGE"] = image
        except (OSError, subprocess.TimeoutExpired):
            pass
    if not PYTHON.exists():
        print("Creating a local Python virtual environment...", flush=True)
        subprocess.check_call([sys.executable, "-m", "venv", str(ENV)])
    req = BACKEND / "requirements-core.txt"
    stamp = ENV / ".core-version"
    fingerprint = hashlib.sha256(req.read_bytes()).hexdigest()
    if not stamp.exists() or stamp.read_text() != fingerprint:
        print(
            "Installing backend packages. The first run requires internet access.",
            flush=True,
        )
        subprocess.check_call([str(PYTHON), "-m", "pip", "install", "-r", str(req)])
        stamp.write_text(fingerprint)
    if not Path(".env").exists():
        shutil.copyfile(".env.example", ".env")
        print(
            "Created backend/.env in local mode. Verification codes appear in this terminal. Configure SMTP for real email.",
            flush=True,
        )
    if "--setup-compiler" in sys.argv:
        return subprocess.call([str(PYTHON), "setup_free_compiler.py"])
    if "--check-compilers" in sys.argv:
        return subprocess.call([str(PYTHON), "-m", "app.prep.check_compilers"])
    print(
        "Open " + URL + "   |   Keep this window open. Press Ctrl+C to stop.",
        flush=True,
    )
    if "--no-browser" not in sys.argv:
        threading.Thread(target=open_browser, daemon=True).start()
    try:
        return subprocess.call(
            [
                str(PYTHON),
                "-m",
                "uvicorn",
                "app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                "8000",
                "--no-access-log",
            ]
        )
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
