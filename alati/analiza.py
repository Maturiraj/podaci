"""Zajednički tijek obrade ispita, ishoda i skripti."""

from pathlib import Path
from functools import lru_cache
import importlib.util
import csv, json, os, hashlib, re, argparse, importlib
from collections import Counter, defaultdict

os.chdir(Path(__file__).resolve().parents[1])
root = Path("analiza")



@lru_cache(maxsize=1)
def historical():
    result = set()
    for doc in Path("rokovi-obradeni").glob("*/README.md"):
        data = doc.with_name("Zadatci.csv" if doc.parent.name=="MAT" else "Cestice.csv")
        if not data.exists():
            continue
        with data.open(encoding="utf-8-sig",newline="") as f:
            for r in csv.DictReader(f):
                result.add("MAT-"+r["Razina"] if doc.parent.name=="MAT" else r.get("Predmet") or r["Plan"])
    return result


def faza(folder):
    if (folder / "Radna-matrica.csv").exists():
        return "Radna matrica i dopune"
    if (folder / "Pitanja.csv").exists():
        return "Analiza postoji"
    pilot = Path("pilot/Cestice.csv")
    if pilot.exists() and folder.name in {r[1] for r in read(pilot)}:
        return "Pilot i povijesni rokovi" if folder.name in historical() else "Pilot 2026. I. rok"
    if folder.name in historical():
        return "Povijesni rokovi · izdvojeni zapisi"
    return "Pripremljeni ulazi"


def read(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.reader(f))[1:]


def write(p, head, data):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        for r in data:
            assert len(r) == len(head), r
            w.writerow(r)


plans = {p["id"]: p for p in json.load(open("podaci/plan.json"))}
catalog = read("pokrice/Matrica.csv")
pdfs = read("podaci/PDF.csv")


def data(k):
    packages = {r[6]: r for r in read("rokovi/" + k + ".csv")}
    docs = [r for r in pdfs if r[0] in packages]
    targets = {r[1]: r for r in catalog if r[0] == k}
    return packages, docs, targets


def pdftext(h):
    import fitz

    raw = Path("objekti", h[:2], h).read_bytes()
    if hashlib.sha256(raw).hexdigest() != h:
        raise ValueError(h)
    with fitz.open(stream=raw, filetype="pdf") as d:
        return [p.get_text() for p in d]


def prepare():
    summary = []
    for k, p in plans.items():
        packs, docs, targets = data(k)
        folder = root / k
        write(
            folder / "Ulazi.csv",
            ["Paket", "Godina", "Rok", "Dohvat", "PDF", "URL"],
            [
                [id, r[1], r[2], r[7], sum(x[0] == id for x in docs), r[8]]
                for id, r in packs.items()
            ],
        )
        write(
            folder / "Plan.csv",
            ["Poglavlje", "Naslov", "Stavke", "Dodatci"],
            [
                [a["i"], a["t"], ", ".join(a["ishodi"]), ", ".join(a["dodatci"])]
                for a in p["a"]
            ],
        )
        if not (folder / "Revizije.csv").exists():
            write(
                folder / "Revizije.csv",
                [
                    "ID",
                    "SHA256",
                    "Tema",
                    "Ishodi",
                    "Plan",
                    "Aplikacija",
                    "Obrazloženje",
                    "Pregledao",
                ],
                [],
            )
        write(
            folder / "Katalog.csv",
            ["ID", "Vrsta", "Zahtjev", "Plan", "Referenca"],
            [[x, r[3], r[6], r[7], r[-1]] for x, r in targets.items()],
        )
        summary.append(
            [
                k,
                p["name"],
                len(packs),
                len(docs),
                len(targets),
                len(p["a"]),
                faza(folder),
            ]
        )
    write(
        root / "Predmeti.csv",
        ["Plan", "Predmet", "Paketi", "PDF", "Stavke s dodatcima", "Poglavlja", "Faza"],
        summary,
    )


def report(k, questions, app, corrections):
    folder = root / k
    packs, docs, targets = data(k)
    known = {(r[0], r[1], r[5]): int(r[2]) for r in docs}
    chapters = {a["i"]: a["t"] for a in plans[k]["a"]}
    seen = set()
    counts = Counter()
    stats = Counter()
    rev = defaultdict(set)
    edits = read(folder / "Revizije.csv")
    byid = {q[0]: q for q in questions}
    assert len(edits) == len({r[0] for r in edits})
    for id, h, topic, out, ch, app_ids, note, reviewer in edits:
        q = byid[id]
        assert (
            q[14] == h and q[8] != "Izuzeto" and note.strip() and reviewer.strip()
        ), id
        q[4:10] = [topic, out, ch, app_ids, "Pregledano", note + " · " + reviewer]
    for q in questions:
        (
            id,
            exam,
            number,
            kind,
            topic,
            targets_str,
            chapters_str,
            apps,
            status,
            method,
            key,
            keysrc,
            pack,
            name,
            h,
            page,
            url,
        ) = q
        assert (
            id not in seen
            and 0 < int(page) <= known[pack, name, h]
            and url == packs[pack][8]
        ), id
        seen.add(id)
        stats[exam, kind] += 1
        if status == "Izuzeto":
            assert not any([targets_str, chapters_str, apps])
            continue
        assert targets_str and chapters_str and topic and method
        for x in targets_str.split("|"):
            assert x in targets, (id, x)
            rev[x].add(id)
        for ch in chapters_str.split("|"):
            assert ch in chapters
            counts[ch, exam] += 1
        if apps:
            assert set(apps.split("|")) <= set(app)
    write(
        folder / "Pitanja.csv",
        [
            "ID",
            "Ispit",
            "Broj",
            "Tip",
            "Tema",
            "Ishodi",
            "Plan",
            "Aplikacija",
            "Status",
            "Osnova procjene",
            "Ključ",
            "Izvor ključa",
            "Paket",
            "Datoteka",
            "SHA256",
            "PDF stranica",
            "URL paketa",
        ],
        questions,
    )
    write(
        folder / "Za-pregled.csv",
        [
            "ID",
            "SHA256",
            "Tema",
            "Ishodi",
            "Plan",
            "Aplikacija",
            "Obrazloženje",
            "Pregledao",
            "Status",
            "PDF stranica",
            "URL",
        ],
        [
            [q[0], q[14], *q[4:8], "", "", q[8], *q[-2:]]
            for q in sorted(
                questions, key=lambda q: (q[8] == "Provjeriti", q[1]), reverse=True
            )
            if q[8] not in ("Izuzeto", "Pregledano")
        ],
    )
    write(
        folder / "Veze.csv",
        ["ID zadatka", "Ishod", "Zahtjev", "Katalog"],
        [
            [id, x, targets[x][6], targets[x][-1]]
            for x in targets
            for id in sorted(rev[x])
        ],
    )
    write(
        folder / "Ishodi.csv",
        ["Ishod", "Zahtjev", "Broj povezanih jedinica", "Izvor"],
        [[x, r[6], len(rev[x]), r[-1]] for x, r in targets.items()],
    )
    write(
        folder / "Ispravci.csv",
        [
            "Prioritet",
            "Područje",
            "Zatečeno",
            "Izmjena",
            "Dokaz u skripti ili matrici",
            "Referenca",
        ],
        corrections,
    )
    write(
        folder / "Poglavlja.csv",
        [
            "Oznaka",
            "Naslov",
            "Povezane jedinice",
            "Pojavljuje se u ispita",
            "Poglavlja aplikacije",
        ],
        [
            [
                ch,
                t,
                sum(n for (c, e), n in counts.items() if c == ch),
                sum(c == ch for c, e in counts),
                "|".join(
                    sorted(
                        {
                            a
                            for q in questions
                            if ch in q[6].split("|")
                            for a in q[7].split("|")
                            if a
                        }
                    )
                ),
            ]
            for ch, t in chapters.items()
        ],
    )
    write(
        folder / "Po-godinama.csv",
        ["Plan", "Naslov"] + sorted({q[1][:4] for q in questions}),
        [
            [c, t]
            + [
                sum(n for (ch, exam), n in counts.items() if ch == c and exam[:4] == yr)
                for yr in sorted({q[1][:4] for q in questions})
            ]
            for c, t in chapters.items()
        ],
    )
    write(
        folder / "Bez-primjera.csv",
        ["ID", "Vrsta", "Zahtjev", "Plan", "Izvor"],
        [[x, r[3], r[6], r[7], r[-1]] for x, r in targets.items() if not rev[x]],
    )
    kinds = sorted({b for a, b in stats})
    write(
        folder / "Ispiti.csv",
        ["Ispit"] + kinds,
        [
            [exam] + [stats[exam, b] for b in kinds]
            for exam in sorted(set(a for a, b in stats))
        ],
    )
    print(
        k,
        len(questions),
        len(set(a for a, b in stats)),
        Counter(q[3] for q in questions),
        Counter(q[8] for q in questions),
    )


def run(k):
    name = "predmet_" + k.lower().replace("-", "_")
    if k not in plans or not importlib.util.find_spec(name):
        raise SystemExit(
            f"{k} nema modul za čitanje ispita. Pogledaj analiza/README.md."
        )
    mod = importlib.import_module(name)
    report(k, *mod.run(k, data(k), pdftext, write, root / k))
    if hasattr(mod, "after_report"):
        mod.after_report()


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("plan", nargs="*")
    args = cli.parse_args()
    if args.plan:
        prepare()
    for k in args.plan:
        run(k)
    prepare()
