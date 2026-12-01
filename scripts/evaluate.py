"""Measure TradeDocCheck against the ground truth in data/samples.

  python scripts/evaluate.py                          # rules-only (no key needed)
  python scripts/evaluate.py --llm ollama --repeats 3 # rules + full + llm_only
  python scripts/evaluate.py --llm gemini --price-in <USD/1M in> --price-out <USD/1M out>

Prices are USD per 1M tokens and are NOT built in: copy them from your provider's current
pricing page. Without prices the cost column shows n/a (tokens are still reported).
Results are written to outputs/eval/results.md and results.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tradedoccheck.config import load_dotenv  # noqa: E402
from tradedoccheck.evaluation import evaluate, load_cases, to_markdown  # noqa: E402
from tradedoccheck.llm import LLMError, get_llm  # noqa: E402


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    load_dotenv()
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", default="data/samples")
    ap.add_argument("--llm", choices=["none", "gemini", "anthropic", "ollama"], default="none")
    ap.add_argument("--repeats", type=int, default=1, help="runs per case, to measure stability")
    ap.add_argument("--pause", type=float, default=0.0,
                    help="seconds to wait after each LLM run (avoids 429 quota errors)")
    ap.add_argument("--price-in", type=float, help="USD per 1M input tokens")
    ap.add_argument("--price-out", type=float, help="USD per 1M output tokens")
    ap.add_argument("-o", "--out", default="outputs/eval")
    args = ap.parse_args()

    cases = load_cases(args.samples)
    try:
        llm = get_llm(args.llm)
    except LLMError as e:
        sys.exit(f"Error: {e}")
    if llm.available:   # fail fast with the real error instead of producing invalid numbers
        import time
        t0 = time.perf_counter()
        try:
            llm.complete("Reply with the JSON object {\"ok\": true} and nothing else.", "ping",
                         json_mode=True)
        except LLMError as e:
            sys.exit(f"LLM preflight failed after {time.perf_counter() - t0:.1f}s: {e}\n"
                     "Fix this first (API key, quota, model name, network); results would be invalid.")
        print(f"LLM preflight ok ({time.perf_counter() - t0:.1f}s)")
        llm.reset_usage()
    systems = ["rules"] + (["full", "llm_only"] if llm.available else [])
    results = []
    for system in systems:
        print(f"running {system} ...", flush=True)
        results.append(evaluate(system, cases, llm, repeats=args.repeats, pause=args.pause))
    md = to_markdown(results, f"{llm.name} {llm.model}" if llm.available else "none",
                     (args.price_in, args.price_out))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.md").write_text(md, encoding="utf-8")
    (out / "results.json").write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    print(md)
    print(f"written to {out}/")


if __name__ == "__main__":
    main()
