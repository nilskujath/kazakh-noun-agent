"""The rule file: what the agent writes, and how it turns into inflected forms.

A hypothesis groups letters: which vowels are back or front, and which stem-final
letters behave alike. The suffixes are then counted from the seed under that
grouping. The plural suffix comes first, the case suffix follows the plural base.
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

from kazeval.data import DATA, RESULTS, read_csv

RULE_FILES = RESULTS / "rule_files"
ALPHABET = "аәбвгғдеёжзийкқлмнңоөпрстуұүфхһцчшщъыіьэюя"
NO_GROUPS = {"back_vowels": "", "front_vowels": "", "classes": []}


def load_seed(k=25):
    """The first k seed lemmas as rows of lemma, number, case, form."""
    rows = read_csv(DATA / "seed.csv")
    keep = set(list(dict.fromkeys(r["lemma"] for r in rows))[:k])
    return [r for r in rows if r["lemma"] in keep]


def harmony(word, hypothesis):
    """`back` or `front`, decided by the last vowel that the hypothesis knows."""
    for letter in reversed(word.lower()):
        if letter in hypothesis["back_vowels"]:
            return "back"
        if letter in hypothesis["front_vowels"]:
            return "front"
    return "unknown"


def final_class(word, hypothesis):
    """The class of the last letter. A letter without a class stands for itself."""
    last = word.lower()[-1]
    return next((letters for letters in hypothesis["classes"] if last in letters), last)


def _contexts(base, hypothesis):
    """Rule contexts from specific to general: (harmony, class), (harmony), ()."""
    h = harmony(base, hypothesis)
    return [h, final_class(base, hypothesis)], [h], []


def _examples(seed):
    """(slot, base, form) for every seed form.

    slot is `PL` or a case, base is what the suffix attaches to.
    """
    paradigms = defaultdict(dict)
    for r in seed:
        paradigms[r["lemma"]][(r["number"], r["case"])] = r["form"]
    for lemma, forms in paradigms.items():
        plural = forms.get(("PL", "NOM"))
        if plural:
            yield "PL", lemma, plural
        for (number, case), form in forms.items():
            if case != "NOM":
                yield case, lemma if number == "SG" else plural, form


def learn(seed, hypothesis):
    """Count the seed suffixes under a hypothesis.

    Returns the hypothesis plus its suffix rules.
    """
    counts = defaultdict(Counter)
    for slot, base, form in _examples(seed):
        if form.startswith(base):
            for context in _contexts(base, hypothesis):
                counts[(slot, *context)][form[len(base) :]] += 1
    suffixes = []
    for (slot, *context), found in sorted(counts.items()):
        suffix, support = found.most_common(1)[0]
        suffixes.append(
            {
                "slot": slot,
                "context": context,
                "suffix": suffix,
                "support": support,
                "against": sum(found.values()) - support,
            }
        )
    return {**hypothesis, "suffixes": suffixes}


def _suffix(rules, slot, base):
    table = {(s["slot"], *s["context"]): s["suffix"] for s in rules["suffixes"]}
    for context in _contexts(base, rules):
        if (slot, *context) in table:
            return table[(slot, *context)]
    return ""


def inflect(rules, lemma, number, case):
    base = lemma + _suffix(rules, "PL", lemma) if number == "PL" else lemma
    return base if case == "NOM" else base + _suffix(rules, case, base)


def errors(rules, rows):
    """The rows that the rules get wrong, as (lemma, slot, expected, got)."""
    out = []
    for r in rows:
        got = inflect(rules, r["lemma"], r["number"], r["case"])
        if got != r["form"]:
            out.append((r["lemma"], f'{r["number"]}.{r["case"]}', r["form"], got))
    return out


def held_out_accuracy(seed, hypothesis):
    """Leave one lemma out: learn from the others, predict its forms.

    This tests the rules, not memory.
    """
    wrong, total = [], 0
    for lemma in dict.fromkeys(r["lemma"] for r in seed):
        rules = learn([r for r in seed if r["lemma"] != lemma], hypothesis)
        rows = [
            r
            for r in seed
            if r["lemma"] == lemma and (r["number"], r["case"]) != ("SG", "NOM")
        ]
        wrong += errors(rules, rows)
        total += len(rows)
    return 1 - len(wrong) / total, wrong


def save(rules, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(
        json.dumps(rules, ensure_ascii=False, indent=1), encoding="utf-8"
    )


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
