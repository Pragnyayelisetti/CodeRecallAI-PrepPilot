"""Windows/macOS/Linux helper for the local backend. Never prints the key."""

from getpass import getpass
from pathlib import Path
import os
import re
import sys
import tempfile

from dotenv import dotenv_values
from fastapi import HTTPException
from app.prep import onlinecompiler as cloud

ROOT = Path(__file__).resolve().parent


def save_key(path, key):
    if path.is_symlink():
        raise ValueError("Use the manual environment setup for a linked .env file.")
    original = path.read_bytes() if path.exists() else b""
    # Keep unrelated configuration, comments and line endings byte-for-byte.
    newline = b"\r\n" if b"\r\n" in original else b"\n"
    lines = [
        line
        for line in original.splitlines(keepends=True)
        if not re.match(
            rb"^\s*(?:export\s+)?(?:ONLINECOMPILER_API_KEY|CODERECALL_COMPILER)\s*=",
            line,
        )
    ]
    if lines and not lines[-1].endswith(b"\n"):
        lines.append(newline)
    lines.extend(
        [
            b"CODERECALL_COMPILER=onlinecompiler" + newline,
            b"ONLINECOMPILER_API_KEY=" + key.encode("ascii") + newline,
        ]
    )
    with tempfile.NamedTemporaryFile(
        dir=path.parent, prefix=".env.", suffix=".tmp", delete=False
    ) as f:
        tmp = Path(f.name)
        f.write(b"".join(lines))
    try:
        if dotenv_values(tmp).get("ONLINECOMPILER_API_KEY") != key:
            raise ValueError(
                "Could not preserve this key. The current .env file is unchanged."
            )
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    print("CodeRecall | Free compiler setup")
    print(
        "Choose the Free account at https://api.onlinecompiler.io/compilers/api-keys/"
    )
    print("Use a server API key, not a widget key. Keep this key private.")
    print("Run and Submit will send code and test data to OnlineCompiler.io.")
    if not sys.stdin.isatty():
        print("Open this tool in an interactive terminal.")
        return 1
    key = getpass("Paste the API key here (hidden), then press Enter: ").strip()
    if not key:
        print("Cancelled. No settings changed.")
        return 1
    if not re.fullmatch(r"[!-~]+", key):
        print("Paste only the key, without a label or spaces.")
        return 1
    os.environ["ONLINECOMPILER_API_KEY"] = key
    try:
        remaining, limit = cloud.usage()
        print(
            f"Key verified. {remaining} runs available to this key. Monthly account limit is {limit}."
        )
        if limit > 50000:
            print(
                "This account has a higher allowance than the documented free plan. Check billing and use a Free account."
            )
            return 1
        save_key(ROOT / ".env", key)
    except HTTPException as exc:
        print(exc.detail)
        return 1
    except (ValueError, OSError):
        print(
            "Could not update backend/.env. Check file permissions and use the manual setup if needed."
        )
        return 1
    print(
        "Saved in backend/.env. Stop CodeRecall, run Check-Compilers.cmd, then Start-CodeRecall.cmd."
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        sys.exit(1)
