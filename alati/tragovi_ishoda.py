"""Neovisna leksička provjera svih redaka, bez zaključka o ostvarenosti.

python alati/tragovi_ishoda.py                 usporedba plana s vanjskim izvorima
python alati/tragovi_ishoda.py SOC [--ref R]   stavke Katalog.csv bez traga u gradivu ili pitanjima skripti
"""

from pathlib import Path
import collections, csv, hashlib, html, json, os, re, subprocess, sys


MAPE = {"SOC": ["sociologija", "soc-dopune"], "HRV": ["hrv-components"], "NJEM": ["nje"], "SPA": ["spn"], "GLU": ["gla"], "LIU": ["lik"]}
PITANJE = re.compile(r"(?<![\w-])(q|opts|pitanje|exp|fb)\s*:|data-q=|class=\\?\"[^\"]*(mat-ex|quiz|kviz)")
ODJELJAK = re.compile(r"^  (\w+): [\[{]")


def korijeni(text):
    skip = "pristu učeni primje navest opisat objasn odredi razlik razliko prepoz uspore analiz procje poveza tumači korist primij razumj isprav prikaz poznav različ temelj osnovn pojedi pojmov određe naveden".split()
    out = set()
    for w in re.findall(r"[^\W\d_]{4,}", text.lower()):
        s = w[: max(4, min(6, len(w) - 2))]
        if w not in ("između", "svojih", "kojima") and not any(s.startswith(x[:6]) or x.startswith(s) and len(s) > 4 for x in skip):
            out.add(s)
    return out


def skripte(predmet, ref, repo):
    """[(datoteka, redak, vrsta, tekst)] iz mapa predmeta na zadanoj reviziji."""
    def git(*a):
        return subprocess.check_output(["git", "-C", str(repo), *a], text=True)

    code = predmet.split("-")[0]
    imena = MAPE.get(code, [code.lower(), code.lower() + "-dopune"])
    sve = git("ls-tree", "-r", "--name-only", ref, "app/skripte/data").splitlines()
    datoteke = [f for f in sve if f.endswith(".js") and f.split("/")[3].removesuffix(".js") in imena and not f.endswith(("index.js", "meta.js", "load.js"))]
    redci = []
    for f in datoteke:
        odjeljak = ""
        stil = False
        for n, raw in enumerate(git("show", f"{ref}:{f}").splitlines(), 1):
            stil = stil or "<style" in raw
            if stil:
                stil = "</style>" not in raw
                continue
            if m := ODJELJAK.match(raw):
                odjeljak = m[1]
            pitanje = odjeljak in ("kviz", "vjezbe", "dijagnostika") or PITANJE.search(raw)
            tekst = html.unescape(re.sub(r"<[^>]*>", " ", raw))
            if len(tekst.strip()) > 3:
                redci.append((f.removeprefix("app/skripte/data/"), n, "pitanje" if pitanje else "gradivo", tekst[:4000]))
    return redci


def najbolje(termini, redci, vrsta):
    """Najveći udio korijena zahtjeva u pet susjednih redaka iste vrste."""
    best = (0.0, "")
    po = [r for r in redci if r[2] == vrsta]
    stems_ = [korijeni(r[3]) for r in po]
    for i, r in enumerate(po):
        nadeno = set()
        for j in range(i, min(i + 5, len(po))):
            if po[j][0] == r[0]:
                nadeno |= termini & stems_[j]
        udio = len(nadeno) / len(termini)
        if udio > best[0]:
            best = (udio, f"{r[0]}:{r[1]}")
    return best


def pokrivenost(predmet, ref="origin/main", repo=Path("..", "skripte"), prag=1.0):
    katalog = list(csv.DictReader(open(f"analiza/{predmet}/Katalog.csv", encoding="utf-8-sig")))
    redci = skripte(predmet, ref, repo)
    if not redci:
        sys.exit(f"{predmet}: nema datoteka skripte na {ref}")
    rows = []
    for r in katalog:
        t = korijeni(r["Zahtjev"]) or {r["Zahtjev"].lower()[:6]}
        g, gm = najbolje(t, redci, "gradivo")
        q, qm = najbolje(t, redci, "pitanje")
        nalaz = " i ".join(x for x, v in (("gradiva", g), ("pitanja", q)) if v < prag)
        rows.append([r["ID"], r["Zahtjev"], r["Plan"], round(g, 2), gm, round(q, 2), qm, "bez " + nalaz if nalaz else "kandidat postoji"])
    out = Path("analiza", predmet, "Pokrivenost-kandidati.csv")
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Zahtjev", "Plan", "Udio u gradivu", "Mjesto gradiva", "Udio u pitanjima", "Mjesto pitanja", "Nalaz"])
        w.writerows(rows)
    bez = sorted((r for r in rows if r[7] != "kandidat postoji"), key=lambda r: r[3] + r[5])
    print(f"{predmet} @ {ref}: {len(katalog)} stavki, bez punog traga {len(bez)} (gradivo {sum(r[3] < prag for r in rows)}, pitanje {sum(r[5] < prag for r in rows)}). Sve: {out}")
    for r in bez[:27]:
        print(f"{r[0]} g={r[3]:.2f} p={r[5]:.2f} {r[1][:70]}")
    if len(bez) > 27:
        print(f"… još {len(bez) - 27} u datoteci")


def read(name):
    return list(csv.reader(open("provjera/" + name + ".csv", encoding="utf-8-sig")))[1:]


def stems(text):
    skip = "pristu učenik primjer navest opisat objasn odredi razlik prepoz uspore analiz procje poveza tumači korist primij razumj isprav prikaz poznav prepoz teksto različ pripre matura zadatk zadaci zadatc ispitn ispit ujedi obilje osnovn navede izdvaja određe pojmov pojedi temelj primjer izraču odabra izdvoj prikaz sličn važnos prepozn".split()
    return {
        w[:6]
        for w in re.findall(r"[^\W\d_]{6,}", text.lower())
        if not any(w.startswith(s) for s in skip)
    }


if len(sys.argv) > 1:
    a = sys.argv[1:]
    opcija = lambda ime, d: a[a.index(ime) + 1] if ime in a else d
    os.chdir(Path(__file__).resolve().parents[1])
    pokrivenost(a[0], opcija("--ref", "origin/main"), Path(opcija("--repo", "../skripte")).resolve())
    sys.exit()

from materijali import cache

corpus = collections.defaultdict(dict)
for i, (k, u, t, *_) in enumerate(read("Dohvat"), 1):
    if i not in (1, 3, 27, 103, 104, 105, 106, 107, 108, 109):
        continue
    path = cache / hashlib.sha256(u.encode()).hexdigest()
    corpus[k][i] = stems(path.with_suffix(".txt").read_text())
chapters = {
    p["id"]: {a["i"]: stems(a["t"] + " " + a["n"]) for a in p["a"]}
    for p in json.load(open("podaci/plan.json"))
}
with open("provjera/Usporedba-pojmova.csv", "w", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "ID",
            "Plan",
            "Predložena oznaka",
            "Zajednički počeci riječi",
            "Druge oznake sa zajedničkim početkom",
            "Usporedba s vanjskim tekstom (broj izvora i podudaranja)",
        ]
    )
    for k, id, _, text, _, ch, *rest in read("Matrica"):
        terms = stems(text)
        shared = terms & chapters[k][ch]
        other = [
            code for code, words in chapters[k].items() if code != ch and terms & words
        ]
        src = [
            str(i) + " · " + (", ".join(sorted(terms & words)) or "bez podudaranja")
            for i, words in corpus[k].items()
        ]
        w.writerow(
            [id, k, ch, ", ".join(sorted(shared)), ", ".join(other), " / ".join(src)]
        )
