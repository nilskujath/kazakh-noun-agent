"""Trace file of an agent run (JSON lines) and process metrics from it.

tracer = Tracer("results/traces/agent_run0.jsonl")
tracer.next_iteration()
tracer.llm_call("qwen3:8b", prompt_tokens=812, completion_tokens=96)
tracer.tool_call("test_rule", ok=True, input=..., output=...)
tracer.rule_update(rules_count=7, seed_accuracy=0.83)
"""

import json
import time
from collections import Counter
from pathlib import Path

TYPES = ("llm_call", "tool_call", "rule_update", "error", "note")


class Tracer:
    def __init__(self, path, run=0):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("", encoding="utf-8")
        self.run = run
        self.iteration = 0

    def next_iteration(self):
        self.iteration += 1
        return self.iteration

    def log(self, type, **fields):
        if type not in TYPES:
            raise ValueError(f"unknown event type `{type}`")
        event = {
            "ts": round(time.time(), 3),
            "run": self.run,
            "iteration": self.iteration,
            "type": type,
        }
        event.update({k: v for k, v in fields.items() if v is not None})
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(event, ensure_ascii=False, default=str) + "\n")

    def llm_call(self, name, prompt_tokens=0, completion_tokens=0, ok=True, **fields):
        self.log(
            "llm_call",
            name=name,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            ok=ok,
            **fields,
        )

    def tool_call(self, name, ok=True, **fields):
        self.log("tool_call", name=name, ok=ok, **fields)

    def rule_update(self, rules_count, seed_accuracy=None, **fields):
        self.log(
            "rule_update",
            rules_count=rules_count,
            seed_accuracy=seed_accuracy,
            **fields,
        )

    def error(self, message, **fields):
        self.log("error", message=message, ok=False, **fields)

    def note(self, message, **fields):
        self.log("note", message=message, **fields)


def read_trace(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def summarise(events):
    """Process metrics of one run."""
    llm = [e for e in events if e["type"] == "llm_call"]
    tools = [e for e in events if e["type"] == "tool_call"]
    updates = [e for e in events if e["type"] == "rule_update"]
    stamps = [e["ts"] for e in events if "ts" in e]
    last_ok = max((i for i, e in enumerate(events) if e.get("ok") is True), default=-1)
    curve = [
        (e["iteration"], e["seed_accuracy"])
        for e in updates
        if e.get("seed_accuracy") is not None
    ]
    accs = [a for _, a in curve]
    counts = [e["rules_count"] for e in updates]
    failed = sum(e.get("ok") is False for e in tools)
    return {
        "iterations": max((e.get("iteration", 0) for e in events), default=0),
        "llm_calls": len(llm),
        "tool_calls": len(tools),
        "tool_calls_by_name": dict(Counter(e.get("name", "?") for e in tools)),
        "tool_failure_rate": failed / len(tools) if tools else 0.0,
        "failures": sum(e.get("ok") is False for e in events),
        "failures_recovered": sum(
            e.get("ok") is False and i < last_ok for i, e in enumerate(events)
        ),
        "tokens": sum(
            e.get("prompt_tokens", 0) + e.get("completion_tokens", 0) for e in llm
        ),
        "seconds": round(max(stamps) - min(stamps), 1) if stamps else 0.0,
        "rules_final": counts[-1] if counts else None,
        "seed_accuracy_first": accs[0] if accs else None,
        "seed_accuracy_best": max(accs) if accs else None,
        "seed_accuracy_final": accs[-1] if accs else None,
        "regressions": sum(b < a for a, b in zip(accs, accs[1:])),
        "curve": curve,
    }


def summarise_runs(traces):
    """Mean of the numeric process metrics over runs, plus the single runs."""
    runs = [summarise(t) for t in traces]
    mean = {}
    for key in runs[0]:
        values = [r[key] for r in runs]
        if all(isinstance(v, (int, float)) for v in values):
            mean[key] = round(sum(values) / len(values), 4)
    return {"n_runs": len(runs), "mean": mean, "runs": runs}
