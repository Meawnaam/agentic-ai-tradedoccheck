import json
from pathlib import Path

from tradedoccheck.evaluation import evaluate, load_cases, to_markdown
from tradedoccheck.llm import BaseLLM

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


class OneShotLLM(BaseLLM):
    """Stands in for an LLM-only baseline: always claims there is a single weight problem."""
    name, model, available = "fake", "fake-1", True

    def complete(self, system, prompt, json_mode=False):
        self._record(0.01, 100, 20)
        return json.dumps({"findings": [{"code": "GW_MISMATCH", "detail": "x"}], "decision": "HOLD"})


def test_rules_mode_metrics_on_samples():
    r = evaluate("rules", load_cases(SAMPLES), BaseLLM())
    assert r["n_cases"] == 5
    assert r["recall"] == 1.0          # every planted error found
    assert r["stable_cases"] == 5      # deterministic
    assert r["fp"] == 1                # case 05: MISSING_FIELD (counted per code) when no LLM repairs the labels
    assert r["decision_accuracy"] == 0.8


def test_llm_only_baseline_is_scored_and_usage_counted():
    r = evaluate("llm_only", load_cases(SAMPLES), OneShotLLM(), repeats=2)
    assert r["llm_calls_per_run"] == 1.0 and r["tokens_in_per_run"] == 100
    assert r["recall"] < 1.0 and r["fp"] >= 1


def test_markdown_report_has_all_systems():
    llm = OneShotLLM()
    res = [evaluate("rules", load_cases(SAMPLES), BaseLLM()),
           evaluate("llm_only", load_cases(SAMPLES), llm)]
    md = to_markdown(res, "fake-1", (1.0, 2.0))
    assert "| rules |" in md and "| llm_only |" in md and "USD/shipment" in md


def test_llm_failures_are_reported_not_hidden():
    from tradedoccheck.llm import LLMError

    class Down(OneShotLLM):
        def complete(self, system, prompt, json_mode=False):
            raise LLMError("HTTP 429: quota")

    r = evaluate("llm_only", load_cases(SAMPLES), Down())
    assert len(r["llm_errors"]) == 5 and "429" in r["llm_errors"][0]
    assert "NOT valid" in to_markdown([r], "down", (None, None))
