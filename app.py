"""Web interface: `streamlit run app.py`.

Inflect nouns, read the rule file, run the agent, see the results.
"""

import asyncio

import streamlit as st

from agent import rules
from agent.agent import MAX_STEPS, induce, trace_path
from kazeval.data import RESULTS
from kazeval.grammar import CASES, NUMBERS
from kazeval.predictors import load_models
from kazeval.trace import read_trace, summarise

st.set_page_config(page_title="Kazakh noun agent", layout="wide")
st.title("Kazakh noun inflection: rule induction agent")

files = sorted(rules.RULE_FILES.glob("*.json"))
tab_inflect, tab_rules, tab_run, tab_results = st.tabs(
    ["Inflect", "Rule file", "Run the agent", "Results"]
)

with st.sidebar:
    chosen = (
        st.selectbox("Rule file", files, format_func=lambda p: p.stem)
        if files
        else None
    )
    if not files:
        st.info("No rule file yet. Run the agent first.")
rule_file = rules.load(chosen) if chosen else None

with tab_inflect:
    lemma = st.text_input("Noun (nominative singular)", "кітап").strip().lower()
    if rule_file and lemma:
        st.table(
            {
                number: {
                    case: rules.inflect(rule_file, lemma, number, case)
                    for case in CASES
                }
                for number in NUMBERS
            }
        )
        st.caption(
            f"Vowel harmony: {rules.harmony(lemma, rule_file)}. "
            f"Class of the last letter: {rules.final_class(lemma, rule_file)}."
        )

with tab_rules:
    if rule_file:
        st.metric(
            "Held-out accuracy on the seed",
            f'{100 * rule_file["held_out_accuracy"]:.1f}%',
        )
        st.write(
            "**Back vowels:**",
            rule_file["back_vowels"],
            "**Front vowels:**",
            rule_file["front_vowels"],
        )
        st.write("**Classes of final letters:**", " | ".join(rule_file["classes"]))
        st.write("**Notes of the agent:**", rule_file["notes"])
        st.subheader("Suffix rules (counted from the seed)")
        st.dataframe(rule_file["suffixes"], width="stretch")
        st.subheader("Hypotheses tested")
        st.dataframe(rule_file["history"], width="stretch")
        st.line_chart(
            [100 * h["held_out_accuracy"] for h in rule_file["history"]],
            y_label="held-out accuracy (%)",
        )
        if trace_path(chosen).exists():
            st.subheader("Trace of the run")
            st.json(summarise(read_trace(trace_path(chosen))), expanded=False)
            st.dataframe(read_trace(trace_path(chosen)), width="stretch")

with tab_run:
    model = st.selectbox("Model (from models.json)", list(load_models()))
    seed = st.select_slider("Seed lemmas", [10, 25, 50, 100], value=25)
    steps = st.slider("Maximum steps", 1, 30, MAX_STEPS)
    resume = st.checkbox("Continue from the last run of this model on this page")
    if st.button("Run"):
        log = st.container(height=500)
        try:
            path = asyncio.run(
                # Own name: never overwrite the saved runs of the evaluation.
                induce(model, seed, "web", steps, resume, on_event=log.text)
            )
            st.success(f"Saved {path}. Reload the page to select it.")
        except Exception as error:  # no key, model server not running, ...
            st.error(f"The run failed: {error}")

with tab_results:
    for name in ("accuracy.png", "induction.png"):
        if (RESULTS / name).exists():
            st.image(str(RESULTS / name))
    if (RESULTS / "summary.md").exists():
        st.markdown((RESULTS / "summary.md").read_text(encoding="utf-8"))
