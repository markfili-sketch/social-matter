"""Check that a repeated run has the same rows as the saved one (set by set).

    python -m replication.compare_v2 results/v2-main build/v2

The repeated folder may hold only the first sets, because each set depends on its
own seeds alone. Every value except `commit` must be identical.
"""

import csv
import gzip
import sys
from pathlib import Path


def rows(folder, name, sets):
    with gzip.open(Path(folder) / f"{name}.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            r.pop("commit", None)
            index = int(r["set_id"]) if "set_id" in r else int(r["graph_id"].split("-")[2])
            if index < sets:
                yield r


def main():
    saved, again = sys.argv[1:3]
    with gzip.open(Path(again) / "runs.csv.gz", "rt", newline="") as f:
        sets = 1 + max(int(r["set_id"]) for r in csv.DictReader(f))
    bad = 0
    for name in ("runs", "graphs", "initial"):
        a, b = (list(rows(x, name, sets)) for x in (saved, again))
        print(f"{name}: {len(b)} rows, first {sets} sets, {'identical' if a == b else 'DIFFERENT'}")
        bad += a != b or not b
    return bad


if __name__ == "__main__":
    sys.exit(main())
