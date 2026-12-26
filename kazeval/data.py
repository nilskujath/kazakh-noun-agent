"""Read the data files. They are built once by `build_data.py`."""

import csv
import unicodedata
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"


@dataclass(frozen=True)
class Item:
    """One task input, without the gold form."""

    id: str
    lemma: str
    number: str
    case: str


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def load_split(name):
    """Rows of `dev`, `test`, `nonce`, `seed` (all) or `seed_<k>` (first k lemmas)."""
    if name.startswith("seed"):
        return _load_seed(name)
    path = DATA / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"unknown split `{name}` (dev, test, nonce, seed, seed_<k>)"
        )
    return read_csv(path)


def _load_seed(name):
    rows = read_csv(DATA / "seed.csv")
    if name in ("seed", "seed_all"):
        return rows
    k = int(name.split("_")[1])
    lemmas = list(dict.fromkeys(row["lemma"] for row in rows))  # unique, in file order
    first_k = set(lemmas[:k])
    return [row for row in rows if row["lemma"] in first_k]


def to_items(rows):
    return [Item(row["id"], row["lemma"], row["number"], row["case"]) for row in rows]


def normalise(text):
    """Make two spellings of the same form equal.

    Unicode, case, and spaces and punctuation around the word.
    """
    text = unicodedata.normalize("NFC", text or "").strip().lower()
    return text.strip(" \t\r\n\"'`«».,;:!?()[]*")
