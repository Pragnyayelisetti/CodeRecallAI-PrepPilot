"""Verified on-demand compiler distribution. Never accepts or compiles user code."""

from pathlib import Path
import hashlib, threading, tempfile, os
import httpx
from fastapi import HTTPException
from fastapi.responses import FileResponse
from app.config import DATA_DIR

URL = "https://registry.npmjs.org/@chriskoch/cpp-wasm/-/cpp-wasm-1.0.2.tgz"
SHA = "07c136dbbc14b38d0f826547a52cd79211bf68bc28515acbc8ef07a50a2b181b"
CACHE = Path(DATA_DIR) / "compiler" / "clang-1.0.2.tgz"
_lock = threading.Lock()


def ready():
    return CACHE.is_file() and hashlib.sha256(CACHE.read_bytes()).hexdigest() == SHA


def compiler_archive():
    with _lock:
        if not ready():
            tmp = None
            try:
                CACHE.parent.mkdir(exist_ok=True, parents=True)
                with tempfile.NamedTemporaryFile(dir=CACHE.parent, delete=False) as f:
                    tmp = Path(f.name)
                    with httpx.stream("GET", URL, timeout=80) as resp:
                        resp.raise_for_status()
                        for buf in resp.iter_bytes(131072):
                            if f.tell() + len(buf) > 21000000:
                                raise ValueError()
                            f.write(buf)
                if hashlib.sha256(tmp.read_bytes()).hexdigest() != SHA:
                    raise ValueError()
                os.replace(tmp, CACHE)
            except (ValueError, httpx.HTTPError, OSError):
                raise HTTPException(
                    503,
                    "First C++ run needs an internet connection to install the 19 MB compiler. Check access to registry.npmjs.org and retry. Offline steps are in START-HERE.md.",
                ) from None
            finally:
                if tmp:
                    tmp.unlink(missing_ok=True)
    return FileResponse(CACHE, media_type="application/octet-stream")
