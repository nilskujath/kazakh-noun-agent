"""python -m unittest test_kazeval"""

import asyncio
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

from agent import agent, rules
from kazeval import grammar, metrics, predictors, trace
from kazeval.data import Item, load_split, to_items


class GrammarTest(unittest.TestCase):
    def test_forms(self):
        expected = {
            ("бала", "PL", "GEN"): "балалардың",
            ("бала", "SG", "ACC"): "баланы",
            ("көл", "PL", "NOM"): "көлдер",
            ("көл", "SG", "INST"): "көлмен",
            ("кітап", "SG", "DAT"): "кітапқа",
            ("кітап", "PL", "DAT"): "кітаптарға",
            ("адам", "SG", "ABL"): "адамнан",
            ("адам", "PL", "ABL"): "адамдардан",
            ("қыз", "SG", "INST"): "қызбен",
            ("күн", "SG", "GEN"): "күннің",
            ("аю", "SG", "GEN"): "аюдың",
        }
        for (lemma, number, case), form in expected.items():
            self.assertEqual(grammar.inflect(lemma, number, case), form)

    def test_rule_ids(self):
        self.assertEqual(
            grammar.rule_ids("кітап", "PL", "DAT"),
            ["PL-03", "STR-03", "DAT-01", "VH-back"],
        )
        self.assertEqual(grammar.rule_ids("адам", "SG", "ABL"), ["ABL-02", "VH-back"])
        self.assertEqual(grammar.rule_ids("көл", "SG", "INST"), ["INST-01"])


class DataTest(unittest.TestCase):
    def test_no_lemma_in_two_splits(self):
        lemmas = [
            {r["lemma"] for r in load_split(s)}
            for s in ("seed", "dev", "test", "nonce")
        ]
        for i, a in enumerate(lemmas):
            for b in lemmas[i + 1 :]:
                self.assertFalse(a & b)

    def test_seeds_are_nested(self):
        small, big = (
            {r["lemma"] for r in load_split(s)} for s in ("seed_10", "seed_25")
        )
        self.assertEqual((len(small), len(big)), (10, 25))
        self.assertTrue(small < big)

    def test_excluded_lemmas_are_gone(self):
        lemmas = {r["lemma"] for s in ("seed", "dev", "test") for r in load_split(s)}
        self.assertFalse(lemmas & {"сен", "біз", "орын", "әйел", "ҡорот"})


class MetricsTest(unittest.TestCase):
    def test_alt_form_and_sg_nom(self):
        row = {
            "lemma": "адам",
            "tags": "",
            "final_class": "N",
            "harmony": "b",
            "alt_form": "",
        }
        rows = [
            dict(row, number="SG", case="NOM", form="адам"),
            dict(row, number="SG", case="ABL", form="адамдан", alt_form="адамнан"),
            dict(row, number="PL", case="NOM", form="адамдар"),
        ]
        result = metrics.score(rows, ["wrong", "адамнан", "Адамдар."])
        self.assertEqual((result["n_items"], result["accuracy"]), (2, 1.0))

    def test_error_categories(self):
        paradigm = {("SG", "DAT"): "кітапқа", ("PL", "DAT"): "кітаптарға"}
        row = {"lemma": "кітап", "number": "SG", "case": "DAT", "form": "кітапқа"}
        cases = {
            "кітапке": "harmony",
            "кітапға": "consonant",
            "кітапге": "harmony+consonant",
            "кітап": "copy_lemma",
            "кітаптарға": "wrong_slot",
            "китапқа": "stem_changed",
            "": "empty",
        }
        for prediction, category in cases.items():
            self.assertEqual(
                metrics.error_category(row, prediction, paradigm), category
            )

    def test_runs(self):
        rows = load_split("dev")
        gold = [r["form"] for r in rows]
        flawed = list(gold)
        for i in [i for i, r in enumerate(rows) if not metrics.is_trivial(r)][:100]:
            flawed[i] = "x"
        result = metrics.score_runs(rows, [gold, flawed])
        single = metrics.score(rows, flawed)
        self.assertAlmostEqual(result["accuracy"], (1 + single["accuracy"]) / 2)
        self.assertAlmostEqual(result["runs"]["stability"], 1 - 100 / single["n_items"])
        self.assertAlmostEqual(result["runs"]["all_runs_correct"], single["accuracy"])
        self.assertGreater(metrics.compare(rows, flawed, gold)["difference"], 0)

    def test_baseline_order(self):
        rows = load_split("dev")
        scores = [
            metrics.score(rows, p.predict(to_items(rows)))["accuracy"]
            for p in (
                predictors.CopyPredictor(),
                predictors.SuffixTablePredictor("seed_25"),
                predictors.RulesPredictor(),
            )
        ]
        self.assertEqual(scores, sorted(scores))
        self.assertGreater(scores[2], 0.99)


class TraceTest(unittest.TestCase):
    def test_summary(self):
        with TemporaryDirectory() as tmp:
            tracer = trace.Tracer(Path(tmp) / "t.jsonl")
            for accuracy, count in ((0.5, 3), (0.8, 6), (0.7, 7)):
                tracer.next_iteration()
                tracer.llm_call("m", prompt_tokens=100, completion_tokens=20)
                tracer.tool_call("test_rule", ok=accuracy != 0.8)
                tracer.rule_update(rules_count=count, seed_accuracy=accuracy)
            s = trace.summarise(trace.read_trace(tracer.path))
            self.assertEqual(
                (s["iterations"], s["llm_calls"], s["tool_calls"], s["tokens"]),
                (3, 3, 3, 360),
            )
            self.assertEqual(
                (s["failures"], s["failures_recovered"], s["regressions"]), (1, 1, 1)
            )
            self.assertEqual((s["rules_final"], s["seed_accuracy_best"]), (7, 0.8))


class FakeServer(BaseHTTPRequestHandler):
    calls = 0

    def do_POST(self):
        FakeServer.calls += 1
        prompt = json.loads(self.rfile.read(int(self.headers["Content-Length"])))[
            "messages"
        ][-1]["content"]
        lemma = prompt.split("\n")[0][len("Lemma: ") :]
        keys = [
            line[2:].split(":")[0]
            for line in prompt.split("\n")
            if line.startswith("- ")
        ]
        answer = json.dumps(
            {k: grammar.inflect(lemma, *k.split(".")) for k in keys}, ensure_ascii=False
        )
        body = json.dumps(
            {
                "choices": [{"message": {"content": answer}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 5},
            }
        ).encode()
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class LLMTest(unittest.TestCase):
    def test_parse(self):
        parse = predictors.LLMPredictor.parse
        self.assertEqual(
            parse('```json\n{"PL.DAT": "кітаптарға"}\n```'), {"PL.DAT": "кітаптарға"}
        )
        self.assertEqual(
            parse('<think>{x}</think>{"sg.gen": "баланың"}'), {"SG.GEN": "баланың"}
        )
        self.assertEqual(
            parse("PL.NOM: балалар\nSG.ACC - баланы"),
            {"PL.NOM": "балалар", "SG.ACC": "баланы"},
        )

    def test_requests_and_cache(self):
        server = HTTPServer(("127.0.0.1", 0), FakeServer)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with TemporaryDirectory() as tmp:
            llm = predictors.LLMPredictor.__new__(predictors.LLMPredictor)
            llm.name, llm.examples, llm.raw = "fake", [], {}
            llm.client = predictors.ChatClient(
                "fake",
                f"http://127.0.0.1:{server.server_port}/v1",
                cache=Path(tmp) / "cache.sqlite",
            )
            items = [
                Item(f"{l}|{n}|{c}", l, n, c)
                for l in ("бала", "көл")
                for n in ("SG", "PL")
                for c in grammar.CASES
            ]
            first = llm.predict(items)
            self.assertEqual(
                first, [grammar.inflect(i.lemma, i.number, i.case) for i in items]
            )
            self.assertEqual(llm.predict(items), first)
            self.assertEqual((FakeServer.calls, llm.client.usage["cached"]), (2, 2))
            llm.client.salt = "run1"  # a repeated run must not hit the cache
            llm.predict(items)
            self.assertEqual(FakeServer.calls, 4)
            llm.client.db.close()
        server.shutdown()
        server.server_close()


GOOD_GROUPS = {
    "back_vowels": "аоұыя",
    "front_vowels": "әеөүіи",
    "classes": ["аәеоөұүыі", "рйу", "мнң", "зж", "кқпстш"],
}


class RulesTest(unittest.TestCase):
    def test_seed_has_no_reference_labels(self):
        self.assertEqual(
            set(load_split("seed")[0]), {"id", "lemma", "number", "case", "form"}
        )

    def test_groups_help(self):
        seed = rules.load_seed(25)
        none, _ = rules.held_out_accuracy(seed, rules.NO_GROUPS)
        good, _ = rules.held_out_accuracy(seed, GOOD_GROUPS)
        self.assertGreater(good, none + 0.3)

    def test_plural_before_case(self):
        learned = rules.learn(rules.load_seed(25), GOOD_GROUPS)
        self.assertEqual(rules.inflect(learned, "бала", "PL", "DAT"), "балаларға")
        self.assertEqual(rules.inflect(learned, "көл", "SG", "NOM"), "көл")


class ScriptedLLM(BaseHTTPRequestHandler):
    """A fake model that makes one wrong tool call, corrects it and saves."""

    script = [
        ("show_paradigms", {"lemmas": []}),
        (
            "test_hypothesis",
            {
                "idea": "vowels only",
                "back_vowels": "аоұыq",
                "front_vowels": "әеөүі",
                "classes": [],
            },
        ),
        ("test_hypothesis", {"idea": "add classes", **GOOD_GROUPS}),
        ("save_rule_file", {**GOOD_GROUPS, "notes": "nasals take -нан"}),
    ]
    step = 0

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        tool, arguments = self.script[ScriptedLLM.step]
        ScriptedLLM.step += 1
        call = {
            "id": f"call{self.step}",
            "type": "function",
            "function": {
                "name": tool,
                "arguments": json.dumps(arguments, ensure_ascii=False),
            },
        }
        message = {"role": "assistant", "content": "thinking", "tool_calls": [call]}
        self.send_response(200)
        self.end_headers()
        self.wfile.write(
            json.dumps(
                {
                    "choices": [{"message": message}],
                    "usage": {"prompt_tokens": 50, "completion_tokens": 10},
                }
            ).encode()
        )

    def log_message(self, *args):
        pass


class AgentTest(unittest.TestCase):
    def test_loop_with_tools_over_mcp(self):
        server = HTTPServer(("127.0.0.1", 0), ScriptedLLM)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with TemporaryDirectory() as tmp:
            models = {
                "scripted": {
                    "model": "x",
                    "base_url": f"http://127.0.0.1:{server.server_port}/v1",
                    "cache": Path(tmp) / "cache.sqlite",
                }
            }
            agent.load_models = lambda: models
            path = Path(
                asyncio.run(agent.induce("scripted", on_event=lambda text: None))
            )
            saved = rules.load(path)
            events = trace.read_trace(agent.trace_path(path))
            path.unlink()
            agent.trace_path(path).unlink()
        server.shutdown()
        server.server_close()
        self.assertEqual(
            (saved["classes"], saved["notes"], len(saved["history"])),
            (GOOD_GROUPS["classes"], "nasals take -нан", 1),
        )
        self.assertEqual(rules.inflect(saved, "адам", "SG", "ABL"), "адамнан")
        s = trace.summarise(events)
        self.assertEqual(
            (
                s["iterations"],
                s["llm_calls"],
                s["tool_calls"],
                s["failures_recovered"],
                s["tokens"],
            ),
            (4, 4, 5, 1, 240),
        )


if __name__ == "__main__":
    unittest.main()
