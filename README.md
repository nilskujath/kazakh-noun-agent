# Kazakh noun inflection agent

Final project for AI Agents (L. Jourdain, M2 TAL, Université Paris Cité), topic 1,
sub-topic 3: automated grammar rule induction.

**Task:** given a Kazakh noun, a number (singular, plural) and one of seven cases,
produce the inflected form. Example: `кітап` (book), plural, dative -> `кітаптарға`.

**Idea:** Kazakh suffixes change with the vowels and the last letter of the word.
An LLM sees 25 nouns with their forms and works out which letters behave alike.
Code then counts the suffixes for each group of letters and saves them in a rule file.
The rule file inflects new nouns without any LLM call.

## Quick start

You need Python 3.10 or newer (macOS, Linux) or Docker. The saved rule files and
results are included, so the first look needs no model and no API key.

With the script:

```bash
sh run.sh
```

With Docker:

```bash
touch .env    # holds the OpenAI key; may stay empty
docker build -t kazakh-agent .
docker run --rm -p 8501:8501 --add-host=host.docker.internal:host-gateway --env-file .env kazakh-agent
```

Then open http://localhost:8501. Stop it with Ctrl+C. If `docker run` cannot find the
image, build it again with `docker build --load -t kazakh-agent .`.

The page has four tabs. The sidebar selects the rule file for the first two.

| Tab | What it does |
|---|---|
| Inflect | type a noun, get all 14 forms |
| Rule file | the letter groups, the suffix rules, every tested hypothesis, the trace |
| Run the agent | start a new run and watch each step (needs a model, see below) |
| Results | plots and tables of the evaluation |

## Run the agent with a model

**Qwen3 8B, local and free.** Install [Ollama](https://ollama.com), start it, then:

```bash
ollama pull qwen3:8b    # about 5 GB
```

On Linux with Docker, start it with `OLLAMA_HOST=0.0.0.0 ollama serve`, so that the
container can reach it.

**GPT, paid.** Put the key in a file `.env` in this folder, then restart the page:

```
OPENAI_API_KEY=...
```

Pick the model in the tab "Run the agent" and press "Run". Such a run is saved as
`<model>_runweb` and never replaces the saved results. In Docker, new runs are lost when
the container stops.

The models are listed in `models.example.json`. To add or change one, copy the file to
`models.json` and edit the copy. Any OpenAI-compatible server works.

## Command line

`run.sh` creates the environment `venv`. Activate it first:

```bash
. venv/bin/activate
python -m unittest test_kazeval                # tests, no model needed
python -m kazeval report                       # all tables -> results/summary.md
python -m kazeval errors "agent[qwen3-8b]" --split test    # list the wrong forms
python -m kazeval compare "agent[qwen3-8b, no loop]" "agent[qwen3-8b]" --split test
```

These commands need a model and **replace the saved results of that model**:

```bash
python -m kazeval run agent:qwen3-8b --split dev test nonce --runs 3
python -m kazeval run agent-noloop:qwen3-8b --split dev test nonce --runs 3
python -m kazeval run llm:qwen3-8b --shots 5 --split test nonce
```

`python -m kazeval --help` lists all commands.

## How it works

1. The LLM sees the suffix patterns of the 25 seed nouns. It proposes back vowels, front
   vowels and classes of final letters.
2. The tool `test_hypothesis` holds out each seed noun once, predicts it from the others,
   and returns the accuracy and the errors.
3. The LLM changes the grouping and tests again, for at most 12 steps.
4. `save_rule_file` ends the run. If the LLM never saves, or fails three steps in a row,
   the code saves its best tested grouping.

A third tool, `show_paradigms`, shows all forms of chosen seed nouns. The tools are
served over MCP. The rule file keeps every tested hypothesis and is the agent's memory.
Every model call, tool call and test is logged in `results/traces/`.

The prompt tells the LLM that suffixes depend on vowel harmony and on the last letter.
The agent finds the letter groups, not these two principles.

## Data

The nouns come from [UniMorph](https://unimorph.github.io) (`data/kaz.noun.tsv`): 1,642
nouns, minus 25 unusable ones listed with reasons in `data/exclusions.csv`. No noun is in
two sets.

| Set | Nouns | Use |
|---|---|---|
| seed | 867 | examples; the agent sees only the first 25 |
| dev | 250 | development |
| test | 500 | final scores |
| nonce | 108 | invented nouns that no model can have memorised |

The correct forms of the nonce nouns come from our reference rules (`kazeval/grammar.py`,
described in `docs/reference_grammar.md`). The agent never sees these rules.
`data/review.csv` lists forms where UniMorph and the rules disagree.
`python -m kazeval prepare` rebuilds the sets.

## Results

Share of exactly correct forms in %. The nominative singular is not counted, because it
is the noun itself. Confidence intervals and details are in `results/summary.md`.

| System | test | nonce |
|---|---|---|
| suffix table, 25 seed nouns, no LLM | 72.1 | 55.6 |
| Llama 3.1 8B, zero-shot / 5-shot | 67.2 / 85.8 | 52.6 / 77.3 |
| Qwen3 8B, zero-shot / 5-shot | 75.4 / 88.8 | 51.3 / 80.3 |
| GPT-5, zero-shot / 5-shot | 99.6 / 99.4 | 98.6 / 98.4 |
| rule file, no letter groups | 62.5 | 45.3 |
| **agent, Qwen3 8B** | 73.1 | 71.9 |
| Qwen3 8B without loop | 70.4 | 55.1 |
| **agent, GPT-5.1** | 73.6 | 78.8 |
| GPT-5.1 without loop | 88.4 | 85.9 |
| rule file, groups typed in by a person | 97.9 | 96.2 |
| hand-written reference rules | 99.8 | 100.0* |

\* the correct nonce forms are generated by these rules.

"Without loop" means that the LLM sees no seed data and proposes one grouping from what
it already knows. The Qwen3 8B agent runs are the mean of three runs, the GPT-5.1 runs
are single runs.

## Files

```
run.sh, Dockerfile   two ways to start the web page
app.py               the web page (Streamlit)
agent/agent.py       the loop: the LLM calls a tool, reads the result, repeats
agent/tools.py       the tools, served over MCP
agent/rules.py       the rule file: count suffixes per letter group, inflect, save
kazeval/             evaluation: data, baselines, metrics, traces, report
test_kazeval.py      tests
data/                the word lists described above
docs/                the reference grammar, for evaluation only
results/summary.md   all tables
results/rule_files/  the rule file of each run
results/traces/      the log of each run, one JSON line per event
results/runs/        scores and predictions of each system
results/v1 to v4/    results of earlier versions of the agent
```
