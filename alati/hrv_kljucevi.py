"""Provjeri dostupnost i slaganje arhivskih ključeva HRV-a bez izvoza odgovora."""
import argparse
import csv
import hashlib
import io
import os
import re
import shutil
import statistics
import subprocess
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import fitz


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "rokovi-obradeni" / "HRV"
LABEL = re.compile(r"^(\d{1,2})(?:\s*[,\.]\s*([1-9]))?\s*[.,]?$")
VALUE = re.compile(r"^(?:[A-Ha-h]|[-_–—]{2,})$")
WRITING = {"Esej", "Sažetak"}
SHEET = re.compile(r"list(?:_?\s*)(?:sa|za)(?:_?\s*)odgovor")
SPECIFIC = re.compile(r"rjesenim|tocnim|(?<!ne)ispunjen")
TECHNICAL_2010 = re.compile(r"hrv [ab] lo-2 d-s004")
NO_ANSWER = "—"


@dataclass(frozen=True)
class Hit:
    value: str
    page: int
    method: str


def read(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write(name, columns, rows):
    with (OUT / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


def normal(value):
    decomposed = unicodedata.normalize("NFKD", value.lower())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def label_of(value):
    match = LABEL.fullmatch(value.strip())
    if not match:
        return ""
    return match[1] + ("." + match[2] if match[2] else "")


def choose(roles, pdfs):
    if "ključ" in roles:
        item = roles["ključ"]
        return item, "Ključ za odgovore"
    package = roles["test"]["Paket"]
    ranked = []
    for doc in pdfs[package]:
        name = normal(Path(doc["Datoteka"]).name).replace("_", " ")
        if "neispunjen" in name:
            continue
        if SHEET.search(name) and SPECIFIC.search(name):
            ranked.append((0, doc, "Ispunjen list za odgovore"))
        elif SHEET.search(name) and " sa " in name:
            ranked.append((1, doc, "List s odgovorima"))
        elif TECHNICAL_2010.search(name):
            ranked.append((2, doc, "List LO-2 bez navoda da je ispunjen"))
    if not ranked:
        return None, ""
    rank = min(priority for priority, _, _ in ranked)
    best = [(document, kind) for priority, document, kind in ranked if priority == rank]
    if len(best) != 1:
        return None, "Više mogućih listova"
    return best[0]


def digital_page(page, expected, scanned):
    words = page.get_text("words")
    results = defaultdict(set)
    maximum_distance = 55 if scanned else 150
    for x0, y0, x1, y1, word, *_ in words:
        label = label_of(word)
        if label not in expected:
            continue
        centre = (y0 + y1) / 2
        candidates = sorted(
            (a0 - x1, value.upper()) for a0, b0, _, b1, value, *_ in words
            if 6 < a0 - x1 < maximum_distance
            and abs((b0 + b1) / 2 - centre) <= max(3, (y1 - y0) * 0.35)
            and VALUE.fullmatch(value)
        )
        if candidates:
            answer = candidates[0][1]
            results[label].add(answer if len(answer) == 1 else NO_ANSWER)
    if not scanned:
        for label, value in re.findall(
            r"(?m)^[ \t]*(\d{1,2}(?:\.\d)?)\.\s*([A-H]|[-_]{2,})[ \t]*$", page.get_text()
        ):
            if label in expected and label not in results:
                results[label].add(value if len(value) == 1 else NO_ANSWER)
    return results


def recognize(png, *, digits=False):
    mode = "6" if digits else "10"
    whitelist = "0123456789.," if digits else "ABCDabcd"
    result = subprocess.run(
        ["tesseract", "stdin", "stdout", "--psm", mode, "-c", f"tessedit_char_whitelist={whitelist}", "tsv"],
        input=png, capture_output=True, check=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"},
    )
    return [word for word in csv.DictReader(io.StringIO(result.stdout.decode()), delimiter="\t") if word["text"]]


def scan_table_page(page, edition, page_number, expected, recognized):
    # The 2023 keys are scanned tables with a defective embedded OCR layer.
    # Require both its label or locally calibrated row grid and the image crop.
    if not edition.startswith("2023-"):
        return {}
    labels = [str(n) for n in range(1, 58)] + [f"58.{n}" for n in range(1, 6)]
    section = (labels[:22], labels[22:48], labels[48:])[page_number - 1]
    words = page.get_text("words")
    known = [
        (section.index(label_of(word)), x0, (y0 + y1) / 2)
        for x0, y0, _, y1, word, *_ in words
        if label_of(word) in section and x0 < 82
    ]
    if len(known) < 8:
        return {}
    anchor = {order: (x, y) for order, x, y in known}
    slope = statistics.median(
        (y2 - y1) / (i2 - i) for i, _, y1 in known for i2, _, y2 in known if i2 - i >= 5
    )
    if not 22 <= slope <= 24.5:
        return {}
    baseline = statistics.median(y - i * slope for i, _, y in known)
    letter_xs = [
        (x0 + x1) / 2 for x0, y0, x1, _, word, *_ in words
        if VALUE.fullmatch(word) and 92 < x0 < 130 and baseline - 12 < y0 < baseline + len(section) * slope
    ]
    if len(letter_xs) < 8:
        return {}
    position = statistics.median(letter_xs)
    results = {}
    for i, label in enumerate(section):
        if len(recognized.get(label, ())) == 1 or label not in expected:
            continue
        _, y = anchor.get(i, (0, baseline + slope * i))
        crop = fitz.Rect(position - 13, y - 10, position + 13, y + 10)
        values = []
        for scale in (4, 6):
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=crop, colorspace=fitz.csGRAY)
            items = recognize(pix.tobytes("png"))
            if len(items) == 1 and VALUE.fullmatch(items[0]["text"]) and float(items[0]["conf"]) >= 60:
                values.append(items[0]["text"].upper())
        if len(values) == 2 and values[0] == values[1]:
            results[label] = values[0]
    return results


def digit_words(pixels, x1, x2, y1, y2, enhanced):
    import numpy as np
    from PIL import Image

    threshold, scale = (188, 2) if enhanced else (150, 1)
    black_white = np.where(pixels[y1:y2, x1:x2] < threshold, 0, 255).astype("uint8")
    stream = io.BytesIO()
    image = Image.fromarray(black_white)
    if enhanced:
        image = image.resize(((x2 - x1) * scale, (y2 - y1) * scale), Image.Resampling.LANCZOS)
    image.save(stream, format="PNG")
    return [
        (label_of(word["text"]), x1 + int(word["left"]) / scale, y1 + (int(word["top"]) + int(word["height"]) / 2) / scale)
        for word in recognize(stream.getvalue(), digits=True)
        if label_of(word["text"])
    ]


def fitted_rows(words, first, last):
    """Pronađi pravilni korak u stupcu iz najmanje pet dosljednih oznaka."""
    candidates = [(int(label), x, y) for label, x, y in words if label.isdigit() and first <= int(label) <= last]
    groups = []
    for number, x, y in candidates:
        group = [(n, a, b) for n, a, b in candidates if abs(a - x) <= 11 and abs(b - y - 45.3 * (n - number)) <= 10]
        groups.append(group)
    best = max(groups, key=len, default=[])
    if len({n for n, _, _ in best}) < 5:
        return None
    step = statistics.median((b2 - b) / (n2 - n) for n, _, b in best for n2, _, b2 in best if n2 - n >= 4)
    if not 43.8 < step < 46.5:
        return None
    x = statistics.median(a for _, a, _ in best)
    y0 = statistics.median(b - (n - first) * step for n, _, b in best)
    return x, y0, step


def marked_value(pixels, x, y, kind):
    import numpy as np

    options = {"Alternativni izbor": "AB", "Povezivanje": "ABC"}.get(kind, "ABCD")
    step = 45 if kind == "Povezivanje" else 74
    winners = []
    for half in (4, 5):
        values = []
        for i, choice in enumerate(options):
            a, b = round(x + 101 + i * step), round(y)
            sample = pixels[b - half:b + half + 1, a - half:a + half + 1]
            values.append((int(np.count_nonzero(sample)), choice))
        values.sort(reverse=True)
        if values[0][0] >= 16 and values[0][0] - values[1][0] >= 12:
            winners.append(values[0][1])
    if len(winners) == 2 and winners[0] == winners[1]:
        return winners[0]
    return ""


def grid_page(page, index, edition, expected, enhanced):
    import numpy as np

    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csRGB if enhanced else fitz.csGRAY)
    if enhanced:
        rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3).astype("int16")
        red, green, blue = np.moveaxis(rgb, -1, 0)
        pixels = (red + 2 * green + blue) / 4
        ink = (pixels < 145) | ((blue - red > 17) & (blue - green > 9))
    else:
        pixels = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
        ink = pixels < 150
    shift = 75 if edition.startswith("2010-zimski") else 0
    results = {}
    ordered = list(expected)
    for column, x0 in enumerate((77, 512)):
        words = digit_words(pixels, x0 + shift, x0 + shift + 88, 125, 1390, enhanced)
        if not index:
            first, last = 1 + 20 * column, 20 + 20 * column
            fitted = fitted_rows(words, first, last)
            if fitted:
                x, y, step = fitted
                for n in range(first, last + 1):
                    label = str(n)
                    if label in expected and expected[label] == "Izbor":
                        value = marked_value(ink, x, y + (n - first) * step, expected[label])
                        if value:
                            results[label] = value
        else:
            labels = ordered[40 + 20 * column:60 + 20 * column]
            kinds = {expected[label] for label in labels}
            nums = [int(label) for label in labels if label.isdigit()]
            fitted = fitted_rows(words, min(nums), max(nums)) if len(nums) >= 5 else None
            if fitted and len(nums) == 20 and max(nums) - min(nums) == 19 and kinds == {"Izbor"}:
                x, y, step = fitted
                for n in nums:
                    value = marked_value(ink, x, y + (n - min(nums)) * step, expected[str(n)])
                    if value:
                        results[str(n)] = value
            elif fitted:
                x, baseline, step = fitted
                # Direct number recognition only in a mixed column, supported by its local row grid.
                for label, a, y in words:
                    if label not in labels or expected[label] not in {"Izbor", "Alternativni izbor"}:
                        continue
                    if abs(a - x) > 10 or abs((y - baseline) / step - round((y - baseline) / step)) > 0.22:
                        continue
                    value = marked_value(ink, x, y, expected[label])
                    if value:
                        results[label] = value
            for parent, x, y in words:
                if not parent.isdigit():
                    continue
                labels = [f"{parent}.{part}" for part in range(1, 6)]
                if not all(expected.get(label) == "Povezivanje" for label in labels):
                    continue
                options = [
                    marked_value(ink, x, y + 26 + 34 * i, "Povezivanje") for i in range(len(labels))
                ]
                if all(options):
                    results.update(zip(labels, options, strict=True))
    return results


def inspect(job):
    edition, expected, roles, pdfs, archive, use_ocr = job
    record, kind = choose(roles, pdfs)
    if not record:
        return edition, record, kind, {}
    digest = record["SHA256"]
    raw = (archive / digest[:2] / digest).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Oštećen arhivski PDF {digest}")
    results = defaultdict(list)
    with fitz.open(stream=raw, filetype="pdf") as doc:
        # The second, untitled table is an exact duplicate of the summer exam.
        autumn = edition == '2019-IIA' and digest == '64a8645de8ac263aaabeac70b226c0704a7e126bda8bd9fa9a9050054aec2995'
        if autumn:
            summer_digest = '00b0d177885b64224ea41135fa71b061109e32e7bac2b5a30144e13aab52945b'
            other = (archive / summer_digest[:2] / summer_digest).read_bytes()
            if hashlib.sha256(other).hexdigest() != summer_digest:
                raise ValueError('Provjeri izvor ljetnoga ključa')
            with fitz.open(stream=other, filetype='pdf') as summer:
                reference = digital_page(summer[0], expected, False)
                duplicate = digital_page(doc[1], expected, False)
                target = digital_page(doc[0], expected, False)
                if (len(reference)!=80 or len(target)!=80 or duplicate!=reference
                    or any(len(v)!=1 for v in [*target.values(), *reference.values()])
                    or sum(target[n]!=reference[n] for n in reference)!=59
                    or 'JESENSKOM' not in doc[0].get_text() or 'LJETNOM' not in summer[0].get_text()):
                    raise ValueError('Ponovno provjeri tablice za 2019.')
        for index, page in enumerate(doc):
            if autumn and index != 0:
                continue
            scanned = edition.startswith("2023-")
            is_text_key = kind == "Ključ za odgovore" and int(edition[:4]) >= 2016
            if is_text_key:
                found = digital_page(page, expected, scanned)
                # Page 3 has 49–58.5. The OCR layer split the first subquestion into two tokens.
                if digest == '0ab1a94c3a156f06c7df8b7e41f639331f9171f4d80dbbacb5bf62ba242585d2' and index == 2:
                    found = {n: v for n, v in found.items() if int(n.split('.')[0]) >= 49}
                for label, values in found.items():
                    results[label].extend(Hit(value, index + 1, "Tekstni sloj skena" if scanned else "Položaj u tablici ključa") for value in sorted(values))
                if scanned and use_ocr and index < 3:
                    for label, value in scan_table_page(page, edition, index + 1, expected, found).items():
                        results[label].append(Hit(value, index + 1, "OCR ćelije u dvjema razlučivostima"))
            elif use_ocr and index < 2:
                for enhanced in (False, True):
                    for label, value in grid_page(page, index, edition, expected, enhanced).items():
                        method = "OCR pojačanog kontrasta i kućice u boji" if enhanced else "OCR oznake i očitanje kućice"
                        results[label].append(Hit(value, index + 1, method))
    return edition, record, kind, results


def status(row, record, kind, hits):
    if row["Tip"] in WRITING:
        return "Vrednuje se ljestvicom"
    if not record:
        return "Arhivski ključ nije izdvojen"
    if not hits:
        if row["Tip"] == "Povezivanje":
            return "Potrebno ručno očitati povezivanje"
        if row["Tip"] == "Izuzeto":
            return "Izuzeta čestica bez očitane oznake"
        if kind.startswith("List LO-2"):
            return "List bez pouzdano očitane oznake"
        return "Nije pouzdano izdvojeno"
    values = {hit.value for hit in hits}
    if len(values) > 1:
        if len({hit.page for hit in hits}) == 1 and len({hit.method for hit in hits}) > 1:
            return "Nesklad pri očitanju skena"
        return "Nesklad u arhivskom dokumentu"
    value = next(iter(values))
    old = row["Ključ"]
    if value == NO_ANSWER:
        return "Arhivski ključ označava izuzimanje ili crtice"
    if old:
        return "Podudara se s postojećim zapisom" if old == value else "Razlikuje se od postojećeg zapisa"
    if kind == "List s odgovorima":
        return "Očitana oznaka na arhivskom listu za provjeru"
    if any("skena" in hit.method or "OCR" in hit.method for hit in hits):
        return "Očitano iz skena za provjeru"
    return "Izdvojeno iz arhivskog ključa"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arhiva", type=Path, default=ROOT.parent / "izvori-skripti" / "objekti")
    parser.add_argument("--bez-ocr", action="store_true")
    args = parser.parse_args()
    ocr = not args.bez_ocr
    if ocr and not shutil.which("tesseract"):
        raise SystemExit("Tesseract nije dostupan. Za digitalni dio pokreni s --bez-ocr.")

    original = read("analiza/HRV/Pitanja.csv")
    exams = defaultdict(dict)
    for row in original:
        if row["Tip"] not in WRITING:
            exams[row["Ispit"]][row["Broj"]] = row["Tip"]
    choices = defaultdict(dict)
    for row in read("analiza/HRV/Izbor.csv"):
        choices[row["Ispit"]][row["Uloga"]] = row
    pdfs = defaultdict(list)
    for row in read("podaci/PDF.csv"):
        pdfs[row["Paket"]].append(row)
    packages = {row["ID paketa"]: row["URL"] for row in read("rokovi/HRV.csv")}

    with ThreadPoolExecutor(max_workers=4 if ocr else 1) as pool:
        verified = {
            edition: (record, kind, hits)
            for edition, record, kind, hits in pool.map(
                inspect, ((edition, expected, choices[edition], pdfs, args.arhiva, ocr) for edition, expected in exams.items())
            )
        }

    tally = Counter()
    editions_summary = Counter()
    rows = []
    for row in original:
        edition = row["Ispit"]
        record, kind, mappings = verified[edition]
        if row["Tip"] in WRITING:
            record, kind = None, ""
        hits = mappings.get(row["Broj"], []) if record else []
        check = status(row, record, kind, hits)
        prior = "Postojao zapis" if row["Ključ"] else "Prazno"
        tally[prior, row["Tip"], check] += 1
        editions_summary[edition, prior, check] += 1
        rows.append((
            row["ID"], edition, row["Tip"], prior, check, kind, " | ".join(sorted({hit.method for hit in hits})),
            " | ".join(map(str, sorted({hit.page for hit in hits}))),
            record["Datoteka"] if record else "", record["SHA256"] if record else "",
            packages.get(record["Paket"], "") if record else "",
        ))
    assert len(rows) == len({row[0] for row in rows}) == len(original)
    write("Provjera-ključeva", ["ID", "Ispit", "Tip", "Prvotni status ključa", "Nalaz", "Arhivska vrsta", "Metoda", "PDF stranica ključa", "Arhivska datoteka", "SHA-256", "NCVVO paket"], rows)
    write("Sažetak-ključeva", ["Prvotni status ključa", "Tip", "Nalaz", "Broj"], [(*key, count) for key, count in sorted(tally.items())])
    write("Po-ispitu", ["Ispit", "Prvotni status ključa", "Nalaz", "Broj"], [(*key, count) for key, count in sorted(editions_summary.items())])
    print(f"Provjereno {len(rows)} zapisa iz {len(exams)} ispitnih knjižica.")
    print(dict(Counter(check for _, _, _, _, check, *_ in rows)))


if __name__ == "__main__":
    main()
