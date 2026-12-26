"""The agent: a ReAct loop.

An LLM groups Kazakh letters and tests the grouping with its tools.

python -m agent.agent qwen3-8b                 # one run, writes a rule file
python -m kazeval run agent:qwen3-8b           # the same, scored on dev
python -m kazeval run agent-noloop:qwen3-8b    # ablation: without loop
"""

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

from agent import rules
from kazeval.data import RESULTS
from kazeval.predictors import ChatClient, load_models
from kazeval.trace import Tracer

MAX_STEPS = 12
# A small model can repeat a rejected call for ever: stop and keep the best so far.
MAX_FAILED_STEPS = 3
# The rule file holds the long-term memory, so the chat history can stay short.
KEEP_MESSAGES = 6

SYSTEM_PROMPT = f"""You are a field linguist. You work out how Kazakh nouns take the plural suffix and the case suffixes.
You only have a small seed of nouns with their forms, and tools to look at it.

Suffixes change with two properties of the word they attach to:
- vowel harmony: the last vowel of the word is back or front,
- the last letter: letters fall into a few classes that take the same suffixes.
Your job is to find these groups of letters. The suffixes are then counted from the seed.

Work in steps: form a hypothesis from the suffix patterns, test it, read the errors, improve it.
A good grouping also covers letters that are not in the seed: put each letter where it belongs by its sound.
The Kazakh alphabet: {" ".join(rules.ALPHABET)}

When the accuracy stops improving, call save_rule_file with your best grouping and short notes."""


NO_LOOP_TASK = "This time you have no tools to look at the seed or to test. Save your best grouping now."


def _state(rule_file):
    """What the agent already knows: read back from the rule file before every step."""
    history = rules.load(rule_file)["history"] if rule_file.exists() else []
    if not history:
        return (
            "No hypothesis tested yet. Call test_hypothesis with your first grouping."
        )
    lines = [
        f'{i}. back [{h["back_vowels"]}] front [{h["front_vowels"]}] classes {" ".join(f"[{c}]" for c in h["classes"])} '
        f'-> {100 * h["held_out_accuracy"]:.1f}%'
        for i, h in enumerate(history, start=1)
    ]
    return (
        "Hypotheses tested so far (held-out accuracy on the seed):\n"
        + "\n".join(lines[-8:])
        + "\nImprove the best one with test_hypothesis, or save it with save_rule_file."
    )


def _recent(messages):
    """The last messages. A tool result never comes without its tool call."""
    recent = messages[-KEEP_MESSAGES:]
    while recent and recent[0]["role"] != "assistant":
        recent = recent[1:]
    return recent


def trace_path(rule_file):
    return RESULTS / "traces" / Path(rule_file).with_suffix(".jsonl").name


async def _call(mcp, call):
    """Run one tool call of the model over MCP. Returns (result text, ok)."""
    try:
        result = await mcp.call_tool(
            call["function"]["name"], json.loads(call["function"]["arguments"])
        )
        return result.content[0].text, not result.is_error
    except Exception as error:
        # Bad JSON or an unknown tool: tell the model, do not stop.
        return f"error: {error}", False


async def induce(
    model, seed=25, run=0, max_steps=MAX_STEPS, resume=False, loop=True, on_event=print
):
    """Run the agent once. Returns the path of the rule file.

    `loop=False` is the ablation: the model can only save one grouping,
    from what it already knows.
    """
    rule_file = rules.RULE_FILES / (
        f"{model}_run{run}" + ("" if loop else "_noloop") + ".json"
    )
    if not resume:
        rule_file.unlink(missing_ok=True)
    llm = ChatClient(**load_models()[model])
    llm.salt = f"agent-run{run}"  # repeated runs must not share cached answers
    tracer = Tracer(trace_path(rule_file), run=run)
    tool_server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "agent.tools"],
        env={**os.environ, "KAZ_SEED": str(seed), "KAZ_RULE_FILE": str(rule_file)},
    )
    async with Client(tool_server) as mcp:
        offered = (
            ["save_rule_file"]
            if not loop
            else ["show_paradigms", "test_hypothesis", "save_rule_file"]
        )
        tools = [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.input_schema,
                },
            }
            for t in (await mcp.list_tools()).tools
            if t.name in offered
        ]
        # The same observations at every step.
        patterns = (await mcp.call_tool("suffix_patterns", {})).content[0].text
        tracer.tool_call("suffix_patterns", ok=True, output=patterns)
        messages, saved, failed = [], False, 0
        for step in range(1, max_steps + 1 if loop else 2):
            tracer.next_iteration()
            task = (
                f"Suffix patterns in the seed:\n{patterns}\n\nStep {step} of {max_steps}. {_state(rule_file)}"
                if loop
                else NO_LOOP_TASK
            )
            reply = llm.chat(
                [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": task},
                    *_recent(messages),
                ],
                tools,
            )
            tracer.llm_call(model, thought=reply.get("content"), **llm.last_usage)
            on_event(f"[{step}] thought: {(reply.get('content') or '').strip()[:300]}")
            messages.append(reply)
            failed += 1
            for call in reply.get("tool_calls", []):
                tool, arguments = (
                    call["function"]["name"],
                    call["function"]["arguments"],
                )
                text, ok = await _call(mcp, call)
                tracer.tool_call(tool, ok=ok, input=arguments, output=text)
                on_event(f"[{step}] {tool}({arguments}) -> {text[:300]}")
                messages.append(
                    {"role": "tool", "tool_call_id": call["id"], "content": text}
                )
                if tool == "test_hypothesis" and ok:
                    tested = rules.load(rule_file)["history"][-1]
                    tracer.rule_update(
                        rules_count=len(
                            rules.learn(rules.load_seed(seed), tested)["suffixes"]
                        ),
                        seed_accuracy=tested["held_out_accuracy"],
                    )
                saved = saved or (tool == "save_rule_file" and ok)
                failed = 0 if ok else failed
            if saved or failed == MAX_FAILED_STEPS:
                break
        if not saved:
            # The model got stuck or ran out of steps:
            # keep its best tested hypothesis (the latest of equals).
            history = rules.load(rule_file)["history"] if rule_file.exists() else []
            best = max(
                reversed(history),
                key=lambda h: h["held_out_accuracy"],
                default=rules.NO_GROUPS,
            )
            await mcp.call_tool(
                "save_rule_file",
                {
                    "back_vowels": best["back_vowels"],
                    "front_vowels": best["front_vowels"],
                    "classes": best["classes"],
                    "notes": "Saved by the loop, not by the model.",
                },
            )
            tracer.note("no save_rule_file call: saved the best tested hypothesis")
    llm.db.close()
    return rule_file


class Agent:
    """The agent as a system for `kazeval`.

    Induces a rule file, then inflects with it: no LLM call per word.
    """

    def __init__(self, model, seed="seed_25", run=0, loop=True):
        self.name = f"agent[{model}]" if loop else f"agent[{model}, no loop]"
        rule_file = asyncio.run(
            induce(model, seed=int(seed.split("_")[1]), run=run, loop=loop)
        )
        self.trace_path = trace_path(rule_file)
        self.rules = rules.load(rule_file)

    def predict(self, items):
        return [rules.inflect(self.rules, it.lemma, it.number, it.case) for it in items]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Induce a rule file from the seed.")
    parser.add_argument("model", help="a name from models.json")
    parser.add_argument("--seed", type=int, default=25, help="number of seed lemmas")
    parser.add_argument("--steps", type=int, default=MAX_STEPS)
    parser.add_argument("--run", type=int, default=0)
    parser.add_argument(
        "--resume", action="store_true", help="continue from the existing rule file"
    )
    args = parser.parse_args()
    print(
        "rule file:",
        asyncio.run(induce(args.model, args.seed, args.run, args.steps, args.resume)),
    )
