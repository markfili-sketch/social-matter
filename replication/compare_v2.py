"""Check that a repeated run has the same rows as the saved one.

    python -m replication.compare_v2 results/v2-main build/v2-200 200
    python -m replication.compare_v3 results/v3-main build/v3-100 100

The number of sets is stated by the caller. The repeated folder must hold exactly those
sets, complete. Every value except `commit` must be identical. When all sets are repeated,
the checksum of the edges is compared too.
"""

import csv
import gzip
import json
import sys
from pathlib import Path


def rows(folder, name, sets=None):
    with gzip.open(Path(folder) / f"{name}.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            r.pop("commit", None)
            index = int(r["set_id"]) if "set_id" in r else int(r["graph_id"].split("-")[2])
            if sets is None or index < sets:
                yield r


def compare(saved, again, sets):
    """Return the names of the tables that differ."""
    present = {int(r["set_id"]) for r in rows(again, "runs")}
    if present != set(range(sets)):
        print(f"expected sets 0 to {sets - 1}, found {len(present)} sets")
        return ["sets"]
    wrong = []
    for name in ("runs", "graphs", "initial"):
        a, b = list(rows(saved, name, sets)), list(rows(again, name))
        print(f"{name}: {len(b)} rows, {sets} sets, {'identical' if a == b else 'DIFFERENT'}")
        if a != b or not b:
            wrong.append(name)
    total = 1 + max(int(r["set_id"]) for r in rows(saved, "runs"))
    if sets == total:
        a, b = (json.loads((Path(x) / "manifest.json").read_text())["sha256_uncompressed"]["edges"]
                for x in (saved, again))
        print(f"edges: {'identical' if a == b else 'DIFFERENT'}")
        if a != b:
            wrong.append("edges")
    return wrong


def main():
    return bool(compare(sys.argv[1], sys.argv[2], int(sys.argv[3])))


if __name__ == "__main__":
    sys.exit(main())
