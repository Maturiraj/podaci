"""Indeks hrvatskih ispitnih knjižica iz Matematike bez objave teksta ili ključa."""
import argparse
import csv
import hashlib
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import fitz

from mat_rokovi_ishodi import classify


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "rokovi-obradeni" / "MAT"
NUMBER = re.compile(r"^\s*(\d{1,2})(?:\.(\d{1,2}))?\.(?:[\s\u00a0]|$)")
SECTION = re.compile(r"^(i{1,3})[.]\s+zadat[ck][ia]\s+(visestruk\w*|kratk\w*|produzen\w*)")
TRANSLATION = re.compile(
    r"(?:^|[^a-z])(?:ita|it|srp|sr|srpski|tal|mag|mad|ma|madarski|talijanski)(?:[^a-z]|$)"
    r"|(?:ljeto|jesen|prvi|drugi|mat[ab])(?:ita|srp|mag|mad)"
)
DATE_WORD = re.compile(r"^(sijecnja|veljace|ozujka|travnja|svibnja|lipnja|srpnja|kolovoza|rujna|listopada|studenoga|prosinca)\b")
OPTION = re.compile(r"^\s*[A-D][.)](?:\s|$)")
SECTION_NAMES = ("Višestruki izbor", "Kratki odgovor", "Produženi odgovor")


@dataclass(frozen=True)
class Marker:
    number: int
    part: int
    page: int
    line: int
    x: float
    remainder: str
    section: int


def normal(value):
    letters = unicodedata.normalize("NFKD", value.lower())
    return "".join(char for char in letters if not unicodedata.combining(char))


def read(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write(name, columns, rows):
    with (OUT / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


def indexed_sources():
    editions = defaultdict(list)
    for level in "AB":
        for row in read(f"rokovi/MAT-{level}.csv"):
            editions[level, int(row["Godina"]), row["Rok"]].append(row)
    pdfs = defaultdict(list)
    for document in read("podaci/PDF.csv"):
        pdfs[document["Paket"]].append(document)
    return editions, pdfs


def candidates(packs, pdfs):
    for package in packs:
        for record in pdfs[package["ID paketa"]]:
            path = normal(record["Datoteka"])
            if int(record["Broj stranica"]) < 10:
                continue
            if re.search(r"kljuc|rjesenj|bodovan|koncept|formul|tablic|odgovor|prag|uput|ispunjen", path):
                continue
            translated = bool(TRANSLATION.search(path) or TRANSLATION.search(normal(package["URL"])))
            if not translated:
                yield package, record


def select(level, packs, pdfs, archive):
    books = {}
    for package, record in candidates(packs, pdfs):
        digest = record["SHA256"]
        if digest in books:
            continue
        data = (archive / digest[:2] / digest).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Oštećen arhivski PDF {digest}")
        with fitz.open(stream=data, filetype="pdf") as doc:
            cover = normal(doc[0].get_text())
            label = "visa razina" if level == "A" else "osnovna razina"
            if "matematika" not in cover or label not in cover:
                continue
            marker = re.search(r"MAT[AB][.]\d+[.]HR[.]R[.]K1[.]\d+|MAT [AB] D-S\d+", doc[0].get_text(), re.I)
            books[digest] = package, record, data, marker[0] if marker else ""
    if len(books) != 1:
        raise ValueError(f"Broj hrvatskih knjižica: {len(books)}")
    return next(iter(books.values()))


def page_lines(page):
    flags = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
    lines = []
    for block in page.get_text("dict", flags=flags)["blocks"]:
        for line in block.get("lines", ()):
            x, y, _, _ = line["bbox"]
            if y < 50 or y > page.rect.height - 65:
                continue
            value = "".join(span["text"] for span in line["spans"])
            lines.append((y, x, value))
    return sorted(lines, key=lambda row: (round(row[0]), row[1]))


def extract(doc, level, year, session):
    lines = []
    markers = []
    section = 0
    for page_number, page in enumerate(doc, 1):
        for y, x, value in page_lines(page):
            heading = SECTION.match(normal(value).strip())
            if heading:
                section = len(heading[1])
            if not section:
                continue
            index = len(lines)
            lines.append(value)
            match = NUMBER.match(value)
            if not match or not 44 <= x <= 111:
                continue
            number, part = int(match[1]), int(match[2] or 0)
            if not 1 <= number <= 45 or part > 8:
                continue
            if x > 87 and not part:
                continue
            remainder = value[match.end():].strip()
            if DATE_WORD.match(normal(remainder)):
                continue
            if (level, year, session, number, part) == ("A", 2010, "I", 29, 1) and x < 60:
                # The shared stem and first subquestion were both printed as 29.1.
                part = 0
            markers.append(Marker(number, part, page_number, index, x, remainder, section))

    entries = {}
    for i, marker in enumerate(markers):
        key = marker.number, marker.part
        if key in entries:
            raise ValueError(f"Dvostruka oznaka {key} na PDF str. {marker.page}")
        end = markers[i + 1].line if i + 1 < len(markers) else len(lines)
        pieces = [marker.remainder]
        for piece in lines[marker.line + 1:end]:
            if OPTION.match(piece) or SECTION.match(normal(piece).strip()):
                break
            if re.search(r"pozor|prostor za|odgovor\s*:|^MAT |^MATA\.|^MATB\.", piece.strip(), re.I):
                break
            if re.fullmatch(r"[\d\s]+", piece):
                continue
            pieces.append(piece.strip())
        entries[key] = marker, " ".join(pieces)

    expected = (45 if level == "A" else 35) if year >= 2025 else (
        (40 if level == "A" else 30) if year >= 2022 else (30 if level == "A" else 28)
    )
    actual = {number for number, _ in entries}
    if actual != set(range(1, expected + 1)):
        raise ValueError(f"Neočekivan slijed oznaka: nedostaje {sorted(set(range(1, expected + 1)) - actual)}, višak {sorted(actual - set(range(1, expected + 1)))}")
    for number in sorted(actual):
        parts = sorted(part for n, part in entries if n == number and part)
        if parts and parts != list(range(1, max(parts) + 1)):
            raise ValueError(f"Nelogičan slijed potpitanja {number}: {parts}")
    return entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arhiva", type=Path, default=ROOT.parent / "izvori-skripti" / "objekti")
    args = parser.parse_args()
    editions, pdfs = indexed_sources()

    catalog = {}
    for level in "AB":
        for row in read(f"analiza/MAT-{level}/Katalog.csv"):
            if row["Vrsta"] == "Kataloška stavka":
                catalog[row["ID"]] = row

    editions_rows = []
    questions = []
    warnings = []
    annual = defaultdict(Counter)
    outcome_counts = defaultdict(Counter)
    statuses = Counter()
    seen = set()
    for (level, year, session), packs in sorted(editions.items()):
        edition = f"MAT-{level}-{year}-{session}"
        try:
            package, record, raw, booklet = select(level, packs, pdfs, args.arhiva)
            with fitz.open(stream=raw, filetype="pdf") as doc:
                entries = extract(doc, level, year, session)
        except (ValueError, FileNotFoundError) as error:
            warnings.append((edition, str(error), " | ".join(sorted({row["Objava"] for row in packs}))))
            continue

        grouped = {number for number, part in entries if part}
        counter = Counter()
        implied = {number for number in grouped if (number, 0) not in entries}
        keys = set(entries) | {(number, 0) for number in implied}
        for number, part in sorted(keys):
            marker, stem = entries.get((number, part), entries.get((number, 1), (None, "")))
            label_kind = "Tiskana oznaka"
            if not part and number in implied:
                label_kind = "Skupina prema potpitanju"
            if not part and (level, year, session, number) == ("A", 2010, "I", 29):
                label_kind = "Skupina prema ponovljenoj oznaci 29.1"
            label = str(number) if not part else f"{number}.{part}"
            identifier = f"{edition}-{label}"
            parent_id = f"{edition}-{number}" if part else ""
            parent_text = entries.get((number, 0), (None, ""))[1] if part else ""
            short_id, status, signal = classify(level, stem, parent_text)
            if not part and number in grouped:
                status, signal, short_id = "Zajednički uvod", "Ishode tražiti po pojedinim potpitanjima.", ""
            catalog_id = f"MAT-{level}-{short_id}" if short_id else ""
            outcome = catalog[catalog_id] if catalog_id else None
            if outcome:
                outcome_counts[catalog_id][status] += 1
            statuses[level, status] += 1
            counter[status] += 1
            seen.add(identifier)
            questions.append((
                identifier, edition, level, year, session, label, label_kind, parent_id, marker.page, SECTION_NAMES[marker.section - 1],
                status, catalog_id, outcome["Plan"] if outcome else "", signal, outcome["Referenca"] if outcome else "",
            ))
        count = len({number for number, _ in entries})
        subparts = sum(bool(part) for _, part in entries)
        annual[level, year].update(counter)
        annual[level, year].update({"Rokovi": 1, "Glavni brojevi": count, "Potpitanja": subparts})
        editions_rows.append((
            edition, level, year, session, booklet, count, subparts, len(implied), len(keys), counter["Izričit signal"], counter["Prijedlog"], counter["Bez veze"], counter["Izvan kataloga"],
            record["Broj stranica"], package["ID paketa"], record["Datoteka"], record["SHA256"], package["URL"], package["Objava"],
        ))

    assert len(questions) == len(seen)
    assert all(not question[7] or question[7] in seen for question in questions)
    assert sum(row[5] + row[6] for row in editions_rows) == len(questions)
    assert len(catalog) == 72
    assert len(editions_rows) + len(warnings) == len(editions)
    write("Rokovi", ["ID roka", "Razina", "Godina", "Rok", "Oznaka knjižice", "Glavni brojevi", "Potpitanja",
                    "Glavni brojevi samo iz potpitanja", "Zapisi", "Izričit signal", "Prijedlog", "Bez veze", "Izvan kataloga",
                    "PDF stranice", "Paket", "Datoteka", "SHA-256", "NCVVO paket", "NCVVO objava"], editions_rows)
    write("Zadatci", ["ID", "ID roka", "Razina", "Godina", "Rok", "Oznaka zadatka", "Vrsta oznake", "ID glavnog broja",
                     "PDF stranica", "Vrsta", "Status veze", "Ishod", "Plan", "Obrazloženje", "Katalog"], questions)
    write("Pokrivenost", ["ID", "Zahtjev", "Plan", "Izričit signal", "Prijedlog", "Nalaz", "Katalog"], (
        (key, row["Zahtjev"], row["Plan"], outcome_counts[key]["Izričit signal"], outcome_counts[key]["Prijedlog"],
         "Ima izravan signal" if outcome_counts[key]["Izričit signal"] else
         "Ima samo prijedlog" if outcome_counts[key]["Prijedlog"] else "Nema veze ovom metodom", row["Referenca"])
        for key, row in catalog.items()
    ))
    fields = ("Rokovi", "Glavni brojevi", "Potpitanja", "Izričit signal", "Prijedlog", "Bez veze", "Izvan kataloga", "Zajednički uvod")
    write("Godine", ["Razina", "Godina", *fields], (
        (level, year, *(counts[field] for field in fields)) for (level, year), counts in sorted(annual.items())
    ))
    write("Neobrađeni", ["ID roka", "Zapreka", "NCVVO objava"], warnings)
    print(f"Rokovi: {len(editions_rows)}/{len(editions)}. Zapisi: {len(questions)}.")
    print(dict(statuses))
    for warning in warnings:
        print(warning[:2])


if __name__ == "__main__":
    main()
