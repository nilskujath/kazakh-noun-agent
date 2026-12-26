"""Reference rules for Kazakh noun inflection (see `docs/reference_grammar.md`).

For evaluation only: the `rules` baseline, the nonce gold forms and the
per-rule breakdown. Never give this module to the agent or to an LLM.
"""

CASES = ("NOM", "GEN", "DAT", "ACC", "LOC", "ABL", "INST")
NUMBERS = ("SG", "PL")

BACK = set("аоұыё")
FRONT = set("әөүеіэ")
VOWELS = BACK | FRONT


def _stem(word):
    return word.lower().rstrip("ьъ")


def harmony(stem):
    """`b` or `f`, decided by the last vowel. `и` counts as front, `у` is skipped."""
    for ch in reversed(_stem(stem)):
        if ch in BACK or ch in "яю":
            return "b"
        if ch in FRONT or ch == "и":
            return "f"
    return "b"


def final_class(stem):
    """Stem-final sound class: V, R, L, N, Z or T."""
    ch = _stem(stem)[-1]
    if ch in VOWELS or ch == "я":
        return "V"
    if ch in "рйуию":  # и, у, ю end in a glide
        return "R"
    if ch == "л":
        return "L"
    if ch in "мнң":
        return "N"
    if ch in "зж":
        return "Z"
    return "T"


def is_ambiguous(stem):
    """True if the spelling does not fix harmony or final class (и, у, ю)."""
    w = _stem(stem)
    if w[-1] in "иую":
        return True
    for ch in reversed(w):
        if ch in VOWELS or ch in "яю":
            return False
        if ch in "иу":
            return True
    return True


def plural(stem):
    onset = {"V": "л", "R": "л", "L": "д", "N": "д", "Z": "д", "T": "т"}[
        final_class(stem)
    ]
    return stem + onset + ("ар" if harmony(stem) == "b" else "ер")


def case_suffix(case, h, k):
    back = h == "b"
    if case == "NOM":
        return ""
    if case == "GEN":
        return ("н" if k in "VN" else "т" if k == "T" else "д") + (
            "ың" if back else "ің"
        )
    if case == "DAT":
        return ("қа" if back else "ке") if k == "T" else ("ға" if back else "ге")
    if case == "ACC":
        return ("н" if k == "V" else "т" if k == "T" else "д") + ("ы" if back else "і")
    if case == "LOC":
        return ("т" if k == "T" else "д") + ("а" if back else "е")
    if case == "ABL":
        return ("н" if k == "N" else "т" if k == "T" else "д") + (
            "ан" if back else "ен"
        )
    if case == "INST":
        return ("б" if k == "Z" else "п" if k == "T" else "м") + "ен"
    raise ValueError(f"unknown case: {case}")


def inflect(lemma, number, case):
    """Stem + number + case, for a regular noun without possessive."""
    if number not in NUMBERS:
        raise ValueError(f"unknown number: {number}")
    base = plural(lemma) if number == "PL" else lemma
    return base + case_suffix(case, harmony(base), final_class(base))


_PLURAL_RULE = {
    "V": "PL-01",
    "R": "PL-01",
    "L": "PL-02",
    "N": "PL-02",
    "Z": "PL-02",
    "T": "PL-03",
}
_CASE_RULE = {
    "NOM": dict.fromkeys("VRLNZT", "NOM-01"),
    "GEN": {
        "V": "GEN-01",
        "N": "GEN-01",
        "R": "GEN-02",
        "L": "GEN-02",
        "Z": "GEN-02",
        "T": "GEN-03",
    },
    "DAT": {
        "V": "DAT-01",
        "R": "DAT-01",
        "L": "DAT-01",
        "N": "DAT-01",
        "Z": "DAT-01",
        "T": "DAT-02",
    },
    "ACC": {
        "V": "ACC-01",
        "R": "ACC-02",
        "L": "ACC-02",
        "N": "ACC-02",
        "Z": "ACC-02",
        "T": "ACC-03",
    },
    "LOC": {
        "V": "LOC-01",
        "R": "LOC-01",
        "L": "LOC-01",
        "N": "LOC-01",
        "Z": "LOC-01",
        "T": "LOC-02",
    },
    "ABL": {
        "V": "ABL-01",
        "R": "ABL-01",
        "L": "ABL-01",
        "Z": "ABL-01",
        "N": "ABL-02",
        "T": "ABL-03",
    },
    "INST": {
        "V": "INST-01",
        "R": "INST-01",
        "L": "INST-01",
        "N": "INST-01",
        "Z": "INST-02",
        "T": "INST-03",
    },
}


def rule_ids(lemma, number, case):
    """IDs of the reference rules that produce this form."""
    ids, base = [], lemma
    if number == "PL":
        ids.append(_PLURAL_RULE[final_class(lemma)])
        base = plural(lemma)
        if case != "NOM":
            ids.append("STR-03")
    ids.append(_CASE_RULE[case][final_class(base)])
    if number == "PL" or case not in ("NOM", "INST"):
        ids.append("VH-back" if harmony(lemma) == "b" else "VH-front")
    return ids
