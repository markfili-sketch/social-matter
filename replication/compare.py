"""Compare two result folders (SM19). Every value except `commit` must be identical.

    python -m replication.compare results/main /tmp/again
"""

import csv
import gzip
import sys
from pathlib import Path

FILES = ("runs.csv", "steps.csv", "graphs.csv", "initial.csv", "edges.csv.gz", "summary.csv")


def rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as f:
        for row in csv.DictReader(f):
            row.pop("commit", None)
            yield row


def main():
    a, b = map(Path, sys.argv[1:3])
    different = []
    for name in FILES:
        same = list(rows(a / name)) == list(rows(b / name))
        print(f"{name}: {'identical' if same else 'DIFFERENT'}")
        if not same:
            different.append(name)
    return bool(different)


if __name__ == "__main__":
    sys.exit(main())
