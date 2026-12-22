"""Interface in three views of the saved results of study 1.

    streamlit run dashboard/app.py
"""

import sys
import tomllib
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT / "dashboard", ROOT / "analysis"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import views  # noqa: E402
from analyze import pairs_table  # noqa: E402

from social_matter import external_share, simulate  # noqa: E402
from social_matter.experiment import initial_nodes  # noqa: E402
from social_matter.records import load  # noqa: E402

SOURCES = {
    "Example file": (ROOT / "data/synthetic/valid", "Small test file. Not evidence."),
    "Pilot": (ROOT / "results/pilot", "Pilot runs. Used to plan the study, never in the main analysis."),
    "Official results": (ROOT / "results/main", "Main runs, executed after the protocol was frozen."),
}

st.set_page_config(page_title="SOCIAL MATTER", layout="wide")
st.title("SOCIAL MATTER")
st.caption("Synthetic networks and artificial rules. Sharing here is a rule, not an opinion.")


@st.cache_data
def results(folder):
    runs, steps = load(folder)
    return runs, steps


@st.cache_data
def saved(folder, experiment, pair):
    return views.saved_pair(folder, experiment, pair)


@st.cache_data
def free(seed):
    return views.free_pair(seed)


rule, networks_tab, results_tab = st.tabs(
    ["1. Understand the rule", "2. Compare the networks", "3. Read the results"])

with rule:
    k = st.radio("How many different friends must repeat it before you do?", [1, 2], index=1,
                 horizontal=True, key="rule_k")
    run = simulate(views.EXAMPLE, "AB", k)
    st.write("A and B start. Before moving the slider, guess who repeats the message next.")
    index = st.slider("Step", 0, len(run.steps) - 1, 0, key=f"rule_step_{k}")
    st.plotly_chart(views.example_figure(k, index), key="rule_chart")
    for line in views.explain(views.EXAMPLE, run, index):
        st.write(line)
    st.metric("Sharing now", f"{len(run.steps[index].shared) / 4:.0%}")
    if k == 2 and index == len(run.steps) - 1:
        st.info("D received the message from C only. One source is not enough, so D stays silent.")

with networks_tab:
    source = st.selectbox("Runs", [*SOURCES, "Free exploration"], key="network_source")
    if source == "Free exploration":
        st.warning("Free exploration. These runs are not part of any reported result.")
        a, b, c = st.columns(3)
        seed = int(a.number_input("Seed", 0, 9999, 1, key="free_seed"))
        threshold = int(b.number_input("Threshold k", 1, 8, 2, key="free_k"))
        count = int(c.number_input("Initial sharers", 0, 50, 5, key="free_initial"))
        pair, groups = free(seed)
        origin = 0
        chosen = initial_nodes(groups, count, "origin", origin, seed)
    else:
        folder, note = SOURCES[source]
        st.info(note)
        table = results(folder)[0]
        a, b = st.columns(2)
        experiment = a.selectbox("Experiment", list(table["experiment_id"].unique()), key="network_exp")
        rows = table[table["experiment_id"].eq(experiment) & table["status"].eq("ok")]
        pair_id = b.selectbox("Pair", list(rows["pair_id"].unique()), key="network_pair")
        pair, groups, chosen, threshold = saved(folder, experiment, pair_id)
        origin = rows[rows["pair_id"].eq(pair_id)]["origin_group"].iloc[0]
    both = {arm: simulate(pair[arm], chosen, threshold) for arm in ("low", "high")}
    st.plotly_chart(views.comparison_figure(pair, groups, chosen, both), key="network_chart",
                    config={"displayModeBar": False})
    st.caption("Each node keeps its place in both networks. The four rings are the groups. "
               "One animation does not represent the experiment.")
    if pd.notna(origin):
        for column, arm in zip(st.columns(2), ("low", "high")):
            column.metric(f"Final external share, {views.ARM_NAMES[arm]}",
                          f"{external_share(both[arm], groups, int(origin)):.1%}")
    with st.expander("Counts per step"):
        st.dataframe(views.count_table(both), hide_index=True)

with results_tab:
    kind = st.radio("Results", ["Official results", "Pilot"], horizontal=True, key="result_source")
    folder, note = SOURCES[kind]
    st.info(note)
    runs, _ = results(folder)
    summary = pd.read_csv(folder / "summary.csv")
    design = tomllib.loads((folder / "config.toml").read_text())["design"]
    chosen_id = st.selectbox("Experiment", list(summary["experiment_id"]), key="result_exp")
    row = summary.set_index("experiment_id").loc[chosen_id]
    a, b, c = st.columns(3)
    a.metric("Mean at 10% cross-group ties", f"{row['mean_low']:.1%}")
    b.metric("Mean at 50% cross-group ties", f"{row['mean_high']:.1%}")
    c.metric("Mean difference", f"{100 * row['mean_difference']:.1f} points")
    pairs = pairs_table(runs)
    st.plotly_chart(views.differences_figure(pairs[pairs["experiment_id"].eq(chosen_id)], row),
                    key="result_chart")
    st.caption(f"{int(row['pairs'])} pairs, {int(row['pairs_failed'])} failed. Denominator: "
               f"{row['denominator']}. k={int(row['k'])}, {int(row['n'])} nodes in "
               f"{design['groups']} groups, {int(row['n_initial'])} initial sharers.")
    st.write(
        f"Spread to at least half of the denominator: on both networks in {row['large_both']:.0%} of "
        f"pairs, only at 10% in {row['large_only_low']:.0%}, only at 50% in "
        f"{row['large_only_high']:.0%}, on neither in {row['large_neither']:.0%}.")
    with st.expander("All experiments"):
        st.dataframe(summary, hide_index=True)
    a, b, c = st.columns(3)
    a.download_button("Configuration", (folder / "config.toml").read_bytes(), f"{folder.name}.toml")
    b.download_button("Runs (CSV)", (folder / "runs.csv").read_bytes(), f"{folder.name}-runs.csv")
    c.download_button("Summary (CSV)", (folder / "summary.csv").read_bytes(), f"{folder.name}-summary.csv")
