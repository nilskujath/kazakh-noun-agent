"""Build seed, dev, test, nonce and the review list from the raw UniMorph file.

Run with `python -m kazeval prepare`.
The random seed is fixed, so the result is always the same.
"""

import csv
import random
from collections import defaultdict

from . import grammar
from .data import DATA, read_csv
from .grammar import CASES, NUMBERS

RANDOM_SEED = 20261204
TEST_LEMMAS = 500
DEV_LEMMAS = 250
NONCE_PER_GROUP = 9

COLUMNS = (
    "id",
    "lemma",
    "number",
    "case",
    "form",
    "alt_form",
    "final_class",
    "harmony",
    "paradigm",
    "tags",
)
SEED_COLUMNS = (
    "id",
    "lemma",
    "number",
    "case",
    "form",
)  # the agent sees the seed: no labels from our grammar
REVIEW_COLUMNS = ("lemma", "number", "case", "form", "rule_form", "tags")

SINGULAR_SLOTS = {("SG", case) for case in CASES}
ALL_SLOTS = {(number, case) for number in NUMBERS for case in CASES}


def build():
    """Write all data files. Returns {file: (number of lemmas, number of forms)}."""
    nouns = clean_nouns()
    rows = {lemma: make_rows(lemma, forms) for lemma, forms in nouns.items()}

    sizes = {}
    for name, lemmas in split_lemmas(rows).items():
        split_rows = [row for lemma in lemmas for row in rows[lemma]]
        write_csv(
            f"{name}.csv", split_rows, SEED_COLUMNS if name == "seed" else COLUMNS
        )
        sizes[name] = (len(lemmas), len(split_rows))

    nonce_stems = make_nonce_stems(real_words=set(read_unimorph()))
    nonce_rows = [row for stem in nonce_stems for row in make_nonce_rows(stem)]
    write_csv("nonce.csv", nonce_rows, COLUMNS)
    sizes["nonce"] = (len(nonce_stems), len(nonce_rows))

    write_csv("review.csv", rule_mismatches(rows), REVIEW_COLUMNS)
    return sizes


def write_csv(name, rows, columns):
    with open(DATA / name, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, columns, extrasaction="ignore", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


# --- 1. read and clean ---


def read_unimorph():
    """{lemma: {(number, case): [forms]}}.

    Skips labels outside our 14 slots.
    """
    slot_of_label = {f"N;{case};{number}": (number, case) for number, case in ALL_SLOTS}
    nouns = defaultdict(lambda: defaultdict(list))
    with open(DATA / "kaz.noun.tsv", encoding="utf-8") as file:
        for line in file:
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 3 or fields[2] not in slot_of_label:
                continue
            lemma, form, label = fields
            forms = nouns[lemma][slot_of_label[label]]
            if form not in forms:
                forms.append(form)
    return nouns


def clean_nouns():
    """{lemma: {(number, case): form}}.

    Keeps nouns with one form per slot and a complete singular or full table.
    """
    excluded = {row["lemma"] for row in read_csv(DATA / "exclusions.csv")}
    nouns = {}
    for lemma, slots in read_unimorph().items():
        one_form_each = all(len(forms) == 1 for forms in slots.values())
        complete = set(slots) in (SINGULAR_SLOTS, ALL_SLOTS)
        if lemma not in excluded and one_form_each and complete:
            nouns[lemma] = {slot: forms[0] for slot, forms in slots.items()}
    return nouns


# --- 2. one row per form ---


def make_rows(lemma, forms):
    # Nouns in м: UniMorph has -дан in the ablative, the grammar says -нан.
    # We accept both.
    disputed = lemma.endswith("м") and forms[("SG", "ABL")] == lemma + "дан"
    tags = difficulty_tags(lemma, forms, disputed)
    rows = []
    for number in NUMBERS:
        for case in CASES:
            if (number, case) in forms:
                rows.append(
                    {
                        "id": f"{lemma}|{number}|{case}",
                        "lemma": lemma,
                        "number": number,
                        "case": case,
                        "form": forms[(number, case)],
                        "alt_form": (
                            lemma + "нан"
                            if disputed and (number, case) == ("SG", "ABL")
                            else ""
                        ),
                        "final_class": grammar.final_class(lemma),
                        "harmony": grammar.harmony(lemma),
                        "paradigm": (
                            "full" if len(forms) == len(ALL_SLOTS) else "sg_only"
                        ),
                        "tags": "|".join(tags),
                    }
                )
    return rows


def difficulty_tags(lemma, forms, disputed):
    """Why a noun may be hard, for the results per group."""
    letters = lemma.lower()
    vowels_are_back = {
        letter in grammar.BACK for letter in letters if letter in grammar.VOWELS
    }
    wrong_slots = [
        slot for slot, form in forms.items() if grammar.inflect(lemma, *slot) != form
    ]
    if disputed:
        wrong_slots.remove(("SG", "ABL"))

    tags = []
    if grammar.is_ambiguous(lemma):
        tags.append("ambiguous_letter")
    if set(letters) & set("вфхһцчщьъэё") or letters[-1] in "бвгд":
        tags.append("loan_spelling")
    if len(vowels_are_back) == 2:  # both back and front vowels
        tags.append("mixed_harmony")
    if " " in lemma or "-" in lemma:
        tags.append("multiword")
    if wrong_slots:
        tags.append("rule_mismatch")
    if disputed:
        tags.append("disputed_gold")
    return tags


def rule_mismatches(rows):
    """The forms where UniMorph and our grammar disagree, for a person to check."""
    checked = [
        {**row, "rule_form": grammar.inflect(row["lemma"], row["number"], row["case"])}
        for lemma_rows in rows.values()
        for row in lemma_rows
    ]
    return [row for row in checked if row["rule_form"] != row["form"]]


# --- 3. split by lemma ---


def split_lemmas(rows):
    """Give every lemma to test, dev or seed.

    Similar nouns are spread evenly over the three.
    """
    rng = random.Random(RANDOM_SEED)
    groups = defaultdict(list)
    for lemma in sorted(rows):
        first = rows[lemma][0]
        groups[
            (
                first["final_class"],
                first["harmony"],
                first["paradigm"],
                bool(first["tags"]),
            )
        ].append(lemma)

    test, dev, seed = [], [], []
    # How many lemmas each split should get next. The rounding rest carries over.
    test_due = dev_due = 0.0
    for key in sorted(groups):
        lemmas = groups[key]
        rng.shuffle(lemmas)
        test_due += len(lemmas) * TEST_LEMMAS / len(rows)
        dev_due += len(lemmas) * DEV_LEMMAS / len(rows)
        n_test = min(len(lemmas), round(test_due))
        n_dev = min(len(lemmas) - n_test, round(dev_due))
        test_due -= n_test
        dev_due -= n_dev
        test += lemmas[:n_test]
        dev += lemmas[n_test : n_test + n_dev]
        seed += lemmas[n_test + n_dev :]
    return {"test": test, "dev": dev, "seed": order_seed(seed, rows, rng)}


def order_seed(lemmas, rows, rng):
    """Take one lemma per sound group in turn.

    So already the first 25 cover all groups.
    """
    rng.shuffle(lemmas)
    groups = defaultdict(list)
    for lemma in lemmas:
        first = rows[lemma][0]
        groups[(first["final_class"], first["harmony"])].append(lemma)
    order = sorted(groups)
    rng.shuffle(order)

    ordered = []
    for turn in range(max(len(group) for group in groups.values())):
        ordered += [groups[key][turn] for key in order if turn < len(groups[key])]
    return ordered


# --- 4. invented nouns ---

NONCE_LETTERS = {
    "back": {"consonants": "бджзқмнстш", "first_vowel": "аоұы", "later_vowels": "аы"},
    "front": {"consonants": "бджзкмнстш", "first_vowel": "әөүеі", "later_vowels": "еі"},
}
NONCE_ENDINGS = {
    "back": ([""], "рй", "л", "мнң", "зж", "птсшқ"),
    "front": ([""], "рй", "л", "мнң", "зж", "птсшк"),
}


def make_nonce_stems(real_words):
    """The same number of invented stems for each harmony and type of final sound."""
    rng = random.Random(RANDOM_SEED + 1)
    stems = []
    for harmony in ("back", "front"):
        for endings in NONCE_ENDINGS[harmony]:
            group = set()
            while len(group) < NONCE_PER_GROUP:
                stem = random_stem(rng, NONCE_LETTERS[harmony], endings)
                if stem not in real_words:
                    group.add(stem)
            stems += sorted(group)
    return stems


def random_stem(rng, letters, endings):
    """Two or three syllables (consonant + vowel), then an ending."""
    stem = ""
    for syllable in range(rng.choice((2, 2, 3))):
        vowels = letters["first_vowel"] if syllable == 0 else letters["later_vowels"]
        stem += rng.choice(letters["consonants"]) + rng.choice(vowels)
    return stem + rng.choice(endings)


def make_nonce_rows(stem):
    """The correct forms come from our grammar: no source lists invented words."""
    forms = {
        (number, case): grammar.inflect(stem, number, case)
        for number, case in ALL_SLOTS
    }
    return [{**row, "tags": "nonce"} for row in make_rows(stem, forms)]
