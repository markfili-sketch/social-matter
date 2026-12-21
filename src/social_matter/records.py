"""Read and validate result files (schemas/runs.json, schemas/steps.json).

Nothing is dropped or repaired: `load` raises with every problem found.
"""

import json
from pathlib import Path

import pandas as pd

SCHEMAS = Path(__file__).resolve().parents[2] / "schemas"


class ValidationError(ValueError):
    pass


def schema(name: str) -> dict:
    return json.loads((SCHEMAS / f"{name}.json").read_text())


def _columns(frame: pd.DataFrame, name: str) -> list[str]:
    spec = schema(name)
    if list(frame.columns) != list(spec["columns"]):
        return [f"{name}: columns must be {list(spec['columns'])}"]
    problems = []
    failed = frame["status"].eq("failed") if "status" in frame else pd.Series(False, frame.index)
    for column, rule in spec["columns"].items():
        values = frame[column]
        missing = values.isna()
        if not rule.get("nullable"):
            bad = missing & ~failed if rule.get("outcome") else missing
            if bad.any():
                problems.append(f"{name}.{column}: missing value")
        if rule.get("outcome") and (~missing & failed).any():
            problems.append(f"{name}.{column}: a failed run must not report an outcome")
        present = values[~missing]
        if rule["type"] in ("integer", "number"):
            numbers = pd.to_numeric(present, errors="coerce")
            if numbers.isna().any():
                problems.append(f"{name}.{column}: not a number")
                continue
            if rule["type"] == "integer" and (numbers % 1 != 0).any():
                problems.append(f"{name}.{column}: not an integer")
            if (numbers < rule.get("min", -float("inf"))).any() or (
                numbers > rule.get("max", float("inf"))
            ).any():
                problems.append(f"{name}.{column}: out of range")
        elif "values" in rule and not present.isin(rule["values"]).all():
            problems.append(f"{name}.{column}: must be one of {rule['values']}")
    if frame.duplicated(spec["unique"]).any():
        problems.append(f"{name}: duplicate {', '.join(spec['unique'])}")
    return problems


def problems(runs: pd.DataFrame, steps: pd.DataFrame) -> list[str]:
    """Return every inconsistency, or an empty list."""
    found = _columns(runs, "runs") + _columns(steps, "steps")
    if found:
        return found

    for key, pair in runs.groupby(["experiment_id", "pair_id"]):
        if sorted(pair["arm"]) != ["high", "low"]:
            found.append(f"incomplete pair {key}")
        if pair[["seed_graph", "seed_initial", "n", "k", "n_initial"]].nunique().gt(1).any():
            found.append(f"arms of pair {key} differ in seed, n, k or n_initial")
    failed = runs["status"].eq("failed")
    if runs.loc[failed, "note"].isna().any():
        found.append("a failed run has no note")

    if unknown := set(steps["run_id"]) - set(runs["run_id"]):
        found.append(f"steps refer to unknown runs: {sorted(unknown)[:3]}")
    if set(runs.loc[failed, "run_id"]) & set(steps["run_id"]):
        found.append("a failed run has steps")
    if absent := set(runs.loc[~failed, "run_id"]) - set(steps["run_id"]):
        found.append(f"runs without steps: {sorted(absent)[:3]}")
    if found:
        return found

    s = steps.sort_values(["run_id", "step"]).merge(
        runs[["run_id", "n", "n_initial", "final_share", "exposed_share", "steps_to_stop"]],
        on="run_id",
    )
    first = ~s.duplicated("run_id")
    last = ~s.duplicated("run_id", keep="last")
    before = s.groupby("run_id")["shared_count"].shift(fill_value=0)
    checks = {
        "a count exceeds n": (s[["exposed_count", "shared_count"]].gt(s["n"], axis=0)).any(axis=1),
        "steps are not numbered from 0": s["step"] != s.groupby("run_id").cumcount(),
        "shared_count is not the running sum of new_shared_count":
            s["shared_count"] != before + s["new_shared_count"],
        "a step after 0 has no new sharers": ~first & (s["new_shared_count"] < 1),
        "step 0 does not match n_initial": first & (s["shared_count"] != s["n_initial"]),
        "last step does not match final_share":
            last & ((s["shared_count"] / s["n"] - s["final_share"]).abs() > 1e-9),
        "last step does not match exposed_share":
            last & ((s["exposed_count"] / s["n"] - s["exposed_share"]).abs() > 1e-9),
        "last step does not match steps_to_stop": last & (s["step"] != s["steps_to_stop"]),
    }
    return [f"{text}: {s.loc[bad, 'run_id'].iloc[0]}" for text, bad in checks.items() if bad.any()]


def load(folder) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read runs.csv and steps.csv from `folder`, or raise ValidationError."""
    folder = Path(folder)
    text = {c: "string" for c, r in schema("runs")["columns"].items() if r["type"] == "string"}
    runs = pd.read_csv(folder / "runs.csv", dtype=text)
    steps = pd.read_csv(folder / "steps.csv", dtype={"run_id": "string"})
    if found := problems(runs, steps):
        raise ValidationError("\n".join(found))
    return runs, steps
