"""Provjera javnih tablica bez privatne arhive."""

from analiza import plans, root, read, data
from collections import Counter


def check(k):
    f = root / k
    packs, docs, targets = data(k)
    pages = {(r[0], r[1], r[5]): int(r[2]) for r in docs}
    chapters = {a["i"] for a in plans[k]["a"]}
    assert {r[0] for r in read(f / "Plan.csv")} == chapters, k
    assert {r[0] for r in read(f / "Ulazi.csv")} == set(packs), k
    assert {r[0] for r in read(f / "Katalog.csv")} == set(targets), k
    if not (f / "Pitanja.csv").exists():
        return
    rows = read(f / "Pitanja.csv")
    assert len(rows) == len(set(r[0] for r in rows))
    edges = []
    for r in rows:
        assert (
            0 < int(r[15]) <= pages[r[12], r[13], r[14]] and r[16] == packs[r[12]][8]
        ), r[0]
        if r[8] == "Izuzeto":
            assert not any(r[5:8])
            continue
        assert set(r[6].split("|")) <= chapters, r[0]
        for x in r[5].split("|"):
            edges.append([r[0], x, targets[x][6], targets[x][-1]])
    assert sorted(edges) == sorted(read(f / "Veze.csv"))
    counts = Counter(r[1] for r in edges)
    assert {r[0]: int(r[2]) for r in read(f / "Ishodi.csv")} == {
        x: counts[x] for x in targets
    }
    assert {r[0] for r in read(f / "Bez-primjera.csv")} == set(targets) - set(counts)
    assert {r[0] for r in read(f / "Za-pregled.csv")} == {
        r[0] for r in rows if r[8] not in ("Izuzeto", "Pregledano")
    }
    if k == "HRV":
        assert len(rows) == 5222 and len(read(f / "Skripte.csv")) == 28
        for e, role, pack, h, n in read(f / "Izbor.csv"):
            assert (pack, n, h) in pages
        assert sum(r[8] == "Izuzeto" for r in rows) == 16
        assert len(set(r[1] for r in rows)) == 66
        for e in set(r[1] for r in rows):
            units = [r for r in rows if r[1] == e]
            assert len(units) == (
                82 if e[:4] < "2012" else 81 if e[:4] < "2023" else 64
            ), e
            if e[:4] >= "2023":
                assert {r[2] for r in units} == {str(n) for n in range(1, 58)} | {
                    f"58.{n}" for n in range(1, 6)
                } | {"S1", "E1"}
    print(k, len(rows), "zapisa,", len(edges), "veza")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Pokreni bez opcije -O.")
    assert set(plans) == {r[0] for r in read(root / "Predmeti.csv")}
    for k in plans:
        check(k)
    print("Provjereno planova:", len(plans))
