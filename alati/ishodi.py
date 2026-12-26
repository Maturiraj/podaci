"""Iz kataloga NCVVO-a izdvoji jedinice provjere. Granice vrijede za izdanje 2027."""

import fitz, glob, os, json, re, csv, hashlib
from pathlib import Path

os.chdir(Path(__file__).resolve().parents[1])
root = Path("provjera")
root.mkdir(exist_ok=True)
plans = json.load(open("podaci/plan.json"))


def fix(t):
    t = (
        re.sub("([A-Za-zČŠŽĆĐčšžćđ])\x07 +", r"\1", t or "")
        .replace("\x07", "")
        .replace("\xad", "")
    )
    t = re.sub(r"([a-zčćžšđ])-\s*\n([a-zčćžšđ])", r"\1\2", t)
    return (
        " ".join(t.split())
        .replace("fzi i", "fizi")
        .replace("fzi ", "fiz")
        .replace("flio", "filo")
    )


def pick(text, k):
    if not text:
        return []
    if k == "ITA":
        text = re.sub(r"(?<![.\d])(\d+(?:\.\d+){3}\.)", r"•\1", text)
    if k in ["FIL", "ETI"]:
        text = re.sub(r"(?m)^(\d+(?:\.\d+){2,3}\. +)", r"•\1", text)
    return [
        fix(x)
        for x in re.split("[•Ƿ]", text)
        if len(fix(x)) > 3 and fix(x) not in ["Interpretacijski esej", "Školski esej"]
    ]


def prose(txt, k):
    txt = txt.split("STRUKTURA ISPITA")[0]
    txt = re.split(r"\n\d{1,2}\t", txt)[0]
    if "OBRAZOVNI ISHODI" in txt:
        txt = txt.split("OBRAZOVNI ISHODI", 1)[1]
    if k == "FIZ":
        txt = txt.replace("\nFIZ SŠ", " FIZ SŠ")
    for b in re.split(r"[•◦]", txt)[1:]:
        b = re.split(
            r"\n(?=\d+\.\d+\.|[A-ZČĆŠŽĐ]{3}|Obrazovni ishod|Razrada obrazov|U ovoj |Učenik treba|Zastupljene |Što se |S obzirom |Od kandidáta|Od kandidata|Pristupnik treba|Pristupnik može|U ispitnoj |Elvárások|[A-ZČĆŠŽ].{2,24}:|[A-ZČĆŠŽ]\w+ [A-Z]\w+,|U nastavku |V této |V následující|Navedeni |V izbornome|U sklopu |Nakon |Cílem |Kandidát |Na temelju )",
            b,
        )[0]
        b = fix(b)
        if len(b) > 4:
            yield b


def run():
    rows = []
    stats = []
    skips = []
    for plan in plans:
        key = plan["id"]
        k = key.split("-")[0]
        url = plan["cat"]
        path = Path("katalozi", url.split("/")[-1])
        doc = fitz.open(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert any(
            r[1] == url and r[-1] == digest
            for r in csv.reader(open("podaci/Katalozi.csv"))
        )
        lo, hi = {
            "MAT-A": (11, 13),
            "MAT-B": (9, 10),
            "HRV": (15, 21),
            "KEM": (10, 20),
            "POV": (9, 22),
            "GLU": (9, 10),
            "LAT-A": (10, 12),
            "NJEM-A": (10, 13),
            "LIU": (10, 14),
            "GEO": (10, 25),
            "SRP": (15, 24),
            "MAG": (14, 20),
            "ITA": (14, 18),
        }.get(key, (plan["op"], plan["st"] - 1))
        count = 0
        ctx = ""
        parent = ""
        for j in range(lo, hi + 1):
            page = doc[j - 1]
            start = count

            def emit(t, source, ctx="", parent=""):
                nonlocal count
                count += 1
                rows.append(
                    [
                        key,
                        key + "-%02d-%03d" % (j, count - start),
                        j,
                        source,
                        ctx,
                        parent,
                        t,
                        url + "#page=" + str(j),
                    ]
                )

            if k in ["FIZ", "LOG", "ENG", "FRA", "TAL", "SPA", "NJEM", "CES"]:
                for b in prose(page.get_text(), k):
                    emit(b, "popis")
            else:
                tt = [t.extract() for t in page.find_tables().tables]
                for ix, table in enumerate(tt, 1):
                    for rn, r in enumerate(table, 1):
                        if len(r) < 2:
                            continue
                        a, b = fix(r[0]), fix(r[1])
                        if not any(r[1:]):
                            if a:
                                ctx = a
                            continue
                        if k == "POV" and j >= 12:
                            if rn <= 2:
                                continue
                            if b:
                                parent = b
                            for part in (r[2] or "").split("•")[1:]:
                                emit(
                                    parent + " " + fix(part),
                                    f"tablica {ix}, redak {rn}",
                                    ctx,
                                    parent,
                                )
                            continue
                        col = (
                            1
                            if k in ["FIL", "ETI", "BIO", "POV", "VJE", "HRV", "INF"]
                            else len(r) - 1
                        )
                        v = fix(r[col])
                        if not v or re.match(
                            r"^(RAZRADA|OBRAZOVNI ISHOD|РАЗРАДА|ESITO SPECIFICO|OKTATÁSI|POTPODRUČJE|PODRUČJE ISPITIVANJA)",
                            v,
                        ):
                            continue
                        if k in ["HRV", "BIO", "FIL", "ETI", "VJE", "POV", "INF"]:
                            if a:
                                parent = a
                            if k == "HRV":
                                ctx = {
                                    15: "Čitanje književnog teksta",
                                    16: "Čitanje književnog teksta",
                                    17: "Čitanje neknjiževnog teksta",
                                    18: "Književnost",
                                    19: "Jezik",
                                    20: "Sažetak",
                                    21: "Esej",
                                }[j]
                                parent = ""
                            elif k in ["INF", "POV"]:
                                ctx = parent or ctx
                                parent = ""
                        elif k == "SOC":
                            if b:
                                ctx = b
                            if a:
                                parent = a
                        elif k == "MAT":
                            if b:
                                ctx = b
                            if a:
                                parent = a
                        else:
                            if a and k != "KEM":
                                ctx = a
                            if b:
                                parent = b
                        for item in pick(r[col], k):
                            emit(item, f"tablica {ix}, redak {rn}", ctx, parent)
            stats.append([key, j, count - start, url + "#page=" + str(j)])
            if count == start:
                skips.append((key, j))
        print(key, count, flush=True)
    for fn, head, data in [
        (
            "Jedinice",
            [
                "Plan",
                "ID",
                "Stranica PDF",
                "Mjesto",
                "Područje",
                "Nadređeni redak",
                "Stavka iz kataloga",
                "Izvor",
            ],
            rows,
        ),
        ("Stranice", ["Plan", "Stranica PDF", "Stavke", "Izvor"], stats),
    ]:
        with (root / (fn + ".csv")).open("w", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows(data)
    print(len(rows), skips)


if __name__ == "__main__":
    run()
