"""Evaluation harness: measures detection quality, decisions, stability, latency and LLM usage.

Three systems can be compared on the same cases:
  rules     the pipeline with no LLM (deterministic baseline)
  full      the LangGraph pipeline with the configured LLM (the proposed system)
  llm_only  a single LLM call that reads all three documents and lists discrepancies
            (the "simpler" alternative to justify the design)

Ground truth per case comes from expected.json:
  true_codes (if present) else expected_codes   -> errors that are really in the documents
  expected_decision                             -> AUTO_PASS / REVIEW / HOLD
"""
from __future__ import annotations

import json
import statistics
import time
from pathlib import Path

from .llm import BaseLLM, LLMError, extract_json
from .pdf_io import read_pdf
from .pipeline import Pipeline

FINDING_CODES = {
    "MISSING_DOC": "a required document is absent",
    "MISSING_FIELD": "a required field could not be found in a document",
    "INV_ARITHMETIC": "invoice line amount is not qty x unit price",
    "INV_TOTAL": "invoice total is not the sum of its lines",
    "HS_INVALID": "HS code is not 6 or more digits",
    "PL_SUM": "packing list lines do not add up to its totals",
    "NW_GT_GW": "net weight is greater than gross weight",
    "INVREF_MISMATCH": "packing list refers to a different invoice number",
    "ITEM_UNMATCHED": "an item appears in one document but not the other",
    "QTY_MISMATCH": "item quantity differs between invoice and packing list",
    "PARTY_SHIPPER": "shipper / seller name differs between documents",
    "PARTY_CONSIGNEE": "consignee / buyer name differs between documents",
    "DATE_ORDER": "bill of lading on-board date is before the invoice date",
    "PKG_MISMATCH": "package count differs between packing list and B/L",
    "GW_MISMATCH": "gross weight differs between packing list and B/L",
}
DECISIONS = ("AUTO_PASS", "REVIEW", "HOLD")

LLM_ONLY_SYSTEM = (
    "You check import/export documents. You are given the text of a commercial invoice, a "
    "packing list and a bill of lading. Find every discrepancy. Reply with JSON only: "
    '{"findings": [{"code": <one of the codes>, "detail": <short text>}], '
    '"decision": "AUTO_PASS" | "REVIEW" | "HOLD"}. Codes: '
    + "; ".join(f"{k} = {v}" for k, v in FINDING_CODES.items())
    + ". Use AUTO_PASS if nothing is wrong, REVIEW for minor issues, HOLD for serious ones.")


# ------------------------------------------------------------------ ground truth
def load_cases(root: str | Path) -> list[dict]:
    cases = []
    for folder in sorted(p for p in Path(root).iterdir() if p.is_dir()):
        exp = json.loads((folder / "expected.json").read_text(encoding="utf-8"))
        truth = exp.get("true_codes", exp.get("expected_codes", []))
        cases.append({"id": folder.name, "folder": folder, "truth": set(truth),
                      "decision": exp.get("expected_decision")})
    return cases


# ------------------------------------------------------------------ one run of one system
def _run_pipeline(pipe: Pipeline, folder: Path, errors: list[str]) -> tuple[set[str], str]:
    r = pipe.process_case(folder)
    inv = r.investigation or {}
    if "LLM failed" in str(inv.get("mode", "")):
        errors.append(f"full {folder.name}: {inv['mode']}")
    for t in getattr(r, "trace", []) or []:
        action = t.get("action") if isinstance(t, dict) else getattr(t, "action", "")
        detail = t.get("detail") if isinstance(t, dict) else getattr(t, "detail", "")
        if "failed" in str(action):
            errors.append(f"full {folder.name}: {action}: {str(detail)[:200]}")
    return {f.code for f in r.findings}, r.decision


def _run_llm_only(llm: BaseLLM, folder: Path, errors: list[str]) -> tuple[set[str], str]:
    texts = []
    for pdf in sorted(folder.glob("*.pdf")):
        texts.append(f"=== {pdf.name} ===\n{read_pdf(str(pdf))[0]}")
    try:
        data = extract_json(llm.complete(LLM_ONLY_SYSTEM, "\n\n".join(texts), json_mode=True))
    except LLMError as e:
        errors.append(f"llm_only {folder.name}: {str(e)[:200]}")
        return set(), "ERROR"
    codes = {str(f.get("code", "")).strip().upper() for f in data.get("findings", [])
             if isinstance(f, dict)}
    decision = str(data.get("decision", "")).strip().upper()
    return codes & set(FINDING_CODES), decision if decision in DECISIONS else "INVALID"


def evaluate(system: str, cases: list[dict], llm: BaseLLM, repeats: int = 1,
             lang: str | None = None, pause: float = 0.0) -> dict:
    """Run `system` ('rules' | 'full' | 'llm_only') over the cases and collect metrics."""
    if system == "rules":
        pipe = Pipeline(BaseLLM(), lang=lang)
    elif system == "full":
        pipe = Pipeline(llm, lang=lang)
    elif system == "llm_only":
        pipe = None
    else:
        raise ValueError(system)
    if system != "rules" and not llm.available:
        raise LLMError(f"system '{system}' needs an LLM (set --llm and an API key)")

    if hasattr(llm, "reset_usage"):
        llm.reset_usage()
    rows: list[dict] = []
    n_scored = 0
    errors: list[str] = []
    tp = fp = fn = 0
    correct_decisions = 0
    per_run_seconds: list[float] = []
    for case in cases:
        runs = []
        for _ in range(repeats):
            t0 = time.perf_counter()
            codes, decision = (_run_llm_only(llm, case["folder"], errors) if system == "llm_only"
                               else _run_pipeline(pipe, case["folder"], errors))
            per_run_seconds.append(time.perf_counter() - t0)
            runs.append((codes, decision))
            if pause and system != "rules":
                time.sleep(pause)          # stay under the provider's requests-per-minute quota
        first_codes, first_decision = runs[0]
        truth = case["truth"]
        if first_decision == "ERROR":      # the LLM call failed: do not score it as a miss
            rows.append({"case": case["id"], "truth": sorted(truth), "found": [], "missed": [],
                         "extra": [], "decision": "ERROR", "expected_decision": case["decision"],
                         "decision_ok": False, "stable": True, "scored": False})
            continue
        n_scored += 1
        c_tp, c_fp, c_fn = len(first_codes & truth), len(first_codes - truth), len(truth - first_codes)
        tp, fp, fn = tp + c_tp, fp + c_fp, fn + c_fn
        ok = first_decision == case["decision"]
        correct_decisions += ok
        stable = all(r[0] == first_codes and r[1] == first_decision for r in runs)
        rows.append({"case": case["id"], "truth": sorted(truth), "found": sorted(first_codes),
                     "missed": sorted(truth - first_codes), "extra": sorted(first_codes - truth),
                     "decision": first_decision, "expected_decision": case["decision"],
                     "decision_ok": ok, "stable": stable})
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    u = llm.usage() if hasattr(llm, "usage") else {}
    n_runs = len(cases) * repeats
    return {
        "system": system, "repeats": repeats, "cases": rows, "llm_errors": errors,
        "tp": tp, "fp": fp, "fn": fn,
        "precision": precision, "recall": recall, "f1": f1,
        "decision_accuracy": correct_decisions / n_scored if n_scored else 0.0,
        "n_scored": n_scored,
        "stable_cases": sum(r["stable"] for r in rows), "n_cases": len(cases),
        "latency_mean_s": statistics.mean(per_run_seconds) if per_run_seconds else 0.0,
        "latency_max_s": max(per_run_seconds) if per_run_seconds else 0.0,
        "llm_calls_per_run": u.get("calls", 0) / n_runs if n_runs else 0.0,
        "tokens_in_per_run": u.get("tokens_in", 0) / n_runs if n_runs else 0.0,
        "tokens_out_per_run": u.get("tokens_out", 0) / n_runs if n_runs else 0.0,
    }


def estimate_cost(result: dict, price_in_per_m: float | None, price_out_per_m: float | None) -> float | None:
    """USD per shipment, from token counts and user-supplied prices per 1M tokens."""
    if price_in_per_m is None or price_out_per_m is None:
        return None
    return (result["tokens_in_per_run"] * price_in_per_m
            + result["tokens_out_per_run"] * price_out_per_m) / 1_000_000


# ------------------------------------------------------------------ report
def to_markdown(results: list[dict], model: str, prices: tuple[float | None, float | None]) -> str:
    lines = ["# Evaluation results", "",
             f"LLM for `full` and `llm_only`: {model or 'none'}. Cases: {results[0]['n_cases']}. "
             f"Repeats per case: {results[0]['repeats']}.", "",
             "| System | Cases scored | Precision | Recall | F1 | Decision acc. | Stable cases | Mean s/shipment | "
             "LLM calls | Tokens in / out | USD/shipment |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    bad = [r for r in results if r.get("llm_errors")]
    if bad:
        lines[2:2] = ["", "> **WARNING: LLM calls failed, so the `full` and `llm_only` rows are NOT valid.** "
                      + "; ".join(f"{r['system']}: {len(r['llm_errors'])} errors, first: "
                                  f"{r['llm_errors'][0]}" for r in bad)]
    for r in results:
        cost = estimate_cost(r, *prices)
        lines.append(
            f"| {r['system']} | {r['n_scored']}/{r['n_cases']} | {r['precision']:.2f} | {r['recall']:.2f} | {r['f1']:.2f} | "
            f"{r['decision_accuracy']:.0%} | {r['stable_cases']}/{r['n_cases']} | "
            f"{r['latency_mean_s']:.2f} | {r['llm_calls_per_run']:.1f} | "
            f"{r['tokens_in_per_run']:.0f} / {r['tokens_out_per_run']:.0f} | "
            f"{'n/a' if cost is None else f'{cost:.5f}'} |")
    for r in results:
        lines += ["", f"## {r['system']}: per case", "",
                  "| Case | Truth | Found | Missed | Extra | Decision (expected) | Stable |",
                  "|---|---|---|---|---|---|---|"]
        for c in r["cases"]:
            lines.append(f"| {c['case']} | {', '.join(c['truth']) or '-'} | {', '.join(c['found']) or '-'} | "
                         f"{', '.join(c['missed']) or '-'} | {', '.join(c['extra']) or '-'} | "
                         f"{c['decision']} ({c['expected_decision']}) | {'yes' if c['stable'] else 'NO'} |")
    return "\n".join(lines) + "\n"
