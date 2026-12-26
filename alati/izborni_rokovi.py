"""Lokalni pregled hrvatskih knjižica iz osam izbornih predmeta, bez pitanja i ključeva u izlazu."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
import hashlib
from pathlib import Path
import re
import unicodedata

import fitz

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "rokovi-obradeni" / "Izborni"
SUBJECTS = dict(
    zip(
        "SOC KEM FIZ BIO INF POV GEO PSI".split(),
        "sociologija kemija fizika biologija informatika povijest geografija psihologija".split(),
    )
)
DODATNI = {
    "LOG": "logika",
    "FIL": "filozofija",
    "PIG": "politika i gospodarstvo",
    "VJE": "vjeronauk",
    "ETI": "etika",
    "LIU": "likovna umjetnost",
    "GLU": "glazbena umjetnost",
}
GROUPS = {"Izborni": SUBJECTS, "Dodatni": DODATNI}
WRITING_PLAN = {"FIL": "FIL-24", "ETI": "ETI-19", "LIU": "LIU-26"}

ALL_SUBJECTS = SUBJECTS | DODATNI

FOREIGN = re.compile(
    r"(?:ita|srp|mag|hun|srb|ces)\.zip$|(?<![a-z])(?:ita|ital|tal|mag|mad|hun|srb|srp|sr|ces|cze|slo)(?![a-z])"
)
SUPPLEMENT = re.compile(
    r"ispunjen|s[a]?\s*(?:tocn\w*\s*)?odgovor|rjesenj|kljuc|tablic|pomoc|periodn|prilog|formul|\bpse\b|\bkoncept\b|\buput[aeiou]|\blo\b|distraktor|prag|(?:^|/)\._|\bt d(?:\b|[-_])"
)
BOOK_MARK = re.compile(r"isp[i]?t\w*.*knjiz|\bik\s*[- ]?\s*[12]\b|\bd-s\d+")
NUMBER = re.compile(r"^\s*(\d{1,2})\.(?:(\d{1,2})\.?)?(?=\s+|$)")
NUMBER_WITHOUT_DOT = re.compile(r"^\s*(\d{1,2})(?:\t+\.\s*|\s+)(?=[A-ZČĆŽŠĐ])")
OPTIONS = re.compile(r"(?m)(?:^|\n)\s*A[.)](?=\s)")
EXPECTED = re.compile(
    r"(?:ova\s+)?(?:ispitna\s+)?knjizica\s+sadrzi\s+(?:ukupno\s+)?(\d{1,2})\s+zadat"
)


# Oznake potvrđene OCR-om na stranicama bez tekstnoga sloja. Otisak
# ograničava primjenu na točno pregledanu inačicu knjižice BIO 2016-I.
OCR_ITEMS = {
    "5edb0431cbe9eaa342df036dee69899998ac448f0e928426e1d5ce1011293de4": {
        58: (11, (1, 2, 3)),
        61: (14, (1, 2, 3, 4)),
    }
}


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write(directory, name, fields, records):
    with (directory / name).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def ascii_text(text):
    text = unicodedata.normalize("NFKC", text).casefold().replace("đ", "d")
    return "".join(
        char
        for char in unicodedata.normalize("NFKD", text)
        if not unicodedata.combining(char)
    )


def plain(text):
    return " ".join(ascii_text(text).split())


def candidate_name(subject, source, index):
    name = ascii_text(index["Datoteka"])
    url = ascii_text(source["URL"]).replace("%20", " ")
    if FOREIGN.search(name) or FOREIGN.search(url) or SUPPLEMENT.search(name):
        return False
    if int(index["Broj stranica"]) < 5:
        return False
    tail = name.rsplit("/", 1)[-1]
    return bool(
        BOOK_MARK.search(tail)
        or (
            index["Procjena vrste"] == "Moguća knjižica"
            and (subject.lower() in tail or ALL_SUBJECTS[subject] in tail)
        )
    )


def part_name(name):
    name = ascii_text(name).rsplit("/", 1)[-1]
    match = re.search(r"\bik\s*[- ]?\s*([12])\b|knjiz\w*\s+([12])\b", name)
    return int(match.group(1) or match.group(2)) if match else 0


@dataclass(frozen=True)
class Line:
    page: int
    x: float
    y: float
    text: str
    bold: bool


@dataclass(frozen=True)
class Anchor:
    number: int
    sub: int
    line: int
    page: int
    x: float
    bold: bool
    prompt: bool
    virtual: bool = False
    ocr: bool = False
    component: str = ""


def lines_from_pdf(objects, digest):
    path = objects / digest[:2] / digest
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError("SHA256 dokumenta ne odgovara indeksu")
    lines = []
    cover = []
    count = 0
    with fitz.open(path, filetype="pdf") as doc:
        count = len(doc)
        for page_no, page in enumerate(doc, 1):
            flags = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
            raw = page.get_text("dict", flags=flags)["blocks"]
            for block in raw:
                for line in block.get("lines", ()):
                    spans = line["spans"]
                    if not spans:
                        continue
                    text = unicodedata.normalize(
                        "NFKC", "".join(s["text"] for s in spans)
                    ).strip()
                    if not text:
                        continue
                    if page_no <= 4:
                        cover.append(text)
                    x0, y0, *_ = line["bbox"]
                    if page_no >= 2 and 0.045 <= (y := y0 / page.rect.height) <= 0.94:
                        lines.append(
                            Line(
                                page_no,
                                x0 / page.rect.width,
                                y,
                                text,
                                bool(spans[0]["flags"] & 16),
                            )
                        )
    lines.sort(key=lambda line: (line.page, round(line.y * 300), line.x))
    return lines, plain(" ".join(cover)), count


def anchors_from_lines(lines):
    anchors = []
    for position, line in enumerate(lines):
        if line.x > 0.61 or line.y < 0.065:
            continue
        found = NUMBER.match(line.text)
        if not found or found[1].startswith("0"):
            continue
        number, sub = int(found[1]), int(found[2] or 0)
        if not 1 <= number <= 99 or sub > 30:
            continue
        suffix = line.text[found.end() :].lstrip()
        following = (
            lines[position + 1].text
            if position + 1 < len(lines) and lines[position + 1].page == line.page
            else ""
        )
        following = suffix or following
        # Broj može stajati samostalno, uz rečenicu, tablicu ili računski izraz.
        prompt = bool(re.match(r"[^\W\d_]\w{1,}|[A-F][).]", following, re.UNICODE))
        anchors.append(
            Anchor(number, sub, position, line.page, line.x, line.bold, prompt)
        )
    return anchors


def best_chain(candidates, allow_noninitial=False):
    """Pronađi dokazivi rastući slijed. Brojevi izvan slijeda ostaju bez ID-a."""
    if not candidates:
        return []
    x_hist = Counter(round(a.x * 80) for a in candidates)
    max_hist = max(x_hist.values())
    last_by_number = defaultdict(list)
    previous = []
    scores = []
    for i, current in enumerate(candidates):
        x_weight = x_hist[round(current.x * 80)] / max_hist
        weight = 3 + 0.85 * x_weight + 0.35 * current.bold + 0.35 * current.prompt
        if current.x > 0.43:
            weight -= 0.8
        score = weight + (5 if current.number == 1 else (0 if allow_noninitial else -5))
        parent = None
        for difference in range(1, 5):
            for j in last_by_number[current.number - difference]:
                former = candidates[j]
                close = abs(former.x - current.x)
                if current.page < former.page:
                    continue
                new = (
                    scores[j]
                    + weight
                    + (0.25 if close <= 0.035 else 0)
                    - (difference - 1) * 2.8
                )
                if current.page - former.page > 4:
                    new -= (current.page - former.page - 4) * 0.75
                if new > score:
                    score, parent = new, j
        previous.append(parent)
        scores.append(score)
        last_by_number[current.number].append(i)
    tail = max(range(len(scores)), key=scores.__getitem__)
    chain = []
    while tail is not None:
        chain.append(candidates[tail])
        tail = previous[tail]
    chain.reverse()
    if not allow_noninitial and chain[0].number != 1:
        return []
    return chain


def fill_visible_gaps(lines, anchors, chain):
    filled = []
    for former, following in zip(chain, chain[1:]):
        filled.append(former)
        for missing in range(former.number + 1, following.number):
            children = [
                anchor
                for anchor in anchors
                if anchor.number == missing
                and former.line < anchor.line < following.line
            ]
            if [anchor.sub for anchor in children] == list(
                range(1, len(children) + 1)
            ) and len(children) >= 2:
                # Ne izvozimo fiktivni redak roditelja. ID-evi stvarno otisnutih
                # podzadataka ostaju povezani s brojem njihove skupine.
                filled.append(replace(children[0], sub=0, virtual=True))
                continue
            no_dot = []
            for position in range(former.line + 1, following.line):
                line = lines[position]
                match = NUMBER_WITHOUT_DOT.match(line.text)
                if (
                    match
                    and int(match[1]) == missing
                    and abs(line.x - former.x) <= 0.045
                    and (line.bold or "\t" in line.text)
                ):
                    no_dot.append(
                        Anchor(missing, 0, position, line.page, line.x, line.bold, True)
                    )
            if len(no_dot) == 1:
                filled.append(no_dot[0])
    if chain:
        filled.append(chain[-1])
    return sorted(filled, key=lambda anchor: anchor.line)


def question_items(lines, anchors, chain):
    by_position = defaultdict(list)
    for anchor in anchors:
        if anchor.sub:
            by_position[anchor.number].append(anchor)
    for i, parent in enumerate(chain):
        stop = chain[i + 1].line if i + 1 < len(chain) else len(lines)
        children = best_children(parent, by_position[parent.number], stop)
        if children:
            intro = body_text(lines, parent.line, children[0].line)
            for j, child in enumerate(children):
                end = children[j + 1].line if j + 1 < len(children) else stop
                yield child, intro + "\n" + body_text(lines, child.line, end)
        else:
            yield parent, body_text(lines, parent.line, stop)


def best_children(parent, candidates, stop):
    children = []
    next_sub = 1
    for anchor in candidates:
        initial_line = parent.line if parent.virtual else parent.line + 1
        if initial_line <= anchor.line < stop and anchor.sub == next_sub:
            children.append(anchor)
            next_sub += 1
    return children


def body_text(lines, start, end):
    selected = lines[start : min(end, start + 75)]
    texts = [line.text for line in selected]
    if texts:
        texts[0] = NUMBER.sub("", texts[0], count=1)
        texts[0] = NUMBER_WITHOUT_DOT.sub("", texts[0], count=1)
    return "\n".join(texts).strip()


def design_id(name, cover):
    code = re.search(r"d-s\d+", ascii_text(name)) or re.search(r"\bd-s\d+\b", cover)
    return code[0].upper() if code else ""


def writing_item(lines):
    headings = [(i, line) for i, line in enumerate(lines) if plain(line.text) == "esej"]
    topics = [
        (i, line)
        for i, line in enumerate(lines)
        if re.match(r"^(?:tema eseja|esejska tema)\b", plain(line.text))
    ]
    if not (headings or topics):
        return None
    if not re.search(
        r"pisan\w*.{0,15}eseja|napis\w*.{0,16}esej|tekst eseja|pisite esej",
        plain(" ".join(line.text for line in lines)),
    ):
        return None
    # Tekst može sadržavati više uzastopnih naputaka o istome radu.
    # U izvatku se upisuje jedna sastavnica, bez brojanja smjernica.
    i, line = (topics or headings)[0]
    return Anchor(1, 0, i, line.page, line.x, line.bold, True, component="E")


def content_sections(subject, part, lines):
    secondary = []
    essay = None
    is_essay_book = part == 2 and subject in {"FIL", "ETI", "LIU"}
    if is_essay_book or (part == 0 and subject in {"FIL", "ETI"}):
        essay = writing_item(lines)
        if essay and is_essay_book:
            return [], [], essay
        if essay:
            lines = [line for line in lines if line.page < essay.page]
    if subject == "LIU" and part == 0:
        opening = next(
            (
                line.page
                for line in lines
                if line.page > 20
                and re.match(r"^analiza likovn(?:oga|og) primjera", plain(line.text))
            ),
            None,
        )
        if opening:
            secondary = [line for line in lines if line.page >= opening]
            lines = [line for line in lines if line.page < opening]
    return lines, secondary, essay


def extract_book(subject, objects, source, index):
    name = index["Datoteka"]
    digest = index["SHA256"]
    part = part_name(name)
    lines, cover, pages = lines_from_pdf(objects, digest)
    if int(index["Broj stranica"]) != pages:
        raise ValueError("Broj stranica ne odgovara PDF indeksu")
    # BIO 2010-I, druga knjižica je sken. Na svakoj stranici 4–19
    # potvrđene su sve četiri oznake OCR-om (pdftoppm -scale-to 1800
    # -gray i tesseract --psm 6). Ne zaključuj o ishodu iz skena.
    if digest == "eabfe8f6e0bd96c5339f88b7460ee5ac221aa3e4c45c211bbf2888220ba574ec":
        if (subject, part, pages) != ("BIO", 2, 20):
            raise ValueError("Pogrešan indeks skenirane knjižice")
        return dict(
            name=name, digest=digest, source=source, part=part,
            design="D-S002", parents=16, first=41, last=56, signal="",
            items=[
                (Anchor(n, child, 0, n - 37, 0, False, False, ocr=True), "")
                for n in range(41, 57) for child in range(1, 5)
            ], pages=pages,
        )
    if len(cover) < 70:
        raise ValueError("Premalo strojno čitljiva sadržaja")
    if re.search(
        r"\b(?:prova di maturita|fisica fascicolo|fascicolo d.esame|drzavna matura na srpskom jeziku|erettsegi vizsga)\b",
        cover,
    ):
        raise ValueError("Naslovnica pokazuje da je knjižica prijevod")
    if not (ALL_SUBJECTS[subject] in cover or subject.lower() in plain(name)):
        raise ValueError("Predmet nije potvrđen na naslovnici ili u nazivu")
    early_pages = defaultdict(list)
    for line in lines:
        # FIL 2025.–2026. ima ocjenjivačke obrasce prije uputa na 9. stranici.
        if line.page <= (9 if subject == "FIL" and part == 0 else 6):
            early_pages[line.page].append(line.text)
    intro_pages = [
        page
        for page, page_lines in early_pages.items()
        if re.search(
            r"\bopce upute\b|\bispit traje\b.*\bispitn\w+ knjizic",
            plain(" ".join(page_lines)),
        )
    ]
    first_relevant = max(intro_pages, default=3)
    lines = [line for line in lines if line.page >= first_relevant]
    lines, secondary, essay = content_sections(subject, part, lines)
    if essay and not lines:
        return dict(
            name=name,
            digest=digest,
            source=source,
            part=part,
            design=design_id(name, cover),
            parents=1,
            first="esej",
            last="esej",
            signal="",
            items=[(essay, "")],
            pages=pages,
        )
    markers = anchors_from_lines(lines)
    if subject == "LOG":
        # U starijim knjižicama četvrti red obrasca postoji u tekstnom sloju,
        # ali je prekriven. Tri pitanja lijevo završavaju oznakom 1.3.
        if any(a.page == 4 and a.number == 1 and a.sub == 3 and a.x < .25 for a in markers):
            markers = [
                a for a in markers
                if not (a.page == 4 and a.number == 1 and a.sub == 4
                        and a.x > .5 and lines[a.line].y > .75
                        and lines[a.line].text == "1.4.")
            ]
    chain = best_chain([a for a in markers if a.sub == 0], allow_noninitial=part == 2)
    if len(chain) < (5 if part == 2 else 13):
        raise ValueError("Premalo uzastopnih vidljivih oznaka za pouzdano izdvajanje")
    chain = fill_visible_gaps(lines, markers, chain)
    items = list(question_items(lines, markers, chain))
    printed = {anchor.number for anchor in chain}
    scan_items = OCR_ITEMS.get(digest, {})
    for number, (page, children) in scan_items.items():
        if number in printed or not 1 <= page <= pages:
            raise ValueError(
                "Oznake skena ne odgovaraju očekivanim prazninama knjižice"
            )
        printed.add(number)
        items.extend(
            (Anchor(number, child, 0, page, 0, False, False, ocr=True), "")
            for child in children
        )
    # BIO 2016-I, K2. Na djelomično čitljivim stranicama provjereni su i
    # završni podzadatci (pdftoppm -scale-to 1900, tesseract --psm 6).
    if digest == "5edb0431cbe9eaa342df036dee69899998ac448f0e928426e1d5ce1011293de4":
        for number, child, page in [(51, 2, 4), (62, 4, 15)]:
            found = {a.sub for a, _ in items if a.number == number and a.page == page}
            if found == set(range(1, child + 1)):
                continue
            if found != set(range(1, child)):
                raise ValueError(f"Neočekivan slijed oznaka za BIO {number}")
            items.append((Anchor(number, child, 0, page, 0, False, False, ocr=True), ""))
    items.sort(key=lambda result: (result[0].number, result[0].sub))
    missing = sorted(set(range(chain[0].number, chain[-1].number + 1)) - printed)
    expected = EXPECTED.search(cover)
    signal = (
        ("Praznine u vidljivom slijedu: " + ", ".join(map(str, missing)))
        if missing
        else ""
    )
    second_count = 0
    if secondary:
        secondary_markers = anchors_from_lines(secondary)
        second_chain = best_chain([a for a in secondary_markers if a.sub == 0])
        if len(second_chain) < 6:
            signal = " | ".join(
                filter(
                    None,
                    (
                        signal,
                        "U knjizi postoji drugi dio, ali slijed oznaka nije potvrđen",
                    ),
                )
            )
        else:
            second_chain = fill_visible_gaps(secondary, secondary_markers, second_chain)
            second_count = len(second_chain)
            items.extend(
                (replace(anchor, component="A"), body)
                for anchor, body in question_items(
                    secondary, secondary_markers, second_chain
                )
            )
            second_missing = sorted(
                set(range(1, second_chain[-1].number + 1))
                - {a.number for a in second_chain}
            )
            if second_missing:
                signal = " | ".join(
                    filter(
                        None,
                        (
                            signal,
                            "Praznine u analizi likovnoga primjera: "
                            + ", ".join(map(str, second_missing)),
                        ),
                    )
                )
    if essay:
        items.append((essay, ""))
    count = len(printed) + second_count + bool(essay)
    if expected and count != int(expected[1]) and subject not in {"FIL", "ETI", "LIU"}:
        signal = (
            signal + " | " if signal else ""
        ) + f"Uputa knjižice navodi {expected[1]} zadataka, izdvojeno {count}"
    return dict(
        name=name,
        digest=digest,
        source=source,
        part=part,
        design=design_id(name, cover),
        parents=count,
        first=chain[0].number,
        last=chain[-1].number,
        signal=signal,
        items=items,
        pages=pages,
    )


def candidate_quality(book):
    # Jednako nazvane povijesne kopije preferiraju neprekinuti slijed i potpunu datoteku.
    return (
        any(anchor.component == "E" for anchor, _ in book["items"]),
        not book["signal"],
        book["parents"],
        len(book["items"]),
        book["pages"],
    )


def books_by_exam(archive, subjects=SUBJECTS):
    indexed = defaultdict(list)
    for index in rows(ROOT / "podaci" / "PDF.csv"):
        indexed[index["Paket"]].append(index)
    archive_objects = archive / "objekti"
    for subject in subjects:
        sessions = defaultdict(list)
        for source in rows(ROOT / "rokovi" / f"{subject}.csv"):
            sessions[source["Godina"], source["Rok"]].append(source)
        for (year, session), sources in sorted(
            sessions.items(), key=lambda row: (row[0][0], row[0][1])
        ):
            sources = sorted(
                sources,
                key=lambda source: (
                    source["Dohvat"] != "OK",
                    FOREIGN.search(ascii_text(source["URL"])) is not None,
                    source["URL"],
                ),
            )
            selected = {}
            rejected = set()
            checked = set()
            for source in sources:
                for index in indexed[source["ID paketa"]]:
                    if (
                        not candidate_name(subject, source, index)
                        or index["SHA256"] in checked
                    ):
                        continue
                    checked.add(index["SHA256"])
                    try:
                        book = extract_book(subject, archive_objects, source, index)
                    except (OSError, RuntimeError, ValueError) as error:
                        rejected.add(
                            str(error)
                            if isinstance(error, ValueError)
                            else type(error).__name__
                        )
                        continue
                    old = selected.get(book["part"])
                    if old is None or candidate_quality(book) > candidate_quality(old):
                        selected[book["part"]] = book
            books = [selected[key] for key in sorted(selected)]
            if 0 in selected and 1 in selected and 2 in selected:
                if (
                    selected[0]["parents"]
                    >= selected[1]["parents"] + selected[2]["parents"] - 2
                ):
                    books = [selected[0]]
                elif (
                    selected[0]["parents"]
                    <= max(selected[1]["parents"], selected[2]["parents"]) + 2
                ):
                    books = [selected[1], selected[2]]
            elif (
                0 in selected
                and 1 in selected
                and selected[0]["design"] == selected[1]["design"]
            ):
                books = [
                    (
                        selected[0]
                        if candidate_quality(selected[0])
                        >= candidate_quality(selected[1])
                        else selected[1]
                    )
                ]
            yield subject, year, session, books, sources, rejected, len(checked)


def run(archive, group="Izborni"):
    subjects = GROUPS[group]
    output = OUT.parent / group
    from izborni_rokovi_veze import Matcher

    if not (archive / "objekti").is_dir():
        raise ValueError(f"Nedostaju objekti lokalne arhive: {archive}")
    catalog = {
        subject: rows(ROOT / "analiza" / subject / "Katalog.csv")
        for subject in subjects
    }
    plans = {
        subject: rows(ROOT / "analiza" / subject / "Plan.csv") for subject in subjects
    }
    outcomes = {r["ID"]: r for subject in catalog.values() for r in subject}
    plan_codes = {
        subject: {r["Poglavlje"] for r in plan} for subject, plan in plans.items()
    }
    mapping = {
        subject: Matcher(catalog[subject], plans[subject]) for subject in subjects
    }
    pilot_items = {
        r["Čestica"]: r
        for r in rows(ROOT / "pilot" / "Cestice.csv")
        if r["Plan"] in subjects
    }
    pilot_links = defaultdict(list)
    for r in rows(ROOT / "pilot" / "Veze.csv"):
        if r["Čestica"] in pilot_items:
            pilot_links[r["Čestica"]].append(r)

    units = []
    links = []
    sessions = []
    books_out = []
    index_gaps = []
    pilot_diff = []
    pilot_holdout = Counter()
    unit_ids = set()
    links_by_outcome = defaultdict(list)

    for subject, year, session, books, packages, rejected, candidates in books_by_exam(
        archive, subjects
    ):
        exam = f"{subject}-{year}-{session}"
        count = 0
        formats = set()
        for book in books:
            part = book["part"]
            source = book["source"]
            book_id = exam + (f"-K{part}" if part else "")
            formats.add(part)
            books_out.append(
                {
                    "Knjižica ID": book_id,
                    "Predmet": subject,
                    "Godina": year,
                    "Rok": session,
                    "Sastavnica": part or "",
                    "Šifra knjižice": book["design"],
                    "Datoteka": book["name"],
                    "SHA256": book["digest"],
                    "Paket": source["ID paketa"],
                    "PDF stranica ukupno": book["pages"],
                    "Prva oznaka": book["first"],
                    "Zadnja oznaka": book["last"],
                    "Numerirani zadatci": book["parents"],
                    "Izdvojene čestice": len(book["items"]),
                    "Signal za provjeru": book["signal"],
                    "NCVVO": source["URL"],
                }
            )
            if book["signal"]:
                index_gaps.append(
                    {
                        "Rok ID": exam,
                        "Knjižica ID": book_id,
                        "Vrsta": "Raspored",
                        "Dokaz": book["signal"],
                        "NCVVO": source["URL"],
                    }
                )
            for anchor, body in book["items"]:
                number = str(anchor.number) + (f".{anchor.sub}" if anchor.sub else "")
                marker = anchor.component or "P"
                identifier = f"{book_id}-{marker}{number}"
                if identifier in unit_ids or not 1 <= anchor.page <= book["pages"]:
                    raise ValueError(f"Neispravan ID ili stranica: {identifier}")
                unit_ids.add(identifier)
                count += 1
                item_type = "izbor" if OPTIONS.search(body) else "format prema knjižici"
                audio = subject == "GLU" and (
                    part == 2
                    or re.search(
                        r"slusaj|slusn|glazbenog[ a] *primjera", plain(body[:350])
                    )
                )
                if anchor.component == "E":
                    item_type = "esej"
                elif anchor.component == "A" or (subject == "LIU" and part == 2):
                    item_type = "analiza likovnoga primjera"
                elif audio:
                    item_type = "slušanje · pisana knjižica"
                source_check = pilot_items.get(identifier)
                pilot_same = bool(
                    source_check
                    and source_check["SHA256"] == book["digest"]
                    and str(anchor.page) == source_check["PDF stranica"]
                )
                if source_check and not pilot_same:
                    pilot_diff.append(identifier)
                if pilot_same:
                    item_type = source_check["Vrsta"]
                units.append(
                    {
                        "Čestica": identifier,
                        "Predmet": subject,
                        "Godina": year,
                        "Rok": session,
                        "Knjižica ID": book_id,
                        "Broj": number,
                        "Vrsta": item_type,
                        "Nadređena oznaka": anchor.number if anchor.sub else "",
                        "PDF stranica": anchor.page,
                        "Metoda izdvajanja": (
                            "Zasebna nenumerirana sastavnica"
                            if anchor.component == "E"
                            else (
                                "OCR potvrđene oznake"
                                if anchor.ocr
                                else "Tekstni sloj PDF-a"
                            )
                        ),
                        "Datoteka": book["name"],
                        "SHA256": book["digest"],
                        "Paket": source["ID paketa"],
                        "NCVVO": source["URL"],
                    }
                )
                assignments = []
                if pilot_same and identifier in pilot_links:
                    strojni, _, _, _ = mapping[subject].choose(body)
                    pilot_holdout["Ručne čestice"] += 1
                    if strojni:
                        pilot_holdout["Strojni ishod"] += 1
                        if strojni in {r["Ishod"] for r in pilot_links[identifier]}:
                            pilot_holdout["Slaže se"] += 1
                    assignments = [
                        (
                            r["Ishod"],
                            r["Poglavlje"],
                            "Ručni pilot-prijedlog",
                            r["Tražena radnja"],
                        )
                        for r in pilot_links[identifier]
                    ]
                if not assignments and anchor.component == "E":
                    assignments = [
                        (
                            "",
                            WRITING_PLAN[subject],
                            "Okvir pisanja",
                            "Zasebna sastavnica pisanja potvrđena u knjižici; pojedinačni kriteriji aktualne rubrike nisu mapirani",
                        )
                    ]
                if not assignments and audio:
                    assignments = [
                        (
                            "",
                            "",
                            "Samo pisani trag slušanja",
                            "Oznaka je u pisanoj knjižici. Za sadržajnu vezu potrebna je provjera slušnoga primjera.",
                        )
                    ]
                if not assignments:
                    assignments = (
                        [
                            (
                                "",
                                "",
                                "Bez prijedloga",
                                "OCR potvrđuje samo oznaku na skeniranoj stranici",
                            )
                        ]
                        if anchor.ocr
                        else [mapping[subject].choose(body)]
                    )
                for outcome, plan, status, evidence in assignments:
                    if plan and plan not in plan_codes[subject]:
                        raise ValueError(f"Nepostojeće poglavlje {identifier}: {plan}")
                    if outcome and (
                        outcome not in outcomes or not outcome.startswith(subject + "-")
                    ):
                        raise ValueError(f"Nepostojeći ishod {identifier}: {outcome}")
                    if outcome:
                        links_by_outcome[outcome].append((identifier, status))
                    links.append(
                        {
                            "Čestica": identifier,
                            "Predmet": subject,
                            "Ishod": outcome,
                            "Poglavlje": plan,
                            "Status": status,
                            "Dokaz": evidence,
                            "Kataloška poglavlja": (
                                outcomes[outcome]["Plan"] if outcome else ""
                            ),
                            "Katalog": (
                                outcomes[outcome]["Referenca"] if outcome else ""
                            ),
                        }
                    )
        state = "Obrađeno"
        reason = ""
        if not books:
            state = "Bez potvrđene knjižice"
            reason = (
                "; ".join(sorted(rejected))
                or "Nema indeksiranoga kandidata za hrvatsku knjižicu"
            )
        elif any(book["signal"] for book in books) or (
            subject in {"BIO", "FIZ", "GEO", "KEM", "FIL", "ETI", "LIU", "GLU"}
            and bool(formats & {1, 2})
            and len(books) != 2
        ):
            state = "Djelomično obrađeno"
            reason = "Provjeriti signal izdvajanja i dostupnost svih sastavnica"
        elif subject in {"FIL", "ETI"} and not any(
            anchor.component == "E" for book in books for anchor, _ in book["items"]
        ):
            state = "Djelomično obrađeno"
            reason = "Sastavnica pisanja nema potvrđeno mjesto u lokalnoj knjižici"
        source_url = books[0]["source"]["URL"] if books else packages[0]["URL"]
        if state != "Obrađeno":
            index_gaps.append(
                {
                    "Rok ID": exam,
                    "Knjižica ID": "",
                    "Vrsta": state,
                    "Dokaz": reason,
                    "NCVVO": source_url,
                }
            )
        sessions.append(
            {
                "Rok ID": exam,
                "Predmet": subject,
                "Godina": year,
                "Rok": session,
                "Paketi u evidenciji": len(packages),
                "PDF kandidati": candidates,
                "Knjižice": len(books),
                "Numerirani zadatci": sum(book["parents"] for book in books),
                "Izdvojene čestice": count,
                "Status": state,
                "Napomena": reason,
                "NCVVO": source_url,
            }
        )

    if len(unit_ids) != len(units) or {r["Čestica"] for r in links} != unit_ids:
        raise ValueError("Čestice i matica veza moraju imati isti skup ID-eva")
    if len({(r["Čestica"], r["Ishod"], r["Poglavlje"]) for r in links}) != len(links):
        raise ValueError("Ponovljena veza u izlazu")
    if len({r["Rok ID"] for r in sessions}) != len(sessions):
        raise ValueError("Ponovljen rok u izlazu")

    reverse = []
    for identifier, outcome in outcomes.items():
        edges = links_by_outcome[identifier]
        manual = sorted(i for i, status in edges if status.startswith("Ručni"))
        suggestions = sorted(i for i, status in edges if status.startswith("Strojni"))
        same = manual or suggestions
        reverse.append(
            {
                "Ishod": identifier,
                "Vrsta": outcome["Vrsta"],
                "Poglavlja": outcome["Plan"],
                "Ručni primjeri": len(manual),
                "Strojni prijedlozi": len(suggestions),
                "Primjeri ID": " | ".join(same[:5]),
                "Status": (
                    "Ručni uzorak"
                    if manual
                    else "Strojni kandidati" if suggestions else "Bez veze u izvatku"
                ),
                "Katalog": outcome["Referenca"],
            }
        )

    output.mkdir(parents=True, exist_ok=True)
    for name, result in (
        ("Cestice.csv", units),
        ("Veze.csv", links),
        ("Rokovi.csv", sessions),
        ("Knjizice.csv", books_out),
        ("Ishodi.csv", reverse),
        ("Praznine.csv", index_gaps),
    ):
        fields = (
            list(result[0])
            if result
            else ["Rok ID", "Knjižica ID", "Vrsta", "Dokaz", "NCVVO"]
        )
        write(output, name, fields, result)
    print("Rokovi", len(sessions), Counter(r["Status"] for r in sessions))
    print(
        "Knjižice",
        len(books_out),
        "čestice",
        len(units),
        Counter(r["Predmet"] for r in units),
    )
    print("Veze", Counter(r["Status"] for r in links))
    print("Ishodi", Counter(r["Status"] for r in reverse))
    matched = sum(r["Čestica"] in pilot_items for r in units) - len(pilot_diff)
    if pilot_items:
        print(
            "Podudaranje s pilotom po ID-u, SHA256 i stranici",
            matched,
            "/",
            len(pilot_items),
        )
        print("Pilot razlike", " | ".join(pilot_diff[:15]))
        print("Kontrola sadržajnoga pravila na ručnom pilotu", dict(pilot_holdout))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "arhiva",
        nargs="?",
        type=Path,
        default=ROOT.parent / "izvori-skripti",
        help="Lokalna arhiva koja sadrži objekti/",
    )
    parser.add_argument("--skupina", choices=GROUPS, default="Izborni")
    args = parser.parse_args()
    run(args.arhiva, args.skupina)


if __name__ == "__main__":
    main()
