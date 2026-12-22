"""Get the published village surveys and turn them into networks.

The files come from the R package netdiffuseR (MIT license), at one fixed commit, and are
checked against their SHA-256. They are kept in build/ and are not part of this
repository: they describe real, unnamed people.
"""

import hashlib
import urllib.request
from pathlib import Path

import pandas as pd

COMMIT = "8558472b582bc7ef49d2072fc492920b3fd1b4b9"
URL = "https://raw.githubusercontent.com/USCCANA/netdiffuseR/{}/data/{}.rdata"
SHA256 = {
    "kfamily": "b1b07eec22b5f2dd58cc8230553ba0669a615bdf7db5619281954b55de52a24b",
    "brfarmers": "d8ee09f7b39e95542520e2f17ae3db7ad9829abeb2beface7e4c307f1ef7ae16",
}


def fetch(name, folder=Path("build/outside-data")) -> Path:
    path = folder / f"{name}.rdata"
    if not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL.format(COMMIT, name), timeout=60) as reply:
            path.write_bytes(reply.read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256[name]:
        raise ValueError(f"{path} is not the expected file")
    return path


def villages(name) -> dict[int, dict]:
    """Return, for each village, `names` (who named whom, by position) and `toa`.

    A named person counts only when also interviewed in the same village. Time of adoption
    is None for people who had not adopted, coded in the source as the last value.
    """
    import rdata

    table = rdata.read_rda(fetch(name))[name].reset_index(drop=True)
    asked = [c for c in table.columns if c.startswith("net") and c[3:].isdigit()]
    never = int(table["toa"].max())
    result = {}
    for village, part in table.groupby("village"):
        place = {int(person): i for i, person in enumerate(part["id"])}
        if len(place) != len(part):
            raise ValueError(f"repeated person in village {village}")
        names = set()
        for i, row in enumerate(part[asked].itertuples(index=False)):
            for named in row:
                if not pd.isna(named) and int(named) in place and place[int(named)] != i:
                    names.add((i, place[int(named)]))
        toa = [None if int(t) == never else int(t) for t in part["toa"]]
        result[int(village)] = {"names": sorted(names), "toa": toa}
    return result


def undirected(village) -> list[tuple[int, int]]:
    """Two people are tied when at least one named the other."""
    return sorted({tuple(sorted(pair)) for pair in village["names"]})
