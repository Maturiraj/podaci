"""Usporedba obrazaca s odvojenim, prethodno pregledanim skupom HRV-a."""

from collections import Counter, defaultdict
from hrv_pregled import OUTPUT, write_csv, FOLDER, ARCHIVE, classify_stem, extract, pdf_pages, read_csv


def main():
    rows = read_csv(FOLDER / "Pitanja.csv")
    previous = {row["ID"]: row for row in rows if row["Status"] == "Pregledano"}
    groups = defaultdict(list)
    for row in previous.values():
        groups[row["Ispit"], row["SHA256"]].append(row)
    found = Counter()
    failures = Counter()
    audit = []
    for (exam, digest), group in groups.items():
        questions = {
            number: (page, kind, body)
            for number, page, kind, body in extract(exam, pdf_pages(ARCHIVE, digest))
        }
        for previous_row in group:
            number = previous_row["Broj"]
            page, kind, body = questions[number]
            assert (
                str(page) == previous_row["PDF stranica"]
                and kind == previous_row["Tip"]
            )
            result = classify_stem(previous_row, body)
            if result is None:
                continue
            outcome, plan, evidence = result
            comparable = previous_row["Ishodi"] == outcome
            audit.append([previous_row["ID"],previous_row["Ishodi"],outcome,previous_row["Plan"],plan,evidence,"Da" if comparable else "Ne"])
            found[evidence, comparable] += 1
            if not comparable:
                failures[evidence, outcome, previous_row["Ishodi"]] += 1
    OUTPUT.mkdir(exist_ok=True)
    write_csv("Kontrola.csv", ["ID","Raniji ishod","Obrazac","Raniji plan","Plan obrasca","Razlog","Isti ishod"], sorted(audit))
    print("Prethodno pregledanih:", len(previous))
    print("S novim automatskim signalom:", sum(found.values()))
    print("Podudaranje ishoda:", sum(n for (_, agree), n in found.items() if agree))
    for evidence in sorted({key for key, _ in found}):
        print(
            f"{found[evidence, True]:3d} / {found[evidence, False]+found[evidence, True]:3d}  {evidence}"
        )
    for (evidence, outcome, previous_outcome), count in failures.most_common(15):
        print(count, outcome, previous_outcome, evidence)


if __name__ == "__main__":
    main()
