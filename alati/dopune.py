"""Dodatni dijelovi kataloga 2027. Brojevi stranica odnose se na PDF."""

from ishodi import fix, plans
from pathlib import Path
import fitz, csv, hashlib, re
from functools import lru_cache
from collections import Counter

out = Path("pokrice")


def save(file, columns, rows):
    with (out / file).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(columns)
        w.writerows(rows)


def read(file):
    return list(csv.reader(open(file, encoding="utf-8-sig")))[1:]


def route():
    rules = {}
    for line in (out / "raspored.txt").read_text().splitlines():
        k, *items = line.split()
        rules[k] = {}
        for term in items:
            start, dest = term.split(":")
            rules[k][int(start)] = dest
    return rules


def select(rules, k, i):
    return rules[k][max(a for a in rules[k] if a <= i)]


def numbered(s):
    return [
        (int(n), fix(t))
        for n, t in re.findall(r"(?ms)^(\d+)\.\s+(.*?)(?=^\d+\.\s+|\Z)", s)
    ]


def extract():
    rules = route()
    cats = {r[1]: r[-1] for r in read("podaci/Katalozi.csv")}
    sources = []
    entries = []
    count = Counter()
    extra = {}
    docs = {}
    check = []
    for p in plans:
        k = p["id"]
        u = p["cat"]
        path = Path("katalozi", u.split("/")[-1])
        h = hashlib.sha256(path.read_bytes()).hexdigest()
        assert cats[u] == h
        if u not in docs:
            docs[u] = fitz.open(path)
        d = docs[u]
        check.append([k, u, h, len(d)])

        def raw(n):
            return d[n - 1].get_text()

        def add(j, kind, ch, s, place=""):
            count[k, j] += 1
            assert fix(s), (k, j, place)
            entries.append(
                [
                    k,
                    f"{k}-D{j:02}-{count[k,j]:03}",
                    j,
                    kind,
                    str(ch),
                    fix(s),
                    place,
                    u + "#page=" + str(j),
                ]
            )

        @lru_cache(None)
        def tables(j):
            return [t.extract() for t in d[j - 1].find_tables().tables]

        for code, pg, num, link in read("provjera/Stranice.csv"):
            if code != k:
                continue
            j = int(pg)
            t = raw(j)
            pat = r"[•Ƿ◦]"
            if k.startswith("MAT"):
                pat = r"\(MAT SŠ"
            if k in ["FIL", "ETI"]:
                pat = r"(?m)^\d\.\d+\.\d+\."
            if k == "ITA":
                pat = (
                    r"(?m)^\d\.\d+\.\d+\.\d+\."
                    if j < 17
                    else r"(?m)^(?:1\.\d+\.\d+\.\d+\.|[23]\.\d+\.\d+\.)"
                )
            if k == "INF":
                pat = "INF SŠ"
            if k == "POV" and j < 12:
                pat = "POV SŠ"
            found = len(re.findall(pat, t))
            method = "Oznake u tekstu PDF-a"
            if k in ["HRV", "GEO", "KEM"]:
                found = sum(
                    x > 300 and w[0] in "•Ƿ"
                    for x, y, _, _, w, *rest in d[j - 1].get_text("words")
                )
                method = "Točke u desnom stupcu"
            if k in ["BIO", "MAG"]:
                found = sum(
                    len(
                        [
                            v
                            for v in re.split("[•Ƿ]", r[1 if k == "BIO" else -1])
                            if v.strip()
                        ]
                    )
                    for tab in tables(j)
                    for r in tab
                    if r[1 if k == "BIO" else -1]
                    and not r[1 if k == "BIO" else -1].startswith(
                        ("RAZRADA", "OKTATÁSI")
                    )
                )
                method = "Ćelije razrade svih tablica i točke unutar njih"
            sources.append([k, j, method, found, link])
        if k == "HRV":
            for j in range(17, 21):
                extra[k, j, "tablica 1, redak 2"] = fix(tables(j)[0][1][0])
        if k in ["BIO", "KEM", "ETI", "FIL"]:
            for j in range(
                *{"BIO": (10, 53), "KEM": (10, 21), "ETI": (9, 15), "FIL": (9, 16)}[k]
            ):
                for ix, t in enumerate(tables(j), 1):
                    for rn, r in enumerate(t, 1):
                        if len(r) != 3 or not (r[2] if k == "KEM" else r[1]):
                            continue
                        v = fix(r[0 if k == "KEM" else 2])
                        if v and not v.startswith(
                            ("KLJUČNI POJMOVI", "SADRŽAJNA OSNOVA")
                        ):
                            extra[k, j, f"tablica {ix}, redak {rn}"] = v
        if k == "HRV":
            for j in [13, 14]:
                for code, txt in re.findall(
                    r"(?ms)^HR SŠ (.\.\d\.\d)\.\s*(.*?)(?=^HR SŠ |^[BC] ‒|\Z)", raw(j)
                ):
                    ch = (
                        {
                            "3": "31",
                            "4": "27,28",
                            "5": "19-21",
                            "6": "22",
                            "7": "23-24",
                        }[code[-1]]
                        if code[0] == "A"
                        else ("32" if code[0] == "B" else "31")
                    )
                    add(j, "Kurikulumski ishod", ch, "HR SŠ " + code + ". " + txt, code)
            for j in [15, 16, 21]:
                for l in (
                    tables(j)[0][1][0].replace("raskršća,\n", "raskršća, ").splitlines()
                ):
                    if "," in l:
                        add(
                            j,
                            "Širi popis za esej" if j == 21 else "Književni tekst",
                            27 if j == 21 else 32,
                            l,
                        )
            for n, t in numbered(raw(22)):
                add(22, "Esej 2026./27.", 27, t, str(n))
        if k == "FIZ":
            for n, s in numbered(raw(22).split("Obrazovni ishod „")[0]):
                add(22, "Fizička analiza", 31 if n <= 2 else 2, s, str(n))
            cur = 0
            for j in range(22, 29):
                for rn, r in enumerate(tables(j)[0][1:], 2):
                    if not r[-1]:
                        continue
                    if r[-2]:
                        cur += 1
                    dest = (
                        select(rules, k, cur)
                        if cur <= 30
                        else {31: 32, 32: 1, 33: 31, 34: 2}[cur]
                    )
                    for txt in re.split("[•◦]", r[-1]):
                        if j == 28 and cur == 33:
                            dest = 32 if "osmisliti" in txt else 2
                        if j == 28 and cur == 34:
                            dest = 2 if "graf" in txt or "koeficijent" in txt else 31
                        if fix(txt):
                            add(
                                j,
                                "Razrada fizike",
                                5 if "hitac" in txt else dest,
                                txt,
                                f"tablica, redak {rn}",
                            )
            assert cur == 34, cur
            for j in [29, 30]:
                for n, t in numbered(raw(j)):
                    add(j, "Preporučeni pokus", 32, t, str(n))
        if k in ["LIU", "GLU", "GRK"]:
            for j in {"LIU": [14, 15], "GLU": [11, 12, 13], "GRK": range(21, 29)}[k]:
                s = re.sub(r"(?m)^[ 	]+(?=\d+\.)", "", raw(j)).split("NAPOMENA:")[0]
                if k == "LIU" and j == 14:
                    s = s.split("POPIS LIKOVNIH PRIMJERA")[-1]
                for n, t in numbered(s):
                    if k == "GRK":
                        m = re.search(r"(?m)^" + str(n) + r"\.\s+([^\n]+)", s)
                        t = m[1]
                    add(
                        j,
                        {
                            "LIU": "Likovni primjer",
                            "GLU": "Glazbeni primjer",
                            "GRK": "Propisani tekst",
                        }[k],
                        {"LIU": "25-26", "GLU": "21", "GRK": "15,21"}[k],
                        t,
                        str(n),
                    )
        if k == "KEM":
            for j in range(22, 65):
                m = re.search(r"(?m)^Pokus (\d+)\. (.+)", raw(j))
                if m:
                    no = int(m[1])
                    title = m[0]
                    if no in [2, 5, 17]:
                        title += " " + raw(j)[m.end() :].strip().splitlines()[0]
                    add(
                        j,
                        "Primjer pokusa",
                        [
                            45,
                            45,
                            45,
                            9,
                            9,
                            7,
                            15,
                            12,
                            27,
                            33,
                            35,
                            18,
                            21,
                            26,
                            24,
                            43,
                            42,
                        ][no - 1],
                        title,
                        str(no),
                    )
        if k in ["MAG", "ITA", "SRP"]:
            for j in {
                "MAG": [11, 13],
                "ITA": [11, 12, 13, 14, 22, 23],
                "SRP": range(9, 15),
            }[k]:
                txt = raw(j).split("Tabella 1")[0]
                b = 0
                for symbol, s in re.findall(r"([•◦])([^•◦]+)", txt):
                    if symbol == "•":
                        b += 1
                    s = re.split(
                        r"\n(?:[A-ZА-ЯЉĐĆŠŽČ ]{5}|[12]\.\d|Од кандидата|Nell’ambito|A jelölt tanú|La frase|La proposizione|La fonologia|Il candidato|Nella |L’ortografia|Gli elementi)",
                        s,
                    )[0]
                    if k == "MAG":
                        dest = 8 if j == 11 else ("10-14" if b < 8 else "17-19")
                    if k == "SRP":
                        if j == 9:
                            dest = [7, 1, 6, 16, 16, 2, 2, 2, 3, 4, 3][b - 1]
                        elif j == 10:
                            dest = (
                                5
                                if b <= 3
                                else (
                                    4
                                    if b <= 5
                                    else 1 if b == 6 else 6 if b <= 10 else 7
                                )
                            )
                        else:
                            dest = (
                                18
                                if j == 14 and b > 1
                                else 15 if symbol == "◦" or j >= 12 else 16
                            )
                    if k == "SRP" and j == 9 and symbol == "◦":
                        dest = 2
                    if k == "ITA":
                        dest = {
                            11: 16,
                            12: "1,13,16",
                            13: "17-19",
                            14: 19,
                            22: 11 if b >= 8 else 13,
                            23: 11 if b == 1 else 12 if b < 9 else 15,
                        }[j]
                    add(
                        j,
                        (
                            "Tekst ili pojam"
                            if symbol == "◦"
                            else "Jezični sadržaj" if j >= 22 else "Zahtjev iz uvoda"
                        ),
                        dest,
                        s,
                        f"{symbol} {b}",
                    )
        if k in ["MAG", "CES"]:
            for j in ([11, 12] if k == "MAG" else [10, 11]):
                t = raw(j)
                if k == "MAG" and j == 11:
                    t = t[t.index("Antik görög") :]
                if k == "CES" and j == 10:
                    t = t[t.index("Balabán") :]
                t = t.split("2.3. PÍSEMNÁ")[0]
                for line in re.sub(
                    r"Egy\s+katonaének", "Egy katonaének", t
                ).splitlines():
                    if (
                        len(line) > 5
                        and "2026/2027" not in line
                        and "N C V V O" not in line
                    ):
                        add(j, "Književni popis", 8 if k == "MAG" else 15, line)
        if k == "ITA":
            for j in (19, 20):
                for n, s in re.findall(r"(?m)^(\d+)\t\s*([^\n]+)", raw(j)):
                    add(j, "Autori i razdoblja", "5-10", s, n)
            for j in (20, 21):
                t = (
                    raw(j)
                    .split("Elenco dei testi letterari")[-1]
                    .split("LINGUA E LETTERATURA ITALIANA")[-1]
                )
                add(j, "Književni popis", 10, t)
        if k in ["LAT-A", "LAT-B", "GRK"]:
            for start, end, ch, title in {
                "LAT-A": [(21, 25, 17, "Izreke i kratice"), (26, 30, 17, "Vokabular")],
                "LAT-B": [(43, 46, 14, "Izreke i kratice"), (47, 51, 1, "Vokabular")],
                "GRK": [
                    (31, 45, 13, "Vokabular"),
                    (46, 52, 16, "Imena"),
                    (54, 61, 5, "Tablice glagola"),
                ],
            }[k]:
                for j in range(start, end + 1):
                    add(
                        j,
                        "Dodatak po stranici",
                        ch,
                        title + f" · sve natuknice s PDF str. {j}",
                    )
    for kind, expected in [
        ("Kurikulumski ishod", 40),
        ("Esej 2026./27.", 6),
        ("Likovni primjer", 30),
        ("Glazbeni primjer", 60),
        ("Propisani tekst", 16),
        ("Primjer pokusa", 17),
        ("Preporučeni pokus", 44),
        ("Autori i razdoblja", 41),
        ("Fizička analiza", 8),
    ]:
        a = [r[6] for r in entries if r[3] == kind]
        assert len(a) == expected and (
            expected == 40 or list(map(int, a)) == list(range(1, expected + 1))
        ), (kind, a)
    save(
        "Dodatci.csv",
        [
            "Plan",
            "ID",
            "Stranica",
            "Vrsta",
            "Redni brojevi poglavlja",
            "Stavka",
            "Mjesto",
            "Izvor",
        ],
        entries,
    )
    save(
        "Brojanje.csv",
        ["Plan", "Stranica", "Metoda", "Jedinice u PDF-u", "Izvor"],
        sources,
    )
    save("Kontrola.csv", ["Plan", "PDF", "SHA256", "Stranice"], check)
    save(
        "Smjernice.csv",
        ["Plan", "Stranica", "Mjesto", "Pojmovi i smjernice"],
        [list(k) + [v] for k, v in extra.items()],
    )
    print(Counter(r[3] for r in entries), len(extra))


if __name__ == "__main__":
    extract()
