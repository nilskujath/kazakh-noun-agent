"""The agent's tools, served over MCP: `python -m agent.tools`.

The seed is the only data behind them. Every tested hypothesis is appended to the
rule file, so the file is the agent's memory within a run and across runs.
"""

import os
from collections import Counter, defaultdict

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from agent import rules

SEED_LEMMAS = int(os.environ.get("KAZ_SEED", 25))
SEED = rules.load_seed(SEED_LEMMAS)
RULE_FILE = os.environ.get("KAZ_RULE_FILE", rules.RULE_FILES / "manual.json")
SLOTS = ("PL", "GEN", "DAT", "ACC", "LOC", "ABL", "INST")
VOWEL_LETTERS = "аәеиоөуұүыіэюя"
server = MCPServer("kazakh-noun-rules", log_level="WARNING")

# What the model reads about each tool. The results depend on this exact text.
SHOW_PARADIGMS = (
    "Show all forms of up to 4 seed nouns. "
    "With an empty list: the list of seed nouns."
)
TEST_HYPOTHESIS = (
    "Test a grouping of letters on the seed. "
    "Each noun is held out once and predicted from the others.\n\n"
    "idea: one sentence on what you changed and why.\n"
    "back_vowels, front_vowels: the vowels that decide the suffix vowel, "
    "each as one string of letters.\n"
    "classes: groups of stem-final letters that take the same suffixes, "
    "each group as one string of several\n"
    'letters (format: ["xyz", "pq"]). A letter can be in one class only: '
    "it stays in the first one that\n"
    "names it. Leave out letters you are not sure about: "
    "they are treated one by one.\n"
    "Returns the accuracy and the kinds of wrong forms.\n"
)
SAVE_RULE_FILE = (
    "Save the final rule file: the grouping (same arguments as test_hypothesis), "
    "the suffix rules\n"
    "counted from the seed under it, and your notes on what you found "
    "(rules, edge cases, doubts)."
)


def _rule_file():
    return rules.load(RULE_FILE) if os.path.exists(RULE_FILE) else {"history": []}


def _hypothesis(back_vowels, front_vowels, classes):
    """Clean the letter groups. A letter keeps its first class.

    A ToolError tells the model what to fix.
    """
    groups = [back_vowels, front_vowels, *classes]
    groups = [
        "".join(dict.fromkeys(g.lower().replace(" ", "").replace(",", "")))
        for g in groups
    ]
    unknown = set("".join(groups)) - set(rules.ALPHABET)
    if unknown:
        raise ToolError(f"not Kazakh letters: {' '.join(sorted(unknown))}")
    if set(groups[0]) & set(groups[1]):
        raise ToolError(
            f"vowels both back and front: {' '.join(sorted(set(groups[0]) & set(groups[1])))}"
        )
    classes, seen = [], set()
    for group in groups[2:]:
        group = "".join(letter for letter in group if letter not in seen)
        seen.update(group)
        if group:
            classes.append(group)
    return {"back_vowels": groups[0], "front_vowels": groups[1], "classes": classes}


@server.tool(description=SHOW_PARADIGMS)
def show_paradigms(lemmas: list[str]) -> str:
    """Show the forms of the given seed nouns."""
    names = list(dict.fromkeys(r["lemma"] for r in SEED))
    if not lemmas:
        return "Seed nouns: " + ", ".join(names)
    missing = [lemma for lemma in lemmas if lemma not in names]
    if missing:
        raise ToolError(
            f"not in the seed: {', '.join(missing)}. The seed nouns are: {', '.join(names)}"
        )
    lines = []
    for lemma in lemmas[:4]:
        forms = [
            f'{r["number"]}.{r["case"]} {r["form"]}'
            for r in SEED
            if r["lemma"] == lemma
        ]
        lines.append(f"{lemma}: " + ", ".join(forms))
    return "\n".join(lines)


@server.tool()
def suffix_patterns() -> str:
    """Every suffix found in the seed, per slot (PL and the six cases).

    With the last letters and last vowels of the words it attaches to.
    """
    found = defaultdict(lambda: defaultdict(list))
    for slot, base, form in rules._examples(SEED):
        if form.startswith(base):
            found[slot][form[len(base) :]].append(base)
    lines = []
    for slot in SLOTS:
        parts = []
        for suffix, bases in sorted(found[slot].items()):
            finals = "".join(sorted({b[-1] for b in bases}))
            vowels = "".join(
                sorted(
                    {
                        next((ch for ch in reversed(b) if ch in VOWEL_LETTERS), "-")
                        for b in bases
                    }
                )
            )
            parts.append(f"-{suffix} after [{finals}] with last vowel [{vowels}]")
        lines.append(f"{slot}: " + "; ".join(parts))
    return "\n".join(lines)


@server.tool(description=TEST_HYPOTHESIS)
def test_hypothesis(
    idea: str, back_vowels: str, front_vowels: str, classes: list[str]
) -> str:
    """Score a letter grouping on the seed and add it to the history."""
    hypothesis = _hypothesis(back_vowels, front_vowels, classes)
    file = _rule_file()
    for old in file["history"]:
        if all(old[key] == hypothesis[key] for key in hypothesis):
            raise ToolError(
                f"already tested ({100 * old['held_out_accuracy']:.1f}%). Change the grouping: "
                "move the letters with the most errors to another class."
            )
    score, wrong = rules.held_out_accuracy(SEED, hypothesis)
    score = round(score, 4)
    file["history"].append({"idea": idea, **hypothesis, "held_out_accuracy": score})
    rules.save(file, RULE_FILE)
    best = max(h["held_out_accuracy"] for h in file["history"])
    # Count wrong forms by the letter before the suffix: these letters need regrouping.
    count, example = Counter(), {}
    for _, _, gold, got in wrong:
        same = next(
            (i for i, (a, b) in enumerate(zip(gold, got)) if a != b),
            min(len(gold), len(got)),
        )
        count[gold[same - 1]] += 1
        example.setdefault(
            gold[same - 1], f"expected -{gold[same:]}, got -{got[same:]}"
        )
    shown = "; ".join(
        f"after {letter} ({n} forms, e.g. {example[letter]})"
        for letter, n in count.most_common(8)
    )
    hint = (
        ""
        if any(len(c) > 1 for c in hypothesis["classes"])
        else (
            " A class with one letter changes nothing. Put letters that take the same suffixes into one class."
        )
    )
    return (
        f"Tested: classes {' '.join(f'[{c}]' for c in hypothesis['classes'])}. "
        f"Held-out accuracy {100 * score:.1f}% (best so far {100 * best:.1f}%). "
        f"{len(wrong)} wrong forms" + (f": {shown}" if wrong else "") + "." + hint
    )


@server.tool(description=SAVE_RULE_FILE)
def save_rule_file(
    back_vowels: str, front_vowels: str, classes: list[str], notes: str
) -> str:
    """Learn the suffix rules under the final grouping and save them."""
    hypothesis = _hypothesis(back_vowels, front_vowels, classes)
    score = round(rules.held_out_accuracy(SEED, hypothesis)[0], 4)
    learned = rules.learn(SEED, hypothesis)
    rules.save(
        {
            "seed_lemmas": SEED_LEMMAS,
            **learned,
            "notes": notes,
            "held_out_accuracy": score,
            "history": _rule_file()["history"],
        },
        RULE_FILE,
    )
    return f"Saved {len(learned['suffixes'])} suffix rules, held-out accuracy {100 * score:.1f}%."


@server.tool()
def inflect(lemma: str, number: str, case: str) -> str:
    """Inflect a noun with the saved rule file.

    number: SG or PL. case: NOM, GEN, DAT, ACC, LOC, ABL or INST.
    """
    file = _rule_file()
    if "suffixes" not in file:
        raise ToolError("no rule file saved yet: call save_rule_file first")
    return rules.inflect(file, lemma, number.upper(), case.upper())


if __name__ == "__main__":
    server.run()
