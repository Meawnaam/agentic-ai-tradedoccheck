"""Find which Gemini models your API key can use right now, and how fast each answers.

    python scripts/check_gemini.py

Reads GEMINI_API_KEY from .env. Lists models that support generateContent, then pings the
flash-type ones with a 25 s timeout and prints OK / error and the time taken. Pick one that
says OK and run:   set TRADEDOC_MODEL=<name>    (Windows cmd)   before the app or evaluate.py.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tradedoccheck.config import load_dotenv  # noqa: E402

BASE = "https://generativelanguage.googleapis.com/v1beta"


def call(url: str, key: str, body: dict | None = None, timeout: int = 25):
    req = urllib.request.Request(
        url, data=None if body is None else json.dumps(body).encode(),
        headers={"x-goog-api-key": key, "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    load_dotenv()
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        sys.exit("No GEMINI_API_KEY found (check .env in the project folder).")
    try:
        models = call(f"{BASE}/models?pageSize=200", key).get("models", [])
    except urllib.error.HTTPError as e:
        sys.exit(f"Listing models failed: HTTP {e.code} {e.read().decode(errors='replace')[:300]}\n"
                 "403/400 usually means the key is wrong or revoked.")
    except Exception as e:
        sys.exit(f"Listing models failed: {e}")
    names = [m["name"].split("/", 1)[1] for m in models
             if "generateContent" in m.get("supportedGenerationMethods", [])]
    print(f"{len(names)} models support generateContent for this key.")
    candidates = [n for n in names if "flash" in n and "image" not in n and "tts" not in n]
    print(f"Pinging {len(candidates[:10])} flash-type models (25 s timeout each)...\n")
    configured = os.getenv("TRADEDOC_MODEL")
    for n in candidates[:10]:
        t0 = time.perf_counter()
        try:
            call(f"{BASE}/models/{n}:generateContent", key,
                 {"contents": [{"role": "user", "parts": [{"text": "Reply with: ok"}]}]})
            status = "OK"
        except urllib.error.HTTPError as e:
            status = f"HTTP {e.code}"
        except Exception as e:
            status = f"{type(e).__name__}: {e}"[:60]
        mark = "  <- TRADEDOC_MODEL" if n == configured else ""
        print(f"{n:<40} {status:<28} {time.perf_counter() - t0:5.1f}s{mark}")
    print("\nPick a model marked OK, then in cmd:  set TRADEDOC_MODEL=<name>")
    print("Note: tool calling (needed by the investigator) works on current Gemini flash/pro models; "
          "if a model errors in the app but says OK here, try another.")


if __name__ == "__main__":
    main()
