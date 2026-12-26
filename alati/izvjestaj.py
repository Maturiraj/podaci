"""Izrada provjerljivog izvještaja iz javnih tablica, bez mreže."""

from pathlib import Path
import csv, json, os, collections

os.chdir(Path(__file__).resolve().parents[1])
root = Path("provjera")


def read(name):
    return list(csv.reader((root / (name + ".csv")).open(encoding="utf-8-sig")))[1:]


def write(name, head, rows):
    with (root / (name + ".csv")).open("w", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


plans = {x["id"]: x for x in json.load(open("podaci/plan.json"))}
units = read("Jedinice")
proposals = {r[0]: r[1:] for r in read("Prijedlozi")}
assert len(units) == len(proposals) == len(set(r[1] for r in units)) == 2090
assert collections.Counter((r[0], r[2]) for r in units) == collections.Counter(
    {(r[0], r[1]): int(r[2]) for r in read("Stranice")}
)
sources = read("Dohvat")
assert [r[0] + "|" + r[1] for r in sources] == (
    root / "izbor.txt"
).read_text().splitlines()
decisions = {}
refs = collections.defaultdict(dict)
status = {"tema": "Tema u naslovu", "dio": "Djelomično", "praznina": "Praznina u planu"}
names = {
    1: "Galić i Kučanda · 2011./12.",
    3: "Pomak · 2009.",
    27: "Josip Ćirić · Logika 3.2",
}
types = {
    1: "Maturalna skripta, PDF",
    3: "Maturalna skripta, PDF",
    27: "Dopunska skripta, tekst",
    102: "Prodajni opisi",
}
for l in (root / "nalazi.txt").read_text().splitlines():
    k, j, number, st, ids, comment = l.split("|")
    id = k + "-" + j
    assert id not in decisions and id in proposals
    decisions[id] = (plans[k]["a"][int(number) - 1], status[st], comment)
    for i in map(int, ids.split(",")):
        code, url, t, name, final, size, digest = sources[i - 1]
        assert t.startswith(("PDF", "HTML")) and code in [k, k.split("-")[0], "SVI"], (
            k,
            i,
        )
        typ = types.get(
            i,
            (
                "Naslov ili opis"
                if i in (4, 7, 11, 15)
                else (
                    "Maturalna skripta, popis poglavlja"
                    if i >= 103
                    else "Dopunski izvor"
                )
            ),
        )
        refs[k][i] = (typ, names.get(i, name), url)
assert set(refs) == set(plans)
audit = []
findings = []
summary = []
links = []
for k, p in plans.items():
    chapters = {a["i"]: a for a in p["a"]}
    rr = [r for r in units if r[0] == k]
    md = [
        f"# {p['name']} · 2026./27.",
        f"[Aktualni plan prema ishodima](../pokrice/{k}.md) · [Plan poglavlja](../predmeti/{k}.md) · [Katalog]({p['cat']}) · [Metoda i svi nalazi](README.md)",
        "## Usporedba i preporuke",
    ]
    details = [
        "## Stavke iz kataloga",
        "Oznaka poglavlja pokazuje gdje provjeriti ili dodati sadržaj. Praznina označuje izostanak izričitog zahtjeva u naslovu ili napomeni. Za retke sa statusom „Prijedlog” tek treba provjeriti vezu.",
        "| ID i stranica PDF-a | Zahtjev | Poglavlje | Nalaz |\n|---|---|---|---|",
    ]
    gaps = review = 0
    for n, (code, id, page, pos, area, parent, text, url) in enumerate(rr, 1):
        order, i, title, score, i2, title2, score2 = proposals[id]
        assert (
            n == int(order)
            and chapters[i]["t"] == title
            and (not i2 or chapters[i2]["t"] == title2)
        )
        assert url == p["cat"] + "#page=" + page
        a, st, c = decisions.get(id, (chapters[i], "Prijedlog", ""))
        if c:
            review += 1
            gaps += int(st == status["praznina"])
            md.append(
                f"**{st} · [{id}]({url})**\n\n{text}\n\n**{a['i']} · {a['t']}** — {c}"
            )
        record = [k, id, page, text, st, a["i"], a["t"], c, url]
        audit.append(record)
        if c:
            findings.append(record)
        details.append(
            f"| [{id}]({url}) | "
            + text.replace("|", "&#124;")
            + f" | {a['i']} | {st} |"
        )
    md.extend(
        [
            "## Vanjski materijali",
            "\n".join(
                f'- {typ} · [{name.replace("[","(").replace("]",")")}]({url.replace("(","%28").replace(")","%29")})'
                for typ, name, url in refs[k].values()
            ),
        ]
    )
    if k in ["BIO", "LOG"]:
        md.append("[Pojmovi po poglavljima i mjesta u skriptama](Tragovi-skripti.csv)")
    md.extend(details[:2])
    md.append("\n".join(details[2:]))
    (root / (k + ".md")).write_text("\n\n".join(md) + "\n")
    for typ, name, url in refs[k].values():
        links.append([k, typ, name, url])
    kind = next(iter(refs[k].values()))[0]
    if 102 in refs[k] and kind == "Dopunski izvor":
        kind = "Prodajni opisi i dopuna"
    summary.append([k, p["name"], kind, len(rr), review, gaps, len(rr) - review])
reverse = []
for k, p in plans.items():
    for ch in p["a"]:
        codes = [r[1] for r in audit if r[0] == k and r[5] == ch["i"]]
        others = [
            id
            for id, pr in proposals.items()
            if pr[4] == ch["i"] and id.startswith(k + "-") and id not in codes
        ]
        reverse.append(
            [k, ch["i"], ch["t"], len(codes), ", ".join(codes), ", ".join(others)]
        )
assert len(reverse) == 809 and sum(x[3] for x in reverse) == len(audit)
write(
    "Po-poglavlju",
    [
        "Plan",
        "Oznaka",
        "Naslov",
        "Broj primarnih veza",
        "Nalazi ili prvi prijedlog",
        "Dodatni kandidati iz modela",
    ],
    reverse,
)
header = [
    "Plan",
    "ID",
    "Stranica PDF",
    "Zahtjev",
    "Status",
    "Poglavlje za provjeru ili dopunu",
    "Naslov",
    "Usporedba i preporuka",
    "NCVVO",
]
write("Matrica", header, audit)
write("Nalazi", header, findings)
write("Izbor-izvora", ["Plan", "Vrsta uvida", "Naziv", "URL"], links)
write(
    "Pregled",
    [
        "Plan",
        "Predmet",
        "Dostupna građa",
        "Stavke",
        "Obrazloženi nalazi",
        "Praznine",
        "Samo prijedlog",
    ],
    summary,
)
gaps = [r for r in findings if r[4] == status["praznina"]]
assert len(findings) == len(decisions)
table = "\n".join(
    f"| [{name}]({k}.md) | {kind} | {total} | {checks} | {missing} | {left} |"
    for k, name, kind, total, checks, missing, left in summary
)
(root / "README.md").write_text(f"""# Početna usporedba prije dopuna · 2026./27.

[Aktualna provjera i dopune svih planova](../pokrice/README.md). Ovdje su sačuvani prvi nalazi i usporedba vanjskih skripti prije izmjena.

**Stanje prije dopuna** U {len(set(r[0] for r in gaps))} planova pronađeno je {len(gaps)} zahtjeva kojih nema izrijekom u naslovima ili napomenama. To je donja granica. Za {len(findings)} od {len(units)} izdvojenih stavki postoji obrazložen nalaz. Za preostalih {len(audit)-len(findings)} postoji prijedlog za provjeru. Planovi nemaju puni nastavni tekst iz kojega bi se mogla ocijeniti izvedba.

[Obrazloženi nalazi i dopune](Nalazi.csv) · [Cijela matrica](Matrica.csv) · [Izbor izvora](Izbor-izvora.csv) · [Pregled po planovima](Pregled.csv) · [Svih 809 poglavlja](Po-poglavlju.csv)

Obrnuti popis uključuje i uvodna poglavlja i simulacije. Poglavlje bez pridružene stavke može biti korisno za ponavljanje ili za vještinu koja se obrađuje u više poglavlja.

## Prvo dopuniti

- **GEO** · Prije koordinata dodati Zemlju u svemiru. PDF str. 21 traži položaj, istraživanje svemira i razlikovanje struktura. U globalizaciji obraditi multinacionalne kompanije.
- **PIG, PSI i INF** · Uvrstiti hrvatsku tranziciju, osmisliti primjer prosocijalnog ponašanja i uvježbati sažimanje datoteka.
- **LAT-A, GRK i SRP** · Uvesti metričke sheme, grčku baštinu u Hrvatskoj i analizu filmskih izražajnih sredstava. U tablici nalaza svaki zahtjev ima poveznicu na točnu stranicu.

## Planovi

Klik na predmet otvara nalaz, izvore i sve izdvojene stavke za tu razinu. Praznine su podskup obrazloženih nalaza.

| Predmet | Dostupna građa | Stavke | Nalazi | Praznine | Samo prijedlog |
|---|---|---:|---:|---:|---:|
{table}

[Usporedba pojmova za svaki redak](Usporedba-pojmova.csv) uspoređuje prvih šest slova duljih riječi s naslovom i napomenom svakog poglavlja u istom planu, uz izostavljanje čestih glagola. Dodatno su uspoređeni tekstovi biologije i logike te popisi poglavlja Gradiva. Broj izvora je redni broj adrese u izbor.txt. Prazan zadnji stupac znači da nema usporedivog teksta u toj analizi. Različiti jezici, pisma, sinonimi i homonimi ograničavaju metodu. Podudarnost služi za pretragu i ne utječe na status nalaza.

## Što potvrđuju izvori

Python je pokušao dohvatiti {len(sources)} adresa uključujući neuspjele dohvate i zrcala. [Dnevnik](Dohvat.csv) bilježi odgovor i SHA-256 preuzetog sadržaja. Naslov, prodajni opis ili pregled poglavlja ne potvrđuju sadržaj nedostupnih stranica. Pretraga je ograničena i HTTP odgovorom 429. Dopunska građa uključuje udžbenike, gramatičke preglede i strane pripreme. Za predmete gdje je navedena samo dopuna i dalje tražimo maturalnu skriptu.

[Tragovi u skriptama](Tragovi-skripti.csv) pokazuju pojavljivanja početka riječi u dva različita PDF-a biologije i tekstu Ćirićeve Logike. Dvije adrese prvog PDF-a imaju isti sažetak. Za Logiku se broje blokovi od 2000 znakova, od početka teksta stranice. Nula može biti posljedica sinonima ili kodiranja. Pojava riječi može biti samo u kazalu. Završne simulacije nisu pretraživane. Javno su spremljeni opisi, veze i rezultati pretrage, bez tuđih skripti.

## Granice provjere

1. [Stranice](Stranice.csv) i [jedinice](Jedinice.csv) upućuju na izdanje NCVVO-a provjereno prema kontrolnim zbrojevima u [popisu kataloga](../podaci/Katalozi.csv). Brojevi označuju stranice PDF-a. Matematika B obuhvaća str. 9–10, a A str. 11–13.
2. Jedinica može biti opći ishod, razrada, točka popisa ili sadržaj propisan uz vještinu. Ponavljanja u različitim retcima ostaju vidljiva. Povijest sadrži opće ishode i razradu. Na uvodnim stranicama francuskog 9 i 33 nema izdvojenih točaka. Prijenos tablica i prijelome redaka treba provjeriti uz PDF. Zasebni popisi djela, skladbi, smjernice i primjeri pokusa nisu iscrpno revidirani.
3. [Rasponi](rasponi.txt) su urednički izbor mogućih poglavlja. Svaki par označava početni redni broj jedinice unutar plana i redne brojeve poglavlja do sljedeće granice, od 1. [Prijedlozi](Prijedlozi.csv) rangiraju do dva naslova unutar raspona kosinusnom sličnošću višejezičnog MiniLM modela. Nizak rezultat ili jedini kandidat može značiti lošu vezu. Rezultat nije postotak pokrića.
4. [Obrazložene odluke](nalazi.txt) imaju prednost u matrici. Tema u naslovu potvrđuje samo temu. Djelomično označava širi naslov kojem treba konkretan zadatak. Za prazninu je predloženo mjesto dopune. Za konačnu potvrdu za svaki redak provjeriti glagol, sadržaj, uvjete i dokaz u lekciji ili zadatku.

## Obnova iz korijena repozitorija

Za izradu izvještaja iz spremljenih tablica dovoljan je Python i naredba `python alati/izvjestaj.py`. Za novi dohvat instalirati ovisnosti i pripremiti PDF-ove u direktoriju katalozi prema [uputama](../Obnova.md). Mrežni izvori se mogu promijeniti. U tom slučaju ponovno pregledati nalaze prije objave. Novi izvor dodati na kraj popisa izbor.txt jer se koristi redni broj.

```sh
python -m pip install -r provjera/requirements.txt
python alati/materijali.py
python alati/usporedi.py
python alati/ishodi.py
python alati/povezi.py
python alati/izvjestaj.py
python alati/tragovi_ishoda.py
python alati/provjera.py
```

Dodatno pretraživanje javnih rezultata pokreće se s `python alati/trazi.py`. Zaustavlja se na odbijenom upitu. Neprovjerene rezultate i preuzete datoteke čuva lokalno u CACHE, model u MODEL_DIR. Model i tokenizator provjeravaju se prema SHA-256. Promjena kataloga zahtijeva novu provjeru granica stranica, raspona i nalaza.
""")
print(
    len(audit),
    len(findings),
    len(gaps),
    len(set(r[0] for r in gaps)),
    len(set(r[3] for r in links)),
)
