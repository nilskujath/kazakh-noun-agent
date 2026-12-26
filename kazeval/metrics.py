"""Scores. Headline: exact match over all slots except SG.NOM (form = lemma).

A disputed gold item also accepts its `alt_form`. Confidence intervals
resample lemmas, since the forms of one lemma are not independent.
"""

import random
from collections import Counter, defaultdict

from . import grammar
from .data import normalise

BOOTSTRAP_RUNS = 2000
BOOTSTRAP_SEED = 7
GROUPS = (
    "hard",
    "by_slot",
    "by_number",
    "by_case",
    "by_final_class",
    "by_tag",
    "by_rule",
)

# Suffix letters that alternate with harmony, with the stem-final class, or with both.
_HARMONY = str.maketrans("аеыіқкғг", "AAIIKKGG")
_CONS = str.maketrans("лдтнғқгкмбп", "DDDDQQqqMMM")
_BOTH = str.maketrans("аеыілдтнғқгкмбп", "AAIIDDDDXXXXMMM")


def is_correct(row, prediction):
    pred = normalise(prediction)
    return pred == normalise(row["form"]) or (
        bool(row.get("alt_form")) and pred == normalise(row["alt_form"])
    )


def is_trivial(row):
    return row["number"] == "SG" and row["case"] == "NOM"


def is_hard(row):
    return bool(
        set(row["tags"].split("|")) - {"", "nonce", "disputed_gold", "multiword"}
    )


def error_category(row, prediction, paradigm):
    """Type of a wrong prediction. `paradigm`: slot -> gold form of the same lemma."""
    pred, gold, lemma = (
        normalise(prediction),
        normalise(row["form"]),
        normalise(row["lemma"]),
    )
    if not pred:
        return "empty"
    if pred == lemma:
        return "copy_lemma"
    if any(
        slot != (row["number"], row["case"]) and pred == normalise(f)
        for slot, f in paradigm.items()
    ):
        return "wrong_slot"
    if not pred.startswith(lemma):
        return "stem_changed"
    p, g = pred[len(lemma) :], gold[len(lemma) :]
    if p.translate(_HARMONY) == g.translate(_HARMONY):
        return "harmony"
    if p.translate(_CONS) == g.translate(_CONS):
        return "consonant"
    if p.translate(_BOTH) == g.translate(_BOTH):
        return "harmony+consonant"
    return "other_suffix"


def _acc(flags):
    return sum(flags) / len(flags) if flags else float("nan")


def _ci(by_lemma):
    rng = random.Random(BOOTSTRAP_SEED)
    lemmas = list(by_lemma)
    stats = []
    for _ in range(BOOTSTRAP_RUNS):
        sample = [
            f for lemma in rng.choices(lemmas, k=len(lemmas)) for f in by_lemma[lemma]
        ]
        stats.append(sum(sample) / len(sample))
    stats.sort()
    return [stats[int(0.025 * BOOTSTRAP_RUNS)], stats[int(0.975 * BOOTSTRAP_RUNS) - 1]]


def _group(rows, flags, key):
    buckets = defaultdict(list)
    for row, flag in zip(rows, flags):
        for k in key(row):
            buckets[k].append(flag)
    return {k: {"n": len(v), "accuracy": _acc(v)} for k, v in sorted(buckets.items())}


def score(rows, predictions):
    """All metrics for one run."""
    if len(rows) != len(predictions):
        raise ValueError(f"{len(predictions)} predictions for {len(rows)} items")
    pairs = [(r, p) for r, p in zip(rows, predictions) if not is_trivial(r)]
    main = [r for r, _ in pairs]
    flags = [is_correct(r, p) for r, p in pairs]
    by_lemma, paradigms = defaultdict(list), defaultdict(dict)
    for r, f in zip(main, flags):
        by_lemma[r["lemma"]].append(f)
    for r in rows:
        paradigms[r["lemma"]][(r["number"], r["case"])] = r["form"]
    errors = Counter(
        error_category(r, p, paradigms[r["lemma"]])
        for (r, p), f in zip(pairs, flags)
        if not f
    )
    return {
        "n_items": len(main),
        "n_lemmas": len(by_lemma),
        "accuracy": _acc(flags),
        "ci95": _ci(by_lemma),
        "paradigm_accuracy": _acc([all(v) for v in by_lemma.values()]),
        "hard": _group(main, flags, lambda r: ["hard" if is_hard(r) else "easy"]),
        "by_slot": _group(main, flags, lambda r: [f'{r["number"]}.{r["case"]}']),
        "by_number": _group(main, flags, lambda r: [r["number"]]),
        "by_case": _group(main, flags, lambda r: [r["case"]]),
        "by_final_class": _group(main, flags, lambda r: [r["final_class"]]),
        "by_tag": _group(main, flags, lambda r: [t for t in r["tags"].split("|") if t]),
        "by_rule": _group(
            main, flags, lambda r: grammar.rule_ids(r["lemma"], r["number"], r["case"])
        ),
        "errors": dict(errors.most_common()),
    }


def score_runs(rows, runs):
    """Mean over runs, plus spread and stability (same prediction in every run)."""
    k = len(runs)
    per_run = [score(rows, preds) for preds in runs]
    out = score(rows * k, [p for preds in runs for p in preds])
    accs = [r["accuracy"] for r in per_run]
    mean = sum(accs) / k
    out.update(
        n_items=per_run[0]["n_items"],
        accuracy=mean,
        paradigm_accuracy=sum(r["paradigm_accuracy"] for r in per_run) / k,
        errors={name: round(count / k, 1) for name, count in out["errors"].items()},
    )
    for label in GROUPS:
        for cell in out[label].values():
            cell["n"] //= k
    main = [i for i, r in enumerate(rows) if not is_trivial(r)]
    correct = [[is_correct(rows[i], preds[i]) for preds in runs] for i in main]
    out["runs"] = {
        "n": k,
        "accuracies": accs,
        "std": (sum((a - mean) ** 2 for a in accs) / (k - 1)) ** 0.5 if k > 1 else 0.0,
        "stability": _acc(
            [len({normalise(preds[i]) for preds in runs}) == 1 for i in main]
        ),
        "all_runs_correct": _acc([all(c) for c in correct]),
        "any_run_correct": _acc([any(c) for c in correct]),
    }
    return out


def compare(rows, pred_a, pred_b):
    """Paired bootstrap over lemmas for the accuracy difference B minus A."""
    per_lemma = defaultdict(list)
    for r, a, b in zip(rows, pred_a, pred_b):
        if not is_trivial(r):
            per_lemma[r["lemma"]].append(int(is_correct(r, b)) - int(is_correct(r, a)))
    lemmas = list(per_lemma)
    rng = random.Random(BOOTSTRAP_SEED)
    diffs = []
    for _ in range(BOOTSTRAP_RUNS):
        sample = [
            d for lemma in rng.choices(lemmas, k=len(lemmas)) for d in per_lemma[lemma]
        ]
        diffs.append(sum(sample) / len(sample))
    diffs.sort()
    every = [d for v in per_lemma.values() for d in v]
    tail = min(sum(d <= 0 for d in diffs), sum(d >= 0 for d in diffs)) / BOOTSTRAP_RUNS
    return {
        "difference": sum(every) / len(every),
        "ci95": [
            diffs[int(0.025 * BOOTSTRAP_RUNS)],
            diffs[int(0.975 * BOOTSTRAP_RUNS) - 1],
        ],
        "p": min(1.0, 2 * tail),
        "only_a": every.count(-1),
        "only_b": every.count(1),
    }
