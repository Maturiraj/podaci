"""Lokalni indeks knjižica klasičnih i manjinskih jezika."""
import argparse
import csv
import hashlib
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import fitz

from ostali_rokovi_veze import suggest


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "rokovi-obradeni" / "Ostali"
SUBJECTS = ("LAT-A", "LAT-B", "GRK", "CES", "SRP", "MAG", "ITA")
COVERS = {
    "LAT-A": "latinski jezik", "LAT-B": "latinski jezik", "GRK": "grcki jezik",
    "CES": "cesky jazyk", "SRP": "српски језик", "MAG": "magyar nyelv",
    "ITA": "lingua e letteratura italiana",
}
NAMES = re.compile(r"kljuc|rjesenj|ocjenj|prag|bodovan|koncept|formul|tablic|odgovor|uput|obrazloz|brosur|ispunjen")
NUMBER = re.compile(r"^\s*(\d{1,3})(?:\.(\d{1,2}))?[ \t]*[.)](?:[\s\u00a0]|$)(.*)")
TAB_NUMBER = re.compile(r"^\s*(\d{1,2})[ \t]*\t(.*)")
WRITING_COVER = re.compile(r"pisemna prace|essze|есеј|prova scritta|tema scritto")
WRITING_PROMPT = {
    "CES": re.compile(r"napiste|vypracujte|zadani pisemne prace|zvolte si"),
    "SRP": re.compile(r"напишите школски есеј|полазно питање|смјернице|смернице"),
    "MAG": re.compile(r"irjon|ertelmezze|elemezze|fejtse ki|irja meg|szempontokat|valasszon"),
    "ITA": re.compile(r"elabora(?:te)?|svolgi|produci|scrivi|stesura del|traccia \d|sviluppa il titolo"),
}
OPTION = re.compile(r"^\s*[A-FА-БВГДЂЕ](?:[.)]|\t)(?:\s|$)")
CLASSICAL_CUE = re.compile(
    r"gramaticki odred|potpuno opisite|odredite sluzbu|odredite funkciju|"
    r"odredite vrstu podcrtan|dopunite prijevod|dopunite recenic|prevedite |"
    r"u sljedecim zadatcima|u sljedecim zadacima"
)
GROUPED = re.compile(r"povez|upari|pridruz|abbina|collega|associa|parosits|rendelj|повеж|споји|prirad")
SHORT = re.compile(r"dopuni|napisi|prevedi|dopln|egeszitse|допуни|напиши|traduci|completa")
DATE_WORD = re.compile(r"^(sijecnja|veljace|ozujka|travnja|svibnja|lipnja|srpnja|kolovoza|rujna|listopada|studenoga|prosinca)\b")


@dataclass(frozen=True)
class Mark:
    page: int
    position: int
    x: float
    number: int
    sub: int
    stem: str
    named: bool


def normal(text):
    return "".join(char for char in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(char))


def read(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write(name, columns, rows):
    with (OUT / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


def lines(page):
    flags = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
    block_lines = (
        line for block in page.get_text("dict", flags=flags)["blocks"] for line in block.get("lines", ())
    )
    return sorted(((line["bbox"][1], line["bbox"][0], "".join(span["text"] for span in line["spans"]))
                 for line in block_lines), key=lambda row: (round(row[0]), row[1]))


def archive_input(level, packs, documents, archive):
    seen = set()
    for package in packs:
        for record in documents[package["ID paketa"]]:
            path = normal(record["Datoteka"])
            if int(record["Broj stranica"]) < 5 or NAMES.search(path):
                continue
            digest = record["SHA256"]
            if digest in seen:
                continue
            seen.add(digest)
            raw = (archive / digest[:2] / digest).read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError(f"Oštećen arhivski PDF {digest}.")
            with fitz.open(stream=raw, filetype="pdf") as doc:
                cover = " ".join(normal(doc[0].get_text()).split())
                if COVERS[level] not in cover:
                    continue
                if level in ("LAT-A", "LAT-B") and ("visa razina" if level == "LAT-A" else "osnovna razina") not in cover:
                    continue
                if re.search(r"szoveggyujtemeny|zbirka tekstova|raccolta dei testi", cover):
                    continue
                variant = ""
                if level == "ITA":
                    if "livello superiore" in cover:
                        variant = "A"
                    elif "livello base" in cover:
                        variant = "B"
                role = "Pisanje" if WRITING_COVER.search(cover) else "Test"
                cover_id = re.search(r"\b(?:LAT ?[AB]|GRK|CES|SRP|MAG|ITA)(?: ?[AB])?(?: IK-[123])? D-S\d+\b", doc[0].get_text(), re.I)
                yield variant, role, package, record, raw, cover_id[0] if cover_id else ""


def get_mark(page, position, x, text, plan):
    match = NUMBER.match(text)
    if match:
        n, sub, stem = match.groups()
        if not 1 <= int(n) <= 120 or (sub and int(sub) > 10):
            return None
        stem = stem.strip()
        if DATE_WORD.match(normal(stem)):
            return None
        return Mark(page, position, x, int(n), int(sub or 0), stem, bool(stem))
    if plan == "ITA" and (match := TAB_NUMBER.match(text)):
        return Mark(page, position, x, int(match[1]), 0, match[2].strip(), False)
    return None


def choose_sequence(marks):
    """Pronađi sve uzastopne tiskane brojeve od 1, uz prednost stvarnih redaka zadataka."""
    by_number = defaultdict(list)
    for mark in marks:
        if not mark.sub and mark.x < 98:
            by_number[mark.number].append(mark)
    if not by_number[1]:
        return []
    scores = {mark: (3 if mark.named else 0, [mark]) for mark in by_number[1]}
    number = 2
    while scores:
        following = {}
        for mark in by_number.get(number, ()):
            earlier = [(score, history) for prev, (score, history) in scores.items() if prev.position < mark.position]
            if earlier:
                score, history = max(earlier, key=lambda pair: pair[0])
                following[mark] = (score + (3 if mark.named else 0), history + [mark])
        if not following:
            break
        scores = following
        number += 1
    return max(scores.values(), key=lambda pair: pair[0])[1]


def tasks(document, plan):
    content = []
    markers = []
    for page_number, page in enumerate(document, 1):
        for y, x, text in lines(page):
            if y < 50 or y > page.rect.height - 65:
                continue
            if page_number >= 4 and 43 <= x <= 115:
                mark = get_mark(page_number, len(content), x, text, plan)
                if mark:
                    markers.append(mark)
            content.append(text)
    bases = choose_sequence(markers)
    if len(bases) < 10:
        return []
    result = []
    previous = -1
    group_context = ""
    for pos, chosen in enumerate(bases):
        end = bases[pos + 1].position if pos + 1 < len(bases) else len(content)
        if plan.startswith("LAT") or plan == "GRK":
            for text in content[max(previous + 1, chosen.position - 55):chosen.position]:
                candidate = normal(text)
                if candidate.strip().startswith("0."):
                    group_context = ""
                if CLASSICAL_CUE.search(candidate):
                    group_context = text
        previous = chosen.position
        parts = [
            mark for mark in markers
            if mark.sub and mark.number == chosen.number and chosen.position < mark.position < end
        ]
        if parts and [part.sub for part in parts] != list(range(1, len(parts) + 1)):
            parts = []
        for i, marker in enumerate([chosen, *parts]):
            finish = parts[i].position if i < len(parts) else end
            chunk = content[marker.position + 1:min(finish, marker.position + 12)]
            first_option = next((j for j, text in enumerate(chunk) if OPTION.match(text)), len(chunk))
            stem = " ".join([marker.stem, *chunk[:first_option]])[:700]
            stem_norm = normal(stem)
            if marker == chosen and parts:
                form = "Skupina s potpitanjima"
            elif GROUPED.search(stem_norm):
                form = "Povezivanje"
            elif first_option < len(chunk):
                form = "Zadatak izbora"
            elif SHORT.search(stem_norm):
                form = "Otvoreni odgovor"
            else:
                form = "Oblik nije razlučen"
            label = str(marker.number) if not marker.sub else f"{marker.number}.{marker.sub}"
            result.append((label, marker.page, form, "Tiskana numeracija", stem + "\n" + group_context))
    return result


def writing(document, plan):
    cue = WRITING_PROMPT[plan]
    matches = [
        page + 1 for page in range(3, len(document))
        if cue.search(normal(document[page].get_text()))
    ]
    if matches:
        page = matches[0]
        return [("E", page, "Pisanje", "Uputa za pisanje", "")]
    return [("E", 1, "Pisanje", "Samo naslovnica", "")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arhiva", type=Path, default=ROOT.parent / "izvori-skripti" / "objekti")
    args = parser.parse_args()
    packages = defaultdict(list)
    documents = defaultdict(list)
    for plan in SUBJECTS:
        for row in read(f"rokovi/{plan}.csv"):
            packages[plan, int(row["Godina"]), row["Rok"]].append(row)
    for row in read("podaci/PDF.csv"):
        documents[row["Paket"]].append(row)

    catalog = {}
    chapters = set()
    for plan in SUBJECTS:
        catalog.update({row["ID"]: row for row in read(f"analiza/{plan}/Katalog.csv") if row["Vrsta"] == "Kataloška stavka"})
        chapters.update(row["Poglavlje"] for row in read(f"analiza/{plan}/Plan.csv"))

    records = []
    links = []
    books = []
    gaps = []
    for (plan, year, session), packs in sorted(packages.items()):
        selected = defaultdict(list)
        for variant, role, package, record, raw, cover_id in archive_input(plan, packs, documents, args.arhiva):
            with fitz.open(stream=raw, filetype="pdf") as doc:
                cells = writing(doc, plan) if role == "Pisanje" else tasks(doc, plan)
            if cells:
                selected[variant, role].append((package, record, cover_id, cells))
        if not selected:
            gap = "U arhivskim PDF-ovima nije potvrđena ispitna knjižica. Sama stranica roka ne potvrđuje održani ispit."
            gaps.append((plan, year, session, "Cijeli rok", gap, " | ".join(sorted({row["Objava"] for row in packs}))))
        variants = {variant for variant, _ in selected}
        for variant in sorted(variants):
            for role in ("Test", "Pisanje") if plan in WRITING_PROMPT else ("Test",):
                choices = selected.get((variant, role), ())
                if not choices:
                    gaps.append((plan, year, session, role, "Nije potvrđena knjižica ove sastavnice.", " | ".join(sorted({row["Objava"] for row in packs}))))
                    continue
                if len(choices) > 1:
                    gaps.append((plan, year, session, role, "Više mogućih knjižica. Prednost ima dokument s više razlučenih čestica odnosno cjelovitijom uputom.", " | ".join(sorted({row["Objava"] for row in packs}))))
                package, record, cover_id, cells = max(
                    choices, key=lambda row: (len(row[3]), row[3][0][3] != "Samo naslovnica", int(row[1]["Broj stranica"]))
                )
                edition = f"{plan}-{year}-{session}" + (f"-{variant}" if variant else "")
                book = f"{edition}-{'E' if role == 'Pisanje' else 'T'}"
                source = (package["ID paketa"], record["Datoteka"], record["SHA256"], package["URL"], package["Objava"])
                books.append((book, edition, plan, year, session, variant, role, cover_id, len(cells), *source))
                for label, page, form, method, text in cells:
                    identifier = f"{edition}-{label}"
                    records.append((identifier, plan, edition, year, session, variant, book, label, page, form, method, *source))
                    outcome, chapter, status, reason = suggest(plan, form, method, text)
                    full = f"{plan}-{outcome}" if outcome else ""
                    item = catalog[full] if full else None
                    if chapter and chapter not in chapters:
                        raise ValueError(f"Nepostojeće poglavlje {chapter}")
                    links.append((identifier, plan, full, chapter, status, reason, item["Referenca"] if item else ""))

    assert len(records) == len({row[0] for row in records}) == len(links)
    assert all(record[0] == link[0] for record, link in zip(records, links, strict=True))
    write("Cestice", ["Čestica", "Plan", "Izdanje", "Godina", "Rok", "Povijesna razina", "Knjižica", "Broj",
                     "PDF stranica", "Oblik", "Dokaz", "Paket", "Datoteka", "SHA256", "NCVVO", "Objava"], records)
    write("Veze", ["Čestica", "Plan", "Ishod", "Poglavlje", "Status", "Dokaz", "Katalog"], links)
    write("Knjizice", ["Knjižica", "Izdanje", "Plan", "Godina", "Rok", "Povijesna razina", "Sastavnica",
                       "Tiskana oznaka", "Zapisi", "Paket", "Datoteka", "SHA256", "NCVVO", "Objava"], books)
    outcome_counts = Counter(row[2] for row in links if row[2])
    write("Pokrivenost", ["Plan", "Ishod", "Poglavlja u katalogu", "Prijedlozi veza", "NCVVO"], (
        (key.rsplit("-", 2)[0], key, row["Plan"], outcome_counts[key], row["Referenca"])
        for key, row in catalog.items()
    ))
    write("Nedostatci", ["Plan", "Godina", "Rok", "Sastavnica", "Nalaz", "NCVVO"], gaps)
    print("Rokovi s izvorom:", dict(Counter(key[2] for key in {(row[3], row[4], row[2]) for row in books})))
    print("Čestice:", dict(Counter(row[1] for row in records)))
    print("Veze:", dict(Counter(row[4] for row in links)))


if __name__ == "__main__":
    main()
