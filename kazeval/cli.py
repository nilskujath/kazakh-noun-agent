"""Command line: `python -m kazeval <command>`."""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from . import build_data, metrics, predictors, trace
from .data import RESULTS, load_split, to_items

RUNS = RESULTS / "runs"
SPLITS = ("dev", "test", "nonce")
BASELINES = (
    [("copy", None), ("rules", None)]
    + [("suffix_table", f"seed_{k}") for k in (10, 25, 100, "all")]
    + [(f"rule_table:{g}", "seed_25") for g in ("none", "expert", "reference")]
)


def _file(name):
    safe = re.sub(r"[^\w.\-\[\]]+", "_", name)
    return RUNS / f"{safe}.json"


def _load(name):
    """One file per system: {"system", "splits": {split: result}, "process"}."""
    path = _file(name)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"system": name, "splits": {}}


def _store(record):
    RUNS.mkdir(parents=True, exist_ok=True)
    _file(record["system"]).write_text(
        json.dumps(record, ensure_ascii=False), encoding="utf-8"
    )


def _save(split, name, rows, runs, extra=None):
    result = metrics.score_runs(rows, runs)
    result.update(
        {"system": name, "split": split, **(extra or {}), "predictions": runs}
    )
    record = _load(name)
    record["splits"][split] = result
    _store(record)
    return result


def _predictions(name, split):
    record = _load(name)
    if split not in record["splits"]:
        raise KeyError(f"no result for `{name}` on {split}")
    return record["splits"][split]["predictions"][0]


def _show(r):
    info = r["runs"]
    print(
        f'{r["system"]} on {r["split"]}: {100 * r["accuracy"]:.2f}% '
        f'(95% CI {100 * r["ci95"][0]:.2f} to {100 * r["ci95"][1]:.2f}), '
        f'full paradigms {100 * r["paradigm_accuracy"]:.1f}%, {r["n_items"]} items'
    )
    if info["n"] > 1:
        print(
            f'  {info["n"]} runs: std {100 * info["std"]:.2f}, stability {100 * info["stability"]:.1f}%, '
            f'right in all runs {100 * info["all_runs_correct"]:.1f}%'
        )
    if r["errors"]:
        print("  errors: " + ", ".join(f"{k} {v:g}" for k, v in r["errors"].items()))
    if "llm_usage" in r:
        print(f'  usage: {r["llm_usage"]}')


def _save_process(name, files):
    summary = trace.summarise_runs([trace.read_trace(p) for p in files])
    summary["system"] = name
    record = _load(name)
    record["process"] = summary
    _store(record)
    m = summary["mean"]
    print(
        f'process of {name}: {m["iterations"]:g} iterations, {m["llm_calls"]:g} model calls, '
        f'{m["tool_calls"]:g} tool calls ({100 * m["tool_failure_rate"]:.0f}% failed), {m["tokens"]:g} tokens'
    )


def cmd_prepare(_):
    for name, (lemmas, items) in build_data.build().items():
        print(f"{name}: {lemmas} lemmas, {items} items")


def cmd_run(args):
    rows = {s: load_split(s) for s in args.split}
    if args.limit:  # quick check on the first lemmas only
        for s in args.split:
            keep = set(list(dict.fromkeys(r["lemma"] for r in rows[s]))[: args.limit])
            rows[s] = [r for r in rows[s] if r["lemma"] in keep]
    preds = {s: [] for s in args.split}
    usage, traces, raw, name = Counter(), [], {}, args.name
    for run in range(args.runs):
        system = predictors.build(
            args.system, shots=args.shots, seed=args.seed, run=run
        )
        name = args.name or system.name + (
            f"[first {args.limit}]" if args.limit else ""
        )
        for s in args.split:
            preds[s].append(system.predict(to_items(rows[s])))
        if hasattr(system, "client"):
            usage.update(system.client.usage)
            raw[run] = system.raw
        if getattr(system, "trace_path", None):
            traces.append(system.trace_path)
    extra = {"llm_usage": dict(usage), "responses": raw} if usage else {}
    for s in args.split:
        _show(_save(s, name, rows[s], preds[s], extra))
    if traces:
        _save_process(name, traces)


def cmd_score(args):
    rows = load_split(args.split)
    runs = [
        predictors.FilePredictor(p).predict(to_items(rows)) for p in args.predictions
    ]
    _show(_save(args.split, args.name or Path(args.predictions[0]).stem, rows, runs))


def cmd_trace(args):
    _save_process(args.name or Path(args.traces[0]).stem, args.traces)


def cmd_errors(args):
    rows = load_split(args.split)
    preds = _predictions(args.system, args.split)
    paradigms = defaultdict(dict)
    for r in rows:
        paradigms[r["lemma"]][(r["number"], r["case"])] = r["form"]
    wrong = [
        (r, p)
        for r, p in zip(rows, preds)
        if not metrics.is_trivial(r) and not metrics.is_correct(r, p)
    ]
    for r, p in wrong[: args.limit]:
        kind = metrics.error_category(r, p, paradigms[r["lemma"]])
        print(
            f'{r["lemma"]:<16}{r["number"]}.{r["case"]:<5} gold {r["form"]:<22} got {p:<22} {kind} {r["tags"]}'
        )
    print(f"{len(wrong)} wrong items (first run), {min(len(wrong), args.limit)} shown")


def cmd_compare(args):
    rows = load_split(args.split)
    a, b = _predictions(args.a, args.split), _predictions(args.b, args.split)
    r = metrics.compare(rows, a, b)
    print(
        f'{args.b} minus {args.a}: {100 * r["difference"]:+.2f} points '
        f'(95% CI {100 * r["ci95"][0]:+.2f} to {100 * r["ci95"][1]:+.2f}), p = {r["p"]:.3f}; '
        f'only A right: {r["only_a"]}, only B right: {r["only_b"]}'
    )


def _pct(cell):
    return f'{100 * cell["accuracy"]:.1f}' if cell else ""


def cmd_report(_):
    for (
        spec,
        seed,
    ) in BASELINES:  # model-free baselines are cheap, so always refresh them
        system = predictors.build(spec, seed=seed)
        for s in SPLITS:
            rows = load_split(s)
            _save(s, system.name, rows, [system.predict(to_items(rows))])
    results = defaultdict(list)
    for path in sorted(RUNS.glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        for split, r in record["splits"].items():
            results[split].append(r)
        if "process" in record:
            results["process"].append(record["process"])

    out = [
        "# Results",
        "",
        "Exact match in %, SG.NOM excluded. CI: 95% bootstrap over lemmas. "
        "Hard = lemmas with a spelling or harmony tag.",
        "",
    ]
    for s in SPLITS:
        runs = sorted(results[s], key=lambda r: r["accuracy"])
        many = any(r["runs"]["n"] > 1 for r in runs)
        head = (
            ["System", "Acc.", "95% CI"]
            + (["Runs", "Std", "Stable"] if many else [])
            + ["Paradigms", "Easy", "Hard", "SG", "PL"]
        )
        out += [
            f"## {s} ({runs[0]['n_lemmas']} lemmas, {runs[0]['n_items']} items)",
            "",
            "| " + " | ".join(head) + " |",
            "|" + "---|" * len(head),
        ]
        for r in runs:
            i = r["runs"]
            cells = [
                r["system"],
                f'{100 * r["accuracy"]:.1f}',
                f'{100 * r["ci95"][0]:.1f} to {100 * r["ci95"][1]:.1f}',
            ]
            if many:
                cells += [
                    str(i["n"]),
                    f'{100 * i["std"]:.1f}',
                    f'{100 * i["stability"]:.1f}',
                ]
            cells += [
                f'{100 * r["paradigm_accuracy"]:.1f}',
                _pct(r["hard"].get("easy")),
                _pct(r["hard"].get("hard")),
                _pct(r["by_number"].get("SG")),
                _pct(r["by_number"].get("PL")),
            ]
            out.append("| " + " | ".join(cells) + " |")
        out.append("")

    if results["process"]:
        out += [
            "## Process (means over runs)",
            "",
            "| System | Runs | Iterations | Model calls | Tool calls | Failed | Tokens | Rules | Seed acc. first / best / final |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for p in results["process"]:
            m = p["mean"]
            acc = " / ".join(
                f"{100 * m[k]:.1f}"
                for k in (
                    "seed_accuracy_first",
                    "seed_accuracy_best",
                    "seed_accuracy_final",
                )
                if k in m
            )
            out.append(
                f'| {p["system"]} | {p["n_runs"]} | {m["iterations"]:g} | {m["llm_calls"]:g} | {m["tool_calls"]:g} | '
                f'{100 * m["tool_failure_rate"]:.0f}% | {m["tokens"]:g} | {m.get("rules_final", "")} | {acc} |'
            )
        out.append("")

    out += _iterations()

    for s in ("test", "nonce"):
        runs = sorted(results[s], key=lambda r: r["accuracy"])
        rules = sorted({k for r in runs for k in r["by_rule"]})
        out += [
            f"## Accuracy per reference rule, {s}",
            "",
            "| Rule | n | " + " | ".join(r["system"] for r in runs) + " |",
            "|---|---|" + "---|" * len(runs),
        ]
        for rule in rules:
            n = max(r["by_rule"].get(rule, {"n": 0})["n"] for r in runs)
            out.append(
                f"| {rule} | {n} | "
                + " | ".join(_pct(r["by_rule"].get(rule)) for r in runs)
                + " |"
            )
        cats = sorted({e for r in runs for e in r["errors"]})
        out += [
            "",
            f"## Error types, {s} (wrong items per run)",
            "",
            "| System | " + " | ".join(cats) + " |",
            "|---|" + "---|" * len(cats),
        ]
        out += [
            f'| {r["system"]} | '
            + " | ".join(f'{r["errors"].get(c, 0):g}' for c in cats)
            + " |"
            for r in runs
        ]
        out.append("")
    (RESULTS / "summary.md").write_text("\n".join(out), encoding="utf-8")
    _plot(results)
    print("\n".join(out[: out.index("## Accuracy per reference rule, test")]))
    print("full report: results/summary.md, plot: results/accuracy.png")


def _iterations():
    """Every hypothesis the agent tested, with two accuracies.

    Held out on the seed (what the agent saw) and on dev.
    """
    from agent import rules

    dev = load_split("dev")
    out = []
    for path in sorted(rules.RULE_FILES.glob("*_run[0-9]*.json")):
        file = rules.load(path)
        seed = rules.load_seed(file["seed_lemmas"])
        out += [
            f"## Iterations of {path.stem}",
            "",
            "| Test | Back | Front | Classes | Seed, held out | Dev |",
            "|---|---|---|---|---|---|",
        ]
        for i, h in enumerate(file["history"] + [file], start=1):
            learned = rules.learn(seed, h)
            accuracy = metrics.score(
                dev,
                [
                    rules.inflect(learned, r["lemma"], r["number"], r["case"])
                    for r in dev
                ],
            )["accuracy"]
            step = i if i <= len(file["history"]) else "saved"
            out.append(
                f'| {step} | {h["back_vowels"]} | {h["front_vowels"]} | {" ".join(h["classes"])} | '
                f'{100 * h["held_out_accuracy"]:.1f} | {100 * accuracy:.1f} |'
            )
        out += ["", f'Notes of the agent: {file["notes"]}', ""]
    return out


def _plot(results):
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed: no plots")
        return
    n = max(len(results[s]) for s in SPLITS)
    fig, axes = plt.subplots(1, 3, figsize=(15, 0.4 * n + 1.5), sharey=True)
    order = [r["system"] for r in sorted(results["test"], key=lambda r: r["accuracy"])]
    for ax, s in zip(axes, SPLITS):
        by_name = {r["system"]: r for r in results[s]}
        runs = [by_name[name] for name in order if name in by_name]
        acc = [100 * r["accuracy"] for r in runs]
        err = [
            [100 * (r["accuracy"] - r["ci95"][0]) for r in runs],
            [100 * (r["ci95"][1] - r["accuracy"]) for r in runs],
        ]
        ax.barh([r["system"] for r in runs], acc, xerr=err, color="#4878a8", capsize=3)
        for i, v in enumerate(acc):
            ax.text(
                1.5,
                i,
                f"{v:.1f}",
                va="center",
                fontsize=8,
                color="white" if v > 10 else "black",
            )
        ax.set_xlim(0, 100)
        ax.set_title(s)
        ax.set_xlabel("exact match (%)")
    fig.tight_layout()
    fig.savefig(RESULTS / "accuracy.png", dpi=150)
    plt.close(fig)
    curves = [
        (p["system"], i, run["curve"])
        for p in results["process"]
        for i, run in enumerate(p["runs"])
        if run["curve"]
    ]
    if curves:
        fig, ax = plt.subplots(figsize=(7, 4))
        for name, i, curve in curves:
            ax.plot(
                [x for x, _ in curve],
                [100 * y for _, y in curve],
                marker="o",
                markersize=3,
                label=f"{name}, run {i}",
            )
        ax.set_xlabel("iteration")
        ax.set_ylabel("accuracy of the rules on the seed (%)")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(RESULTS / "induction.png", dpi=150)
        plt.close(fig)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="kazeval")
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name, func, help):
        p = sub.add_parser(name, help=help)
        p.set_defaults(func=func)
        return p

    add("prepare", cmd_prepare, "rebuild the data files from data/kaz.noun.tsv")
    p = add("run", cmd_run, "run a system and score it")
    p.add_argument(
        "system",
        help="copy | rules | suffix_table | rule_table:<grouping> | llm:<model> | agent:<model> | file:<csv>",
    )
    p.add_argument("--split", nargs="+", default=["dev"])
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("--shots", type=int, default=0, help="few-shot lemmas for llm")
    p.add_argument("--seed", help="seed split, e.g. seed_25")
    p.add_argument("--limit", type=int, help="only the first N lemmas (quick check)")
    p.add_argument("--name")
    p = add(
        "score",
        cmd_score,
        "score prediction CSVs (id, prediction); several files = several runs",
    )
    p.add_argument("predictions", nargs="+")
    p.add_argument("--split", default="dev")
    p.add_argument("--name")
    p = add("trace", cmd_trace, "process metrics from trace files (one per run)")
    p.add_argument("traces", nargs="+")
    p.add_argument("--name")
    p = add("errors", cmd_errors, "list the wrong items of a scored system")
    p.add_argument("system")
    p.add_argument("--split", default="dev")
    p.add_argument("--limit", type=int, default=40)
    p = add("compare", cmd_compare, "significance test between two scored systems")
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--split", default="test")
    add(
        "report",
        cmd_report,
        "refresh the baselines, write results/summary.md and plots",
    )

    args = parser.parse_args(argv)
    try:
        args.func(args)
    except (FileNotFoundError, KeyError, ValueError, RuntimeError) as error:
        sys.exit(f"error: {error}")
