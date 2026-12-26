"""Obnovi izvještaj s pregledanim dokazima iz aktivnih skripti HRV-a."""
import argparse
import csv
import hashlib
import html
import re
import subprocess
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "analiza" / "HRV"
OUTPUT = AUDIT / "revizija"
COMPONENTS = Path("app/skripte/data/hrv-components")
CLIENT = Path("app/skripte/hrv/[chapter]/ChapterClient.jsx")
STATES = {
    "P": "Pronađen izravan sadržaj ili vježba",
    "D": "Djelomično ili u drugom kontekstu",
    "N": "Nije potvrđeno u pregledanim mjestima",
}


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_table(name, columns, rows):
    with (OUTPUT / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


def review_rows(name):
    lines = (OUTPUT / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    return [line.split("|") for line in lines if line.strip()]


def view(text):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", text)).split())


def evidence(refs, texts):
    locations = []
    excerpts = []
    for ref in filter(None, refs.split(";")):
        key, raw_line = ref.split(":")
        filename = f"poglavlje{key}.jsx" if key.isdigit() else key
        path = COMPONENTS / filename
        line = int(raw_line)
        excerpt = view(texts[path].splitlines()[line - 1])
        if not excerpt:
            raise ValueError(f"Prazan dokaz: {path}:{line}")
        locations.append(f"{path}:{line}")
        excerpts.append(excerpt[:250])
    return " | ".join(locations), " | ".join(excerpts)


def test_rules(texts):
    cases = (
        ("27", "essayLengthStatus", [395, 396, 439, 440, 451], ["short", "tolerance", "tolerance", "target", "target"]),
        ("28", "summaryLengthStatus", [179, 180, 199, 200, 250, 251, 275, 276], [
            "Ispod donje granice s tolerancijom", "Ispod cilja, unutar tolerancije",
            "Ispod cilja, unutar tolerancije", "U zadanom rasponu", "U zadanom rasponu",
            "Iznad cilja, unutar tolerancije", "Iznad cilja, unutar tolerancije", "Iznad gornje granice s tolerancijom",
        ]),
    )
    for chapter, name, counts, expected in cases:
        source = texts[COMPONENTS / f"poglavlje{chapter}.jsx"]
        function = re.search(rf"function {name}\(wordCount\)\{{.*?\n\}}", source, re.S).group()
        setup = ""
        if chapter == "27":
            for variable in ("ESSAY_TARGET_WORDS", "ESSAY_MIN_WORDS_FOR_SCORING"):
                setup += re.search(rf"const {variable} = [^\n]+;", source).group() + "\n"
        test = f'const assert = require("node:assert/strict");\n{setup}{function}\n'
        test += f"assert.deepEqual({counts}.map({name}), {expected});"
        subprocess.run(["node", "-"], input=test, text=True, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skripte", type=Path, default=ROOT.parent / "skripte")
    args = parser.parse_args()
    client = (args.skripte / CLIENT).read_text(encoding="utf-8")
    registered = re.findall(r"h(\d{2}): dynamic\(\(\) => import\('.*?/poglavlje(\d{2})\.jsx'\)\)", client)
    assert registered == [(f"{n:02}", f"{n:02}") for n in range(1, 29)]
    filenames = [COMPONENTS / f"poglavlje{chapter}.jsx" for _, chapter in registered]
    filenames += [COMPONENTS / name for name in ("chapters.js", "index.js", "hrvKatalog.js", "esejDjela2027.js")]
    filenames += [CLIENT]
    snapshot = {name: (args.skripte / name).read_bytes() for name in filenames}
    texts = {name: content.decode("utf-8") for name, content in snapshot.items()}
    manifest = [[str(name), hashlib.sha256(content).hexdigest()] for name, content in snapshot.items()]
    manifest_path = OUTPUT / "Izvori-koda.csv"
    if manifest_path.exists():
        existing = [[row["Datoteka"], row["SHA-256"]] for row in table(manifest_path)]
        if existing != manifest:
            raise SystemExit("Promijenio se izvorni kod. Prije obnove ponovno pregledajte referencirane retke i osvježite snimku.")
    test_rules(texts)

    previous = {row["Broj"]: row["Aplikacija"] for row in table(AUDIT / "Skripte.csv")}
    route_text = texts[COMPONENTS / "chapters.js"]
    rows = []
    for slug, number in registered:
        path = COMPONENTS / f"poglavlje{number}.jsx"
        source = texts[path]
        hero = re.search(r'<(?P<tag>h1|div) class="hero-title">(?P<title>.*?)</(?P=tag)>', source)
        route = re.search(rf'"h{slug}": \{{\s*"title": "([^"]+)"', route_text)
        hero_line = source.count("\n", 0, hero.start()) + 1
        route_line = route_text.count("\n", 0, route.start()) + 1
        rows.append((f"h{slug}", previous[slug], view(hero["title"].replace("<br>", " — ")), route[1], f"{path}:{hero_line}", f"{COMPONENTS / 'chapters.js'}:{route_line}"))
    write_table("Aktivna-poglavlja", ["Ruta", "Prethodna karta", "Stvarni naslov", "Metapodatci rute", "Mjesto naslova", "Mjesto metapodataka"], rows)

    catalogue = [row for row in table(AUDIT / "Pokrivenost.csv") if row["Vrsta"] == "Kataloška stavka"]
    decisions = review_rows("Prosudbe")
    assert len(catalogue) == len(decisions) == 65
    rows = []
    for row, (key, state, refs, note) in zip(catalogue, decisions, strict=True):
        assert row["ID"] == f"HRV-{key}" and (bool(refs) == (state != "N"))
        paths, excerpts = evidence(refs, texts)
        rows.append((row["ID"], row["Zahtjev"], row["Plan"], STATES[state], paths, excerpts, note, row["NCVVO"]))
    write_table("Ishodi-u-skriptama", ["ID", "Zahtjev", "Plan", "Nalaz", "Mjesto u kodu", "Ulomak za provjeru", "Prosudba i dopuna", "Katalog"], rows)
    counts = Counter(state for _, state, _, _ in decisions)

    findings = table(AUDIT / "Ispravci.csv")
    reviews = review_rows("Nalazi")
    assert len(findings) == len(reviews) == 21
    rows = []
    for index, (finding, (state, refs, note)) in enumerate(zip(findings, reviews, strict=True), start=1):
        paths, excerpts = evidence(refs, texts)
        rows.append((index, finding["Prioritet"], finding["Područje"], finding["Zatečeno"], state, paths, excerpts, note, finding["Referenca"]))
    write_table("Provjera-ispravaka", ["Br.", "Prioritet", "Područje", "Raniji nalaz", "Trenutačni nalaz", "Mjesto u kodu", "Ulomak za provjeru", "Prosudba i dopuna", "Katalog"], rows)
    write_table("Izvori-koda", ["Datoteka", "SHA-256"], manifest)
    print(f"Rute: {len(registered)}. Zahtjevi: {len(catalogue)} {dict(counts)}. Raniji nalazi: {len(findings)}.")
    print("Ciljane provjere duljine eseja i sažetka prošle su na funkcijama učitanima iz skripti.")


if __name__ == "__main__":
    main()
