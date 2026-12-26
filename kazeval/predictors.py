"""Baseline systems.

A system is any object with `name` and `predict(items) -> list[str]`.
"""

import csv
import hashlib
import json
import os
import re
import sqlite3
import threading
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import grammar
from .data import RESULTS, ROOT, load_split, normalise

CASE_NAMES = {
    "NOM": "nominative",
    "GEN": "genitive",
    "DAT": "dative",
    "ACC": "accusative",
    "LOC": "locative",
    "ABL": "ablative",
    "INST": "instrumental",
}
NUMBER_NAMES = {"SG": "singular", "PL": "plural"}
SYSTEM_PROMPT = (
    "You are an expert in Kazakh morphology. You inflect Kazakh nouns for number and case. "
    "Write Kazakh in Cyrillic script. Do not add possessive suffixes."
)


class CopyPredictor:
    """Floor: the lemma itself."""

    name = "copy"

    def predict(self, items):
        return [it.lemma for it in items]


class RulesPredictor:
    """Hand-written reference rules. Upper reference, not a competitor."""

    name = "rules"

    def predict(self, items):
        return [grammar.inflect(it.lemma, it.number, it.case) for it in items]


class SuffixTablePredictor:
    """No language model: the most frequent suffix in the seed.

    Looked up by (last letter, last vowel), with back-off.
    """

    def __init__(self, seed="seed_100"):
        self.name = f"suffix_table[{seed}]"
        self.tables = [defaultdict(Counter) for _ in range(3)]
        for row in load_split(seed):
            lemma, form = row["lemma"], row["form"]
            if form.startswith(lemma):
                for table, context in zip(self.tables, self._contexts(lemma)):
                    table[(row["number"], row["case"], context)][
                        form[len(lemma) :]
                    ] += 1

    @staticmethod
    def _contexts(lemma):
        vowels = [ch for ch in lemma.lower() if ch in grammar.VOWELS or ch in "иуюя"]
        return ((lemma[-1], vowels[-1] if vowels else ""), lemma[-1], "")

    def predict(self, items):
        out = []
        for it in items:
            suffix = ""
            for table, context in zip(self.tables, self._contexts(it.lemma)):
                counts = table.get((it.number, it.case, context))
                if counts:
                    suffix = counts.most_common(1)[0][0]
                    break
            out.append(it.lemma + suffix)
        return out


class RuleTablePredictor:
    """The agent's rule engine with a fixed letter grouping, without any LLM.

    `none`: no groups.
    `expert`: groups typed in by a person (Tori).
    `reference`: groups of the reference grammar.
    """

    GROUPINGS = {
        "none": {"back_vowels": "", "front_vowels": "", "classes": []},
        "expert": {
            "back_vowels": "аоұыя",
            "front_vowels": "әөүіеи",
            "classes": ["мңн", "ткқпсш"],
        },
        "reference": {
            "back_vowels": "аоұыёяю",
            "front_vowels": "әөүеіэи",
            "classes": ["аәеёоөұүыіэя", "рйуию", "л", "мнң", "зж", "бвгғдкқпстфхһцчшщ"],
        },
    }

    def __init__(self, grouping, seed="seed_25"):
        from agent import (
            rules,
        )  # here, so that the kit itself runs without the agent's dependencies

        self.name = f"rule_table[{grouping}]"
        self.inflect = rules.inflect
        self.rules = rules.learn(load_split(seed), self.GROUPINGS[grouping])

    def predict(self, items):
        return [self.inflect(self.rules, it.lemma, it.number, it.case) for it in items]


class FilePredictor:
    """Predictions from a CSV with the columns `id, prediction`."""

    def __init__(self, path):
        self.name = Path(path).stem
        with open(path, encoding="utf-8", newline="") as fh:
            self.by_id = {r["id"]: r["prediction"] for r in csv.DictReader(fh)}

    def predict(self, items):
        missing = sum(it.id not in self.by_id for it in items)
        if missing:
            print(f"warning: {missing} items without prediction (count as wrong)")
        return [self.by_id.get(it.id, "") for it in items]


def _load_env():
    """Read KEY=value lines from `.env` in the project root."""
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            key, sep, value = line.strip().partition("=")
            if sep and not key.startswith("#"):
                os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def load_models():
    """`models.json`, or the example file as long as nobody has made their own."""
    path = ROOT / "models.json"
    if not path.exists():
        path = ROOT / "models.example.json"
    text = path.read_text(encoding="utf-8")
    return json.loads(
        text.replace("localhost", os.environ.get("LLM_HOST", "localhost"))
    )  # LLM_HOST: for Docker


class ChatClient:
    """Chat completions on an OpenAI-compatible endpoint, with a disk cache.

    Works with OpenAI, Azure v1 and Ollama.
    """

    def __init__(
        self,
        model,
        base_url,
        api_key_env="",
        params=None,
        workers=1,
        timeout=600,
        cache=RESULTS / "cache.sqlite",
    ):
        _load_env()
        self.model, self.base_url, self.api_key_env = (
            model,
            base_url.rstrip("/"),
            api_key_env,
        )
        self.params, self.workers, self.timeout = params or {}, workers, timeout
        self.salt = ""  # one cache entry per repeated run
        Path(cache).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(cache, check_same_thread=False)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, response TEXT)"
        )
        self.lock = threading.Lock()
        self.usage = Counter()
        self.last_usage = {}  # tokens of the most recent `chat` call

    def complete(self, messages):
        """The text of the answer."""
        body = {"model": self.model, "messages": messages, **self.params}
        return self._cached(body, lambda message, usage: message.get("content") or "")

    def chat(self, messages, tools):
        """The whole assistant message, with its tool calls. For the agent loop."""
        body = {
            "model": self.model,
            "messages": messages,
            "tools": tools,
            **self.params,
        }

        def keep(message, usage):
            message = {
                k: message[k]
                for k in ("role", "content", "tool_calls")
                if message.get(k)
            }
            return json.dumps({"message": message, "usage": usage}, ensure_ascii=False)

        saved = json.loads(self._cached(body, keep))
        self.last_usage = saved[
            "usage"
        ]  # also for a cached answer, so a rerun reports the same tokens
        return saved["message"]

    def _cached(self, body, to_text):
        """Answer from the cache, or from the API.

        `to_text` picks what is stored of the reply.
        """
        blob = json.dumps(
            [self.base_url, self.salt, body], sort_keys=True, ensure_ascii=False
        )
        key = hashlib.sha256(blob.encode("utf-8")).hexdigest()
        with self.lock:
            hit = self.db.execute(
                "SELECT response FROM cache WHERE key = ?", (key,)
            ).fetchone()
        if hit:
            self.usage["cached"] += 1
            return hit[0]
        reply = self._post(body)
        used = reply.get("usage") or {}
        usage = {k: used.get(k, 0) for k in ("prompt_tokens", "completion_tokens")}
        text = to_text(reply["choices"][0]["message"], usage)
        with self.lock:
            self.usage["calls"] += 1
            self.usage.update(usage)
            self.db.execute("INSERT OR REPLACE INTO cache VALUES (?, ?)", (key, text))
            self.db.commit()
        return text

    def _post(self, body):
        headers = {"Content-Type": "application/json"}
        if self.api_key_env:
            if not os.environ.get(self.api_key_env):
                raise RuntimeError(f"{self.api_key_env} is not set (put it in .env)")
            headers["Authorization"] = "Bearer " + os.environ[self.api_key_env]
        request = urllib.request.Request(
            self.base_url + "/chat/completions",
            headers=headers,
            method="POST",
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        )
        delay = 2.0
        for attempt in range(40):
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    return json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as error:
                detail = error.read().decode("utf-8", "replace")[:300]
                if error.code not in (408, 429) and error.code < 500:
                    raise RuntimeError(f"HTTP {error.code}: {detail}") from error
                wait = float(
                    error.headers.get("Retry-After") or delay
                )  # rate limit: wait as told
            except (urllib.error.URLError, TimeoutError) as error:
                if attempt >= 5:
                    raise RuntimeError(
                        f"no response from {self.base_url}: {error}"
                    ) from error
                wait = delay
            time.sleep(min(wait, 120))
            delay = min(delay * 2, 60)
        raise RuntimeError("gave up after 40 attempts")


class LLMPredictor:
    """Zero-shot or few-shot LLM.

    One request per lemma, the answer is a JSON object slot -> form.
    """

    def __init__(self, model, shots=0, seed="seed_25", run=0):
        config = load_models()
        if model not in config:
            raise KeyError(f"`{model}` not in models.json ({', '.join(config)})")
        self.client = ChatClient(**config[model])
        self.client.salt = f"run{run}" if run else ""
        self.name = f"{model}[{shots}-shot]"
        self.raw = {}
        self.examples = []
        if shots:
            by_lemma = defaultdict(list)
            for row in load_split(seed):
                by_lemma[row["lemma"]].append(row)
            self.examples = list(by_lemma.items())[:shots]

    @staticmethod
    def _prompt(lemma, slots):
        lines = [f"Lemma: {lemma}", "Give these forms:"]
        lines += [f"- {n}.{c}: {NUMBER_NAMES[n]} {CASE_NAMES[c]}" for n, c in slots]
        lines.append(
            'Answer with one JSON object that maps each key (for example "PL.DAT") '
            "to the inflected form. No other text."
        )
        return "\n".join(lines)

    def _messages(self, lemma, slots):
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for ex_lemma, rows in self.examples:
            answer = {f'{r["number"]}.{r["case"]}': r["form"] for r in rows}
            messages.append(
                {
                    "role": "user",
                    "content": self._prompt(
                        ex_lemma, [(r["number"], r["case"]) for r in rows]
                    ),
                }
            )
            messages.append(
                {"role": "assistant", "content": json.dumps(answer, ensure_ascii=False)}
            )
        messages.append({"role": "user", "content": self._prompt(lemma, slots)})
        return messages

    @staticmethod
    def parse(text):
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
        match = re.search(r"\{.*\}", text, flags=re.S)
        if match:
            try:
                data = json.loads(match.group(0))
                if isinstance(data, dict):
                    return {
                        str(k).upper().replace(" ", ""): str(v) for k, v in data.items()
                    }
            except json.JSONDecodeError:
                pass
        return dict(re.findall(r"\b((?:SG|PL)\.[A-Z]{3,4})\b\W+([^\s,;\"']+)", text))

    def predict(self, items):
        groups = defaultdict(list)
        for it in items:
            groups[it.lemma].append(it)

        def work(lemma):
            return lemma, self.client.complete(
                self._messages(lemma, [(it.number, it.case) for it in groups[lemma]])
            )

        answers = {}
        with ThreadPoolExecutor(max_workers=self.client.workers) as pool:
            for done, (lemma, text) in enumerate(pool.map(work, groups), start=1):
                self.raw[lemma] = text
                answers[lemma] = self.parse(text)
                if done % 25 == 0 or done == len(groups):
                    print(f"  {self.name}: {done}/{len(groups)} lemmas", flush=True)
        return [
            normalise(answers[it.lemma].get(f"{it.number}.{it.case}", ""))
            for it in items
        ]


def build(spec, shots=0, seed=None, run=0):
    """Make a system from its name on the command line.

    `copy`, `rules`, `suffix_table`, `rule_table:<grouping>`, `llm:<model>`,
    `agent:<model>`, `agent-noloop:<model>` or `file:<csv>`.
    """
    if spec == "copy":
        return CopyPredictor()
    if spec == "rules":
        return RulesPredictor()
    if spec == "suffix_table":
        return SuffixTablePredictor(seed or "seed_100")
    kind, _, rest = spec.partition(":")
    if kind == "rule_table":
        return RuleTablePredictor(rest, seed or "seed_25")
    if kind == "llm":
        return LLMPredictor(rest, shots=shots, seed=seed or "seed_25", run=run)
    if kind in ("agent", "agent-noloop"):
        from agent.agent import Agent

        return Agent(rest, seed=seed or "seed_25", run=run, loop=kind == "agent")
    if kind == "file":
        return FilePredictor(rest)
    raise ValueError(f"unknown system: {spec}")
