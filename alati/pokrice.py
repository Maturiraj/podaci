"""Izrada nastavnih obveza i dvosmjerna kontrola. Pokrenuti iz korijena projekta."""

from dopune import out, read, save, route, select, plans, fix
from obrada import activity, criterion
import fitz, csv, hashlib, json, re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from functools import lru_cache


def clean(t):
    for a, b in [
        ("specifčine", "specifične"),
        ("filozofji", "filozofij"),
        ("klasifci ira", "klasificira"),
    ]:
        t = t.replace(a, b)
    return t


def norm(t):
    return (
        re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", fix(t)).lower())
        .replace("fzi", "fiz")
        .replace("fli", "fil")
    )


def expand(s):
    numbers = []
    for item in s.split(","):
        ends = item.split("-")
        numbers.extend(range(int(ends[0]), int(ends[-1]) + 1))
    return numbers


def esc(s):
    return str(s).replace("|", "&#124;")


P = {p["id"]: p for p in plans}
docs = {}
for k, url, h, size in read(out / "Kontrola.csv"):
    path = Path("katalozi", url.split("/")[-1])
    assert url == P[k]["cat"] and hashlib.sha256(path.read_bytes()).hexdigest() == h
    docs[k] = fitz.open(path)
    assert len(docs[k]) == int(size)


@lru_cache(None)
def page(k, j):
    return norm(docs[k][j - 1].get_text())


rules = route()
old = {r[1]: r for r in read("provjera/Matrica.csv")}
original = read("provjera/Jedinice.csv")
extra = read(out / "Dodatci.csv")
hints = {(k, j, pos): v for k, j, pos, v in read(out / "Smjernice.csv")}
seen = set()
assert (
    len(old) == len(original) == 2090
    and len(set(p["cat"] for p in plans)) == 28
    and set(P) == set(docs) == set(rules)
)
byplan = defaultdict(list)
for r in original:
    byplan[r[0]].append(r)
mods = {}
for line in (out / "dorade.txt").read_text().splitlines():
    k, no, text = line.split("|")
    mods[k, int(no)] = text
assert set(k for k, n in mods) == set(P)
for k, p in P.items():
    assert min(rules[k]) == 1 and max(rules[k]) <= len(byplan[k])
    for i, a in enumerate(p["a"], 1):
        a["ishodi"] = []
        a["dodatci"] = []
        if (k, i) in mods:
            a["dopuna"] = mods[k, i]
            if a["dopuna"] not in a["n"]:
                a["n"] = (a["n"] + " " + a["dopuna"]).strip()
rows = []
summary = []
gaps = []
links = defaultdict(list)
evidence = []


def attach(k, id, j, kind, dest, t, pos, url, i=0, base="", context=""):
    if k == "HRV" and kind in [
        "Književni tekst",
        "Širi popis za esej",
        "Esej 2026./27.",
    ]:
        for surname, num in [
            ("Gundulić", 13),
            ("Mažuranić", 14),
            ("Šenoa", 15),
            ("Krleža", 16),
            ("Matoš", 29),
            ("Šimić", 30),
        ]:
            if surname in t:
                dest += "," + str(num)
    if k == "POV" and t.split()[0] in ("VP", "US", "RPI"):
        dest += "," + {"VP": "1", "US": "31", "RPI": "2"}[t.split()[0]]
    if k == "FIZ" and kind != "Preporučeni pokus":
        if "količine gibanja" in t:
            dest = "6,7"
        if "električnoga napona" in t:
            dest = "17"
        if "vektor" in t:
            dest = "3"
    if k == "VJE" and "Trojstvenoga" in t:
        dest = "11"
    if k == "INF" and id == "INF-09-009":
        dest = "18,19"
    if k == "KEM" and id == "KEM-14-004":
        dest = "1,2"
    if k == "GEO" and re.search("interpretira|dijagram|kartograf", t):
        dest += ",3,4"
    if k == "LIU" and "perspektiv" in t:
        dest += ",7"
    if k == "LIU" and "formaln" in t:
        dest += ",2,4"
    if k == "LIU" and kind == "Likovni primjer":
        dest = "22-26"
    if k == "CES" and i == 2:
        dest = "3,4"
    if k == "CES" and i == 22:
        dest = "7-10"
    if k == "BIO" and id == "BIO-10-001":
        dest = "2,3"
    if k == "ITA" and id == "ITA-D23-008":
        t = t.split(" I suoni delle")[0]
    if k == "SRP" and j == "10" and "филолошки" in t:
        dest = "1"
    if k == "SRP" and j == "10" and "писменост" in t:
        dest = "1"
    if k == "SRP" and j == "10" and "синтаксичке" in t:
        dest = "5"
    if k == "SRP" and j == "10" and "књижевне родове" in t:
        dest = "7"
    a = P[k]["a"]
    nums = expand(dest)
    assert all(1 <= n <= len(a) for n in nums)
    assert url == P[k]["cat"] + "#page=" + str(j), (id, url)
    source = page(k, int(j))
    parts = [t]
    if base and k == "POV" and int(j) >= 12:
        assert t.startswith(context)
        parts = [context, t[len(context) :]]
    if kind != "Dodatak po stranici":
        for part in parts:
            assert norm(part) and norm(part) in source, (id, part)
    test = activity(k, kind, i, t, rules[k])
    if base and criterion(t):
        test += " " + criterion(t)
    check = "Tekst na stranici" if len(parts) == 1 else "Oba stupca na stranici"
    if kind == "Dodatak po stranici":
        check = "Stranica dodatka"
    hint = hints.get((k, j, pos), "")
    if hint:
        seen.add((k, j, pos))
        if not base:
            raise ValueError(id)
    field = "ishodi" if base else "dodatci"
    chapters = [a[n - 1] for n in nums]
    for c in chapters:
        c[field].append(id)
        links[k, c["i"]].append(id)
    before = old[base][5] if base else ""
    change = (
        "Dodatna građa"
        if not base
        else (
            "Uključena dopuna"
            if old[base][4] == "Praznina u planu"
            else (
                "Preciziran opseg"
                if before in [c["i"] for c in chapters]
                else "Premješteno"
            )
        )
    )
    if change == "Uključena dopuna":
        target = next(c for c in chapters if c["i"] == before)
        assert target["dopuna"] in target["n"]
        gaps.append([k, id, t, before, target["dopuna"], test, url])
    names = ", ".join(c["i"] for c in chapters)
    rows.append(
        [k, id, base, kind, j, pos, t, names, context, hint, test, before, change, url]
    )
    evidence.append([id, k, j, check, url])


for k, p in P.items():
    for i, r in enumerate(byplan[k], 1):
        _, id, j, pos, area, parent, t, url = r
        assert old[id][3] == t and old[id][0] == k
        t = clean(t)
        dest = select(rules, k, i)
        if old[id][4] == "Praznina u planu":
            dest = str(
                next(jj for jj, c in enumerate(p["a"], 1) if c["i"] == old[id][5])
            )
        pieces = (
            re.split(r" (?=2\.2\.2\. |3\.1\.[23]\. )", t)
            if id in ["ITA-17-013", "ITA-17-015"]
            else [t]
        )
        for number, part in enumerate(pieces):
            sid = id if len(pieces) == 1 else id + chr(97 + number)
            if id == "ITA-17-013":
                dest = ["11-12,15", "14"][number]
            if id == "ITA-17-015":
                dest = ["19", "13", "1"][number]
            attach(
                k,
                sid,
                j,
                "Kataloška stavka",
                dest,
                part,
                pos,
                url,
                i,
                id,
                parent or area,
            )
    for q, id, j, typ, dest, t, pos, url in extra:
        if k == q:
            attach(k, id, j, typ, dest, t, pos, url)
assert Counter((r[0], r[4]) for r in rows if r[2]) == Counter(
    {(r[0], r[1]): int(r[3]) for r in read(out / "Brojanje.csv")}
)
assert set(hints) == seen and len(gaps) == 16
assert len(set(r[1] for r in rows)) == len(rows)
assert {r[2] for r in rows if r[2]} == set(old)
assert sum(bool(r[2]) for r in rows) == 2093
assert len(rows) == 2093 + len(extra)
head = [
    "Plan",
    "ID",
    "Prvotni ID",
    "Vrsta",
    "Stranica",
    "Mjesto",
    "Obveza za obradu",
    "Poglavlja",
    "Kontekst",
    "Smjernice uz redak",
    "Zadatak i kriterij",
    "Prijašnji prijedlog",
    "Odluka",
    "NCVVO",
]
save("Matrica.csv", head, rows)
save("Dokazi.csv", ["ID", "Plan", "PDF stranica", "Kontrola izvora", "Izvor"], evidence)
save(
    "Praznine.csv",
    ["Plan", "ID", "Obveza", "Poglavlje", "Dopuna plana", "Provjera", "Izvor"],
    gaps,
)
reverse = []
for k, p in P.items():
    a = p["a"]
    rr = [r for r in rows if r[0] == k]
    b = sum(bool(r[2]) for r in rr)
    ids = {r[2] for r in rr if r[2]}
    absent = {r[1] for r in byplan[k]} - ids
    assert not absent and len(ids) > 0
    summary.append(
        [
            k,
            p["name"],
            len(a),
            len(ids),
            b,
            len(rr) - b,
            sum(r[0] == k for r in gaps),
            len(absent),
        ]
    )
    md = [
        f"# {p['name']} · obveze za skriptu",
        f"[Plan](../predmeti/{k}.md) · [Katalog]({p['cat']}) · [Pregled i metoda](README.md)",
        f"U plan je raspoređeno {b} stavki iz početnog popisa nakon razdvajanja i {len(rr)-b} dodatnih jedinica. Više oznaka znači zajedničku obradu kroz navedena poglavlja. Primjeri i preporuke ostaju zasebno označeni.",
        "## Dopune poglavlja",
    ]
    for n, c in enumerate(a, 1):
        reverse.append(
            [
                k,
                c["i"],
                c["t"],
                ", ".join(c["ishodi"]),
                ", ".join(c["dodatci"]),
                c.get("dopuna", ""),
            ]
        )
        if c.get("dopuna"):
            md.append(f"**{c['i']} · {c['t']}** — {c['dopuna']}")
    prev = ""
    for r in rr:
        _, id, base, typ, j, pos, t, chap, context, hint, test, pre, chg, url = r
        if prev != typ:
            md.append(
                "## "
                + typ
                + "\n\n| ID i PDF | Poglavlja | Obveza | Zadatak i kriterij |\n|---|---|---|---|"
            )
            prev = typ
        md[-1] += f"\n| [{id}]({url}) | {esc(chap)} | {esc(t)} | {esc(test)} |"
    md.append(
        "Smjernice iz susjednih stupaca i prethodni prijedlozi dostupni su u [matrici](Matrica.csv)."
    )
    (out / (k + ".md")).write_text("\n\n".join(md) + "\n")
save(
    "Po-poglavlju.csv",
    ["Plan", "Oznaka", "Naslov", "Stavke", "Dodatci", "Dopuna"],
    reverse,
)
save(
    "Pregled.csv",
    [
        "Plan",
        "Predmet",
        "Poglavlja",
        "Izvorni retci",
        "Nakon razdvajanja",
        "Dodatci",
        "Dopunjene praznine",
        "Neraspoređeno",
    ],
    summary,
)
f = Path("podaci/Poglavlja-2027.csv")
table = list(csv.reader(f.open(encoding="utf-8-sig")))
index = {(p["name"], a["i"]): a for p in plans for a in p["a"]}
for r in table[1:]:
    a = index[r[0], r[2]]
    assert a["t"] == r[3]
    r[5] = a["n"]
    r[11] = ", ".join(a["ishodi"] + a["dodatci"])
assert len(reverse) == len(table) - 1 == 809
with f.open("w", encoding="utf-8-sig", newline="") as fp:
    csv.writer(fp).writerows(table)
Path("podaci/plan.json").write_text(json.dumps(plans, ensure_ascii=False))
print(
    len(rows),
    len(gaps),
    len(extra),
    len(seen),
    len(set(r[1] for r in rows if r[12] == "Premješteno")),
)

table = "\n".join(
    f"| [{name}]({k}.md) | {size} | {total} | {extras} | {fixed} | {missing} |"
    for k, name, size, initial, total, extras, fixed, missing in summary
)
(out / "README.md").write_text(f"""# Matura 2026./27. · pokrivenost planova

**U poglavlja su raspoređene sve {sum(r[4] for r in summary)} stavke iz pregledanih dijelova kataloga.** Za svaki je redak naveden zadatak s kriterijem provjere i poveznica na stranicu NCVVO-a. Postotak od 100 % odnosi se na raspored tih stavki u planovima. Kvaliteta budućih lekcija, njihova provedba i podudarnost svakog pojedinog tumačenja sa stručnim sudom ostaju za recenziju.

[Pregled](Pregled.csv) · [Matrica](Matrica.csv) · [Poglavlja](Po-poglavlju.csv) · [Dopune za 16 praznina](Praznine.csv) · [Pojmovi i smjernice](Smjernice.csv) · [Početna analiza](../provjera/README.md)

## Po predmetu

Klik na predmet otvara dopune, zahtjeve i provjere. Broj stavki obuhvaća opće ishode i njihove razrade. U dodatcima su i presjeci s osnovnim popisom. Isti se zahtjev može pojaviti uz više poglavlja.

| Plan | Poglavlja | Stavke | Dodatci | Dopunjene praznine | Neraspoređeno |
|---|---:|---:|---:|---:|---:|
{table}

## Kako čitati provjeru

- Prethodna matrica imala je 2090 redaka, od kojih je 2046 bilo samo prijedlog. Novi raspored po područjima zamjenjuje rangiranje po sličnosti naslova. Dva retka talijanskog jezika i književnosti na PDF str. 17 razdvojena su na pet stavki. Stara oznaka ostaje u stupcu Prvotni ID.
- [Kontrola izvora](Kontrola.csv) povezuje 35 planova s 28 kataloga prema SHA-256. [Brojanje](Brojanje.csv) uspoređuje {len(read(out/'Brojanje.csv'))} odabranih stranica po planu, prema oznakama, numeraciji, stupcima i ćelijama. [Dokazi](Dokazi.csv) bilježe provjeru teksta na stranici nakon normalizacije prijeloma, ligatura i tipografskih pogrešaka. Za povijest su zahtjev i sadržaj provjereni u dva stupca.
- [Dodatci](Dodatci.csv) sadrže {len(extra)} jedinice različitih vrsta. Među njima su 40 kurikulumskih ishoda hrvatskog, šest godišnjih izbora za esej, 109 razrada fizike, 30 likovnih i 60 glazbenih primjera. Pokusi označeni kao preporuke ili primjeri nisu zasebni obvezni ishodi. Klasični rječnici i tablice vode se po stranicama, a neki književni popisi po skupinama. Medijski sadržaj nije preuzet.
- [Raspored](raspored.txt) određuje početni redni broj stavke i redne brojeve poglavlja do sljedeće granice. [Dopune](dorade.txt) pobliže određuju sadržaj. Python primjenjuje pojedinačne iznimke, povezuje retke sa smjernicama i odabire nastavne postupke po predmetu i traženoj radnji. To je programska kontrola uz uredničke odluke. Može propustiti zahtjev izvan odabranih odjeljaka ili pogrešno rasporediti temu. Čitanje cijelog PDF-a i predmetna recenzija i dalje su potrebni prije objave lekcija.
- Nezavisna provjera objavljenih veza izvodi se naredbom `python alati/provjera.py`. Za obnovu s lokalnim PDF-ovima u direktoriju katalozi i PyMuPDF 1.26.6 redom pokrenuti donje naredbe iz korijena repozitorija. Provjeriti promjene kataloga prije izmjene raspona. Izvorna usporedba s vanjskim skriptama ostaje povijesna snimka.

```sh
python alati/ishodi.py
python alati/dopune.py
python alati/pokrice.py
python alati/planovi.py
python alati/pregled.py
python alati/provjera.py
```
""")
