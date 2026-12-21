"""Figures and data for the interface. No Streamlit here, so it can be tested."""

import math
from pathlib import Path

import networkx as nx
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from social_matter import simulate
from social_matter.graphs import make_pair

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = nx.Graph([("A", "C"), ("B", "C"), ("C", "D")])
EXAMPLE_POSITIONS = {"A": (0, 1), "B": (0, -1), "C": (1, 0), "D": (2, 0)}
INK, MUTED, EDGE = "#191919", "#666666", "#c2c2c2"
# Each state has its own symbol and size, so color is never the only cue.
STATES = {
    "Initial sharer": ("diamond", "#6a4ce2", 13),
    "Shared": ("circle", "#257de0", 10),
    "Exposed, not sharing": ("triangle-up", "#f47230", 10),
    "Not exposed": ("circle-open", "#9c9c9c", 7),
}
ARM_NAMES = {"low": "10% cross-group ties", "high": "50% cross-group ties"}


def state(node, step, initial) -> str:
    if node in initial:
        return "Initial sharer"
    if node in step.shared:
        return "Shared"
    return "Exposed, not sharing" if node in step.exposed else "Not exposed"


def explain(graph, run, index) -> list[str]:
    """Name the sources behind every change between step index-1 and index."""
    if index == 0:
        return ["Start: " + ", ".join(sorted(map(str, run.steps[0].shared))) + " share."]
    before = run.steps[index - 1].shared
    return [
        f"{node} shares after hearing it from "
        + " and ".join(sorted(str(v) for v in graph[node] if v in before)) + "."
        for node in sorted(run.steps[index].new, key=str)
    ]


def positions(groups) -> dict:
    """Same place for a node in both networks: four rings, one per group."""
    size = sum(g == 0 for g in groups.values())
    centers = [(-1.3, 1.3), (1.3, 1.3), (-1.3, -1.3), (1.3, -1.3)]
    return {
        i: (centers[g][0] + math.cos(2 * math.pi * i / size),
            centers[g][1] + math.sin(2 * math.pi * i / size))
        for i, g in groups.items()
    }


def _edge_trace(graph, place):
    x, y = [], []
    for a, b in graph.edges:
        x += [place[a][0], place[b][0], None]
        y += [place[a][1], place[b][1], None]
    return go.Scatter(x=x, y=y, mode="lines", hoverinfo="skip", showlegend=False,
                      line={"color": EDGE, "width": 1 if len(graph) < 10 else 0.3})


def _node_traces(graph, place, step, initial, legend, labels=False):
    for name, (symbol, color, size) in STATES.items():
        nodes = [v for v in graph if state(v, step, initial) == name]
        yield go.Scatter(
            x=[place[v][0] for v in nodes], y=[place[v][1] for v in nodes],
            mode="markers+text" if labels else "markers",
            text=[str(v) for v in nodes], textposition="top center",
            marker={"symbol": symbol, "color": color, "size": size * (2 if labels else 1),
                    "line": {"width": 1, "color": color if "open" in symbol else "white"}},
            name=name, legendgroup=name, showlegend=legend,
            hovertemplate="node %{text}<br>" + name + "<extra></extra>",
        )


def _clean(fig, height):
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.update_layout(height=height, margin={"l": 0, "r": 0, "t": 40, "b": 0},
                      plot_bgcolor="white", paper_bgcolor="white", font_color=INK,
                      legend={"orientation": "h", "y": -0.02, "yanchor": "top"})


def example_figure(k: int, index: int) -> go.Figure:
    step = simulate(EXAMPLE, "AB", k).steps[index]
    fig = go.Figure([_edge_trace(EXAMPLE, EXAMPLE_POSITIONS)])
    fig.add_traces(list(_node_traces(EXAMPLE, EXAMPLE_POSITIONS, step, set("AB"), True, True)))
    _clean(fig, 320)
    fig.update_xaxes(range=[-0.4, 2.4])
    fig.update_yaxes(range=[-1.6, 1.7])
    return fig


def count_table(runs: dict) -> pd.DataFrame:
    """Counts per step for both networks, in the format of steps.csv."""
    return pd.DataFrame(
        [(arm, s.index, len(s.exposed), len(s.shared), len(s.new))
         for arm, run in runs.items() for s in run.steps],
        columns=["arm", "step", "exposed_count", "shared_count", "new_shared_count"],
    )


def comparison_figure(networks: dict, groups: dict, initial, runs: dict) -> go.Figure:
    """Both networks side by side with play, pause and a step slider."""
    place = positions(groups)
    chosen = set(initial)
    last = max(len(r.steps) for r in runs.values()) - 1

    def step_of(arm, t):
        steps = runs[arm].steps
        return steps[min(t, len(steps) - 1)]

    def titles(t):
        return [f"{ARM_NAMES[a]}<br>shared: {len(step_of(a, t).shared)} of {len(groups)}"
                for a in ("low", "high")]

    fig = make_subplots(1, 2, subplot_titles=titles(0), horizontal_spacing=0.02)
    moving = []
    for column, arm in enumerate(("low", "high"), 1):
        fig.add_trace(_edge_trace(networks[arm], place), 1, column)
        for trace in _node_traces(networks[arm], place, step_of(arm, 0), chosen, column == 1):
            moving.append(len(fig.data))
            fig.add_trace(trace, 1, column)
    heads = [a.to_plotly_json() for a in fig.layout.annotations]
    frames = []
    for t in range(last + 1):
        data = [x for arm in ("low", "high")
                for x in _node_traces(networks[arm], place, step_of(arm, t), chosen, arm == "low")]
        frames.append(go.Frame(
            name=str(t), data=data, traces=moving,
            layout={"annotations": [{**h, "text": x} for h, x in zip(heads, titles(t))]}))
    fig.frames = frames
    _clean(fig, 620)
    now = {"mode": "immediate", "transition": {"duration": 0}}
    fig.update_layout(
        margin={"t": 60, "b": 130},
        legend={"y": -0.17},
        updatemenus=[{
            "type": "buttons", "direction": "right", "x": 0, "y": -0.06, "xanchor": "left",
            "yanchor": "top", "showactive": False,
            "buttons": [
                {"label": "Play", "method": "animate", "args": [None, {
                    **now, "frame": {"duration": 700, "redraw": True}, "fromcurrent": True}]},
                {"label": "Pause", "method": "animate", "args": [[None], {
                    **now, "frame": {"duration": 0, "redraw": False}}]},
                {"label": "Reset", "method": "animate", "args": [["0"], {
                    **now, "frame": {"duration": 0, "redraw": True}}]},
            ]}],
        sliders=[{
            "x": 0.28, "len": 0.72, "y": -0.03, "currentvalue": {"prefix": "Step "},
            "steps": [{"label": str(t), "method": "animate", "args": [[str(t)], {
                **now, "frame": {"duration": 0, "redraw": True}}]} for t in range(last + 1)]}],
    )
    return fig


def saved_pair(folder, experiment_id: str, pair_id: str):
    """Rebuild one saved run pair from edges.csv.gz and initial.csv."""
    folder = Path(folder)
    edges = pd.read_csv(folder / "edges.csv.gz")
    initial = pd.read_csv(folder / "initial.csv", keep_default_na=False)
    runs = pd.read_csv(folder / "runs.csv")
    row = runs[(runs["experiment_id"] == experiment_id) & (runs["pair_id"] == pair_id)].iloc[0]
    n = int(row["n"])
    networks = {}
    for arm in ("low", "high"):
        graph = nx.empty_graph(n)
        part = edges[edges["graph_id"] == f"{pair_id}-{arm}"]
        graph.add_edges_from(part[["a", "b"]].itertuples(index=False, name=None))
        networks[arm] = graph
    match = initial[(initial["experiment_id"] == experiment_id) & (initial["pair_id"] == pair_id)]
    chosen = [int(v) for v in match["nodes"].iloc[0].split()]
    groups = {i: i // (n // 4) for i in range(n)}
    return networks, groups, chosen, int(row["k"])


def free_pair(seed: int):
    pair = make_pair(seed, 0.1, 0.5)
    return {"low": pair.low, "high": pair.high}, pair.groups


def differences_figure(pairs: pd.DataFrame, summary: pd.Series) -> go.Figure:
    """Every pair, with the mean and its interval."""
    values = 100 * pairs["difference"].sort_values().reset_index(drop=True)
    fig = go.Figure(go.Scatter(
        x=values.index + 1, y=values, mode="markers", name="One pair",
        marker={"color": "#84b9f3", "size": 6},
        hovertemplate="difference %{y:.1f} points<extra></extra>"))
    low, mean, high = (100 * summary[c] for c in ("ci_low", "mean_difference", "ci_high"))
    fig.add_hrect(low, high, fillcolor="#f47230", opacity=0.35, line_width=0)
    fig.add_hline(mean, line={"color": INK, "width": 2, "dash": "dash"},
                  annotation_text=f"mean {mean:.1f} (95% interval {low:.1f} to {high:.1f})",
                  annotation_position="top left")
    fig.update_layout(height=420, plot_bgcolor="white", paper_bgcolor="white", font_color=INK,
                      margin={"l": 10, "r": 10, "t": 10, "b": 10}, showlegend=False)
    fig.update_xaxes(title="Pairs, ordered by difference", showgrid=False)
    fig.update_yaxes(title="50% minus 10% (percentage points)", gridcolor="#e7e7e7",
                     zerolinecolor=EDGE)
    return fig
