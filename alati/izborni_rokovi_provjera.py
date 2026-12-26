"""Neovisna provjera ključeva, stranicâ i referenci spremljenog izvatka."""

import argparse
from collections import Counter
import re

from izborni_rokovi import OUT, ROOT, GROUPS, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skupina", choices=GROUPS, default="Izborni")
    args = parser.parse_args()
    directory = OUT.parent / args.skupina
    subjects = GROUPS[args.skupina]
    units = rows(directory / "Cestice.csv")
    if args.skupina == "Izborni":
        # U tim knjižicama zadnja dva broja izlaze iz ranije granice 90.
        pages = {r["Čestica"]:int(r["PDF stranica"]) for r in units}
        for year,first,second in [(2018,34,36),(2019,36,34),(2020,46,48),(2021,48,34)]:
            for term,start in [("I",first),("II",second)]:
                for n in (91,92):
                    key=f"GEO-{year}-{term}-K2-P{n}"
                    assert pages[key]==start+2*(n-91),key
    books = rows(directory / "Knjizice.csv")
    edges = rows(directory / "Veze.csv")
    sessions = rows(directory / "Rokovi.csv")
    reverse = rows(directory / "Ishodi.csv")
    pdfs = rows(ROOT / "podaci/PDF.csv")
    catalog = {
        subject: {row["ID"] for row in rows(ROOT / "analiza" / subject / "Katalog.csv")}
        for subject in subjects
    }
    plans = {
        subject: {
            row["Poglavlje"] for row in rows(ROOT / "analiza" / subject / "Plan.csv")
        }
        for subject in subjects
    }

    indexed_pdfs = {
        (row["Paket"], row["Datoteka"], row["SHA256"]): int(row["Broj stranica"])
        for row in pdfs
    }
    indexed_sessions = {
        (subject, src["Godina"], src["Rok"], src["ID paketa"]): src["URL"]
        for subject in subjects
        for src in rows(ROOT / "rokovi" / f"{subject}.csv")
    }
    by_book = {row["Knjižica ID"]: row for row in books}
    by_unit = {row["Čestica"]: row for row in units}
    assert len(books) == len(by_book) and len(units) == len(by_unit)
    worklist = {
        (subject, year, session) for subject, year, session, _ in indexed_sessions
    }
    assert len(sessions) == len(worklist)
    assert {(row["Predmet"], row["Godina"], row["Rok"]) for row in sessions} == worklist

    by_unit_counts = Counter(row["Knjižica ID"] for row in units)
    by_session_counts = Counter(
        (row["Predmet"], row["Godina"], row["Rok"]) for row in units
    )
    for book in books:
        key = book["Paket"], book["Datoteka"], book["SHA256"]
        assert indexed_pdfs[key] == int(book["PDF stranica ukupno"])
        assert by_unit_counts[book["Knjižica ID"]] == int(book["Izdvojene čestice"])
    for row in units:
        book = by_book[row["Knjižica ID"]]
        for field in (
            "Predmet",
            "Godina",
            "Rok",
            "Paket",
            "SHA256",
            "NCVVO",
            "Datoteka",
        ):
            assert row[field] == book[field]
        assert int(row["PDF stranica"]) in range(
            1, int(book["PDF stranica ukupno"]) + 1
        )
        assert (
            indexed_sessions[row["Predmet"], row["Godina"], row["Rok"], row["Paket"]]
            == row["NCVVO"]
        )
        assert re.fullmatch(r"[1-9]\d?(?:\.[1-9]\d?)?", row["Broj"])
        assert row["Čestica"] in {
            row["Knjižica ID"] + "-" + marker + row["Broj"] for marker in "PEA"
        }
        if row["Vrsta"] == "esej":
            assert row["Čestica"] == row["Knjižica ID"] + "-E" + row["Broj"]
        assert not row["Nadređena oznaka"] or row["Broj"].startswith(
            row["Nadređena oznaka"] + "."
        )
    for session in sessions:
        assert by_session_counts[
            session["Predmet"], session["Godina"], session["Rok"]
        ] == int(session["Izdvojene čestice"])

    assert set(by_unit) == {row["Čestica"] for row in edges}
    assert len(edges) == len(
        {(row["Čestica"], row["Ishod"], row["Poglavlje"]) for row in edges}
    )
    for row in edges:
        subject = by_unit[row["Čestica"]]["Predmet"]
        assert row["Predmet"] == subject and row["Dokaz"]
        assert not row["Ishod"] or row["Ishod"] in catalog[subject]
        assert not row["Poglavlje"] or row["Poglavlje"] in plans[subject]
        if row["Status"] == "Bez prijedloga":
            assert not row["Ishod"] and not row["Poglavlje"]

    assert {row["Ishod"] for row in reverse} == set.union(*catalog.values())
    outcomes = Counter(
        (row["Ishod"], row["Status"] == "Ručni pilot-prijedlog")
        for row in edges
        if row["Ishod"]
    )
    for row in reverse:
        assert outcomes[row["Ishod"], True] == int(row["Ručni primjeri"])
        assert outcomes[row["Ishod"], False] == int(row["Strojni prijedlozi"])

    pilot = {
        r["Čestica"]: r
        for r in rows(ROOT / "pilot/Cestice.csv")
        if r["Plan"] in subjects
    }
    differing = [
        identifier
        for identifier, source in pilot.items()
        if identifier not in by_unit
        or any(by_unit[identifier][f] != source[f] for f in ("PDF stranica", "SHA256"))
    ]
    print(
        f"{len(units)} čestica, {len(books)} knjižica, {len(sessions)} rokova, {len(edges)} redaka veza."
    )
    print(
        f"Pilot: {len(pilot) - len(differing)} od {len(pilot)} istih oznaka, stranica i otisaka PDF-a."
    )
    print("Odstupanja u pilotu:", " | ".join(differing) if differing else "nema")


if __name__ == "__main__":
    main()
