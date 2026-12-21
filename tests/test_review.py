"""Exact p-values and comparisons that must notice missing or misplaced data."""

import csv
import gzip
import itertools
import json
import random
import shutil
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd

from replication.compare_v2 import compare
from replication.recompute_v2 import check_tests
from social_matter.paired import binomial_exact, holm, scientific, sign_flip_exact
from social_matter.shuffle import shuffle_inner
from social_matter.design import make_arms

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "results" / "v2-main"


def test_tiny_p_values_are_not_zero():
    tests = pd.read_csv(MAIN / "tests.csv", dtype=str).set_index("test_id")
    assert all(Decimal(p) > 0 for column in ("p_value", "p_holm") for p in tests[column])
    assert tests.loc["S1", "p_holm"] == "2.05861E-467"
    assert tests.loc["K1", "p_holm"] == "1.85847E-360"
    assert sum(Decimal(p) < Decimal("0.05") for p in tests["p_holm"]) == 15
    assert scientific(binomial_exact(0, 2000)) == "1.74196E-602"
    assert holm([Fraction(1, 10**400), Fraction(1, 10**401)])[1] == Fraction(2, 10**401)


def test_sign_flip_against_every_choice_of_signs():
    for seed in range(40):
        rng = random.Random(seed)
        values = [rng.choice([-2, -1, 0, 1, 2]) for _ in range(rng.randint(0, 9))]
        sizes = [abs(v) for v in values if v]
        totals = [abs(sum(a * b for a, b in zip(sizes, signs)))
                  for signs in itertools.product([1, -1], repeat=len(sizes))]
        expected = Fraction(sum(t >= abs(sum(values)) for t in totals), len(totals))
        assert sign_flip_exact(values) == expected


def saved_outcomes():
    results = {}
    with gzip.open(MAIN / "runs.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            results.setdefault((r["experiment_id"], r["arm"]), {})[r["set_id"]] = r["outcome"]
    return results


def test_check_of_the_tests_table(tmp_path):
    import tomllib
    plan = tomllib.loads((MAIN / "config.toml").read_text())["confirmatory"]
    results = saved_outcomes()
    table = pd.read_csv(MAIN / "tests.csv", dtype=str, keep_default_na=False)

    def check(frame):
        frame.to_csv(tmp_path / "tests.csv", index=False)
        return check_tests(tmp_path, results, plan)

    assert check(table) == []
    assert check(table.iloc[::-1]) == []  # another order of rows is fine
    swapped = table.copy()
    swapped.loc[[0, 1], "test_id"] = ["S1", "R1"]
    assert set(check(swapped)) == {"R1", "S1"}
    zero = table.copy()
    zero.loc[1, "p_value"] = "0"
    assert check(zero) == ["S1"]
    assert check(table.iloc[:-1]) == ["list"]


def test_a_missing_set_is_noticed(tmp_path):
    saved, again = tmp_path / "saved", tmp_path / "again"
    for folder, sets in ((saved, 4), (again, 3)):
        folder.mkdir()
        rows = pd.DataFrame({"set_id": range(sets), "value": range(sets)})
        for name in ("runs", "initial"):
            rows.to_csv(folder / f"{name}.csv.gz", index=False)
        pd.DataFrame({"graph_id": [f"v2-50-{i:04d}-x" for i in range(sets)]}).to_csv(
            folder / "graphs.csv.gz", index=False)
        (folder / "manifest.json").write_text(json.dumps({"sha256_uncompressed": {"edges": "x"}}))
    assert compare(saved, again, 3) == []
    assert compare(saved, again, 4) == ["sets"]
    shutil.rmtree(again)
    shutil.copytree(saved, again)
    assert compare(saved, again, 4) == []
    (again / "manifest.json").write_text(json.dumps({"sha256_uncompressed": {"edges": "y"}}))
    assert compare(saved, again, 4) == ["edges"]


def test_inner_shuffle_reaches_its_target_and_keeps_the_rest():
    for seed, share in itertools.product(range(5), (0.1, 0.5)):
        graphs, groups, _ = make_arms(seed, [f"lattice-{share}"], 4, 50, 8, 0.02)
        edges = [tuple(sorted(e)) for e in graphs[f"lattice-{share}"].edges]
        for option in ({"tries": 4000}, {"replaced": 0.8, "max_tries": 100000}):
            made = shuffle_inner(edges, groups, np.random.default_rng(seed), **option)
            cross = lambda links: {e for e in links if groups[e[0]] != groups[e[1]]}  # noqa: E731
            assert cross(made.edges) == cross(edges)
            assert len(set(made.edges)) == len(edges) and all(a < b for a, b in made.edges)
            degree = np.bincount(np.array(made.edges).ravel(), minlength=200)
            assert (degree == 8).all()
            inner = set(edges) - cross(edges)
            assert made.replaced == len(inner - set(made.edges)) / len(inner)
            if "replaced" in option:
                assert 0.8 <= made.replaced <= 0.8 + 2 / len(inner)
    assert shuffle_inner(edges, groups, np.random.default_rng(0), replaced=0.8, max_tries=50) is None


def test_reach_splits_into_filling_the_group_and_leaving_it():
    """THM-007 on all saved runs of version 2 where the same networks were used."""
    runs = pd.read_csv(MAIN / "runs.csv.gz")
    keys = ["set_id", "arm"]
    whole = runs[runs["experiment_id"].eq("EXP-09")].set_index(keys)["external_share"]
    for count in (3, 5, 10):
        part = runs[runs["experiment_id"].eq(f"EXP-07-initial{count}")].set_index(keys)
        best = whole.reindex(part.index)
        assert (part["external_share"] <= best + 1e-12).all()
        full = part["origin_share"].eq(1)
        assert np.allclose(part.loc[full, "external_share"], best[full])
