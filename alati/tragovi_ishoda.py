"""Neovisna leksička provjera svih redaka, bez zaključka o ostvarenosti.

python alati/tragovi_ishoda.py                 usporedba plana s vanjskim izvorima
python alati/tragovi_ishoda.py SOC [--ref R]   stavke Katalog.csv bez traga u gradivu ili pitanjima skripti
"""

from pathlib import Path
import collections, csv, hashlib, html, json, os, re, subprocess, sys


MAPE = {"SOC": ["sociologija", "soc-dopune"], "HRV": ["hrv-components"], "NJEM": ["nje"], "SPA": ["spn"], "GLU": ["gla"], "LIU": ["lik"]}
RAZINE = {"A": "visa", "B": "niza"}
VRSTE = ("gradivo", "primjer", "pitanje")
PRIMJER = re.compile(r"""(?i)primjer|class=\\?"(ex[ -"]|ex-|mat-ex-|vc-ex)|\brazine(Data)?\s*:""")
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


def skripte(predmet, ref, repo, sirovo=False):
    """[(datoteka, redak, vrsta, tekst)] iz mapa predmeta na zadanoj reviziji."""
    def git(*a):
        return subprocess.check_output(["git", "-C", str(repo), *a], text=True)

    code = predmet.split("-")[0]
    imena = MAPE.get(code, [code.lower(), code.lower() + "-dopune"])
    sve = git("ls-tree", "-r", "--name-only", ref, "app/skripte/data").splitlines()
    datoteke = [f for f in sve if f.endswith((".js", ".jsx")) and f.split("/")[3].removesuffix(".js") in imena and not f.endswith(("index.js", "meta.js", "load.js"))]
    razina = RAZINE.get(predmet.partition("-")[2])
    if razina and any(f"/{razina}/" in f for f in datoteke):
        datoteke = [f for f in datoteke if f"/{razina}/" in f]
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
            tekst = raw if sirovo else html.unescape(re.sub(r"<[^>]*>", " ", raw))
            if len(tekst.strip()) > 3:
                vrsta = "pitanje" if pitanje else "primjer" if PRIMJER.search(raw) else "gradivo"
                redci.append((f.removeprefix("app/skripte/data/"), n, vrsta, tekst if sirovo else tekst[:4000]))
    return redci


def pripremi(redci, vrsta):
    """Redci jedne vrste s korijenima izračunatima jednom."""
    po = [r for r in redci if r[2] == vrsta]
    return po, [korijeni(r[3]) for r in po]


def najbolje(termini, pripremljeno):
    """Najveći udio korijena zahtjeva u pet susjednih redaka iste vrste."""
    best = (0.0, "")
    po, stems_ = pripremljeno
    for i, r in enumerate(po):
        if i and not termini & stems_[i]:
            continue
        nadeno = set()
        for j in range(i, min(i + 5, len(po))):
            if po[j][0] == r[0]:
                nadeno |= termini & stems_[j]
        udio = len(nadeno) / len(termini)
        if udio > best[0]:
            best = (udio, f"{r[0]}:{r[1]}")
            if udio == 1:
                break
    return best


def tragovi(predmet, ref="origin/main", repo=Path("..", "skripte"), katalog=None):
    """Po stavci kataloga: {vrsta: (udio korijena zahtjeva, mjesto)}; None ako skripte nema."""
    if katalog is None:
        katalog = list(csv.DictReader(open(f"analiza/{predmet}/Katalog.csv", encoding="utf-8-sig")))
    redci = skripte(predmet, ref, repo)
    if not redci:
        return None
    # Primjer je i dio gradiva: trag gradiva traži se u oba.
    gradivo = [(f, n, "gradivo", x) for f, n, v, x in redci if v != "pitanje"]
    po = {v: pripremi(gradivo if v == "gradivo" else redci, v) for v in VRSTE}
    van = []
    for r in katalog:
        t = korijeni(r["Zahtjev"]) or {r["Zahtjev"].lower()[:6]}
        van.append((r, {v: najbolje(t, po[v]) for v in VRSTE}))
    return van


def pokrivenost(predmet, ref="origin/main", repo=Path("..", "skripte"), prag=1.0):
    nalazi = tragovi(predmet, ref, repo)
    if nalazi is None:
        sys.exit(f"{predmet}: nema datoteka skripte na {ref}")
    rows = []
    for r, t in nalazi:
        (g, gm), (p, pm), (q, qm) = (t[v] for v in VRSTE)
        nalaz = " i ".join(x for x, v in (("gradiva", g), ("primjera", p), ("pitanja", q)) if v < prag)
        rows.append([r["ID"], r["Zahtjev"], r["Plan"], round(g, 2), gm, round(p, 2), pm, round(q, 2), qm, "bez " + nalaz if nalaz else "kandidat postoji"])
    out = Path("analiza", predmet, "Pokrivenost-kandidati.csv")
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Zahtjev", "Plan", "Udio u gradivu", "Mjesto gradiva", "Udio u primjerima", "Mjesto primjera", "Udio u pitanjima", "Mjesto pitanja", "Nalaz"])
        w.writerows(rows)
    bez = sorted((r for r in rows if r[9] != "kandidat postoji"), key=lambda r: r[3] + r[5] + r[7])
    print(f"{predmet} @ {ref}: {len(rows)} stavki, bez punog traga {len(bez)} (gradivo {sum(r[3] < prag for r in rows)}, primjer {sum(r[5] < prag for r in rows)}, pitanje {sum(r[7] < prag for r in rows)}). Sve: {out}")
    for r in bez[:27]:
        print(f"{r[0]} g={r[3]:.2f} e={r[5]:.2f} p={r[7]:.2f} {r[1][:70]}")
    if len(bez) > 27:
        print(f"… još {len(bez) - 27} u datoteci")


CINJENICA = re.compile(r"\b(1[5-9]\d\d|20\d\d)\b|\d+([.,]\d+)?\s*(%|posto|milij|tisuć)|\b\d{1,3}(\.\d{3})+\b|\bzakon|\bUstav|istraživa(nj|č)|\bstudij[aiu]\b|\bprema\s+[A-ZČĆŠŽĐ]|[„“][^”\"]{15,}[”\"]|\b(rekao|piše|tvrdi|navodi|definira|pokazao|pokazala)\b")
KOD = re.compile(r"[{};]\s*[a-z-]+\s*:|rgba\(|\dpx|function |=>|getElementById|var\(--|viewBox")


def cinjenice(predmet, ref="origin/main", repo=Path("..", "skripte")):
    """Rečenice s brojkom, godinom, zakonom, istraživanjem ili citatom, za ručnu provjeru."""
    vidjeno, rows = set(), []
    for f, n, vrsta, tekst in skripte(predmet, ref, repo, sirovo=True):
        dijelovi = [html.unescape(re.sub(r"<[^>]*>", " ", tekst))]
        dijelovi += [m[1] or m[2] for m in re.finditer(r"'((?:\\.|[^'\\]){25,})'|\"((?:\\.|[^\"\\]){40,})\"", tekst)]
        for dio in dijelovi:
            for s in re.split(r"(?<=[.!?])\s+(?=[A-ZČĆŠŽĐ„])|['{}]\s*,\s*[a-z]+:", dio):
                s = " ".join(s.split())[:500]
                if 20 < len(s) and CINJENICA.search(s) and not KOD.search(s) and s.lower() not in vidjeno:
                    vidjeno.add(s.lower())
                    rows.append([len(rows) + 1, f, n, vrsta, s])
    out = Path("analiza", predmet, "Cinjenice.csv")
    with out.open("w", encoding="utf-8-sig", newline="") as fp:
        w = csv.writer(fp)
        w.writerow(["Br", "Datoteka", "Redak", "Vrsta", "Rečenica"])
        w.writerows(rows)
    print(f"{predmet}: {len(rows)} rečenica za provjeru u {out}", dict(collections.Counter(r[1] for r in rows)))


TEME = {"obrazovanje": r"obrazov|škol|skriven\w+ kurik|učenik|nastav", "religija": r"religij|vjer[ausk]|crkv|sekular|sveto",
        "rad i kapitalizam": r"\brad[aui]?\b|radni|zaposl|kapital|industrij|otuđ|ekonom", "stanovništvo i gradovi": r"stanovni|demograf|urban|grad(a|ovi|ski)\b|natalitet",
        "ideologija": r"ideolog|liberaliz|konzervativ|socijaliz(am|ma)\b|nacionaliz", "siromaštvo": r"siroma"}


def ispiti(predmet, mapa, od=2022):
    """Pitanja stvarnih ispita od zadane godine koja spominju teme izvan kataloških ishoda."""
    rows, ukupno = [], 0
    for f in sorted(mapa.glob("20*.json")):
        if int(f.name[:4]) < od:
            continue
        for q in json.loads(f.read_text())["qs"]:
            ukupno += 1
            tekst = q.get("q", "") + " " + " ".join(map(str, q.get("opts") or []))
            teme = [k for k, r in TEME.items() if re.search(r, tekst, re.I)]
            if teme:
                rows.append([f.stem, q["id"], "; ".join(teme)])
    print(f"{predmet}: {len(rows)} od {ukupno} pitanja od {od}. spominje neku temu", dict(collections.Counter(t for r in rows for t in r[2].split("; "))))
    return rows


def read(name):
    return list(csv.reader(open("provjera/" + name + ".csv", encoding="utf-8-sig")))[1:]


def stems(text):
    skip = "pristu učenik primjer navest opisat objasn odredi razlik prepoz uspore analiz procje poveza tumači korist primij razumj isprav prikaz poznav prepoz teksto različ pripre matura zadatk zadaci zadatc ispitn ispit ujedi obilje osnovn navede izdvaja određe pojmov pojedi temelj primjer izraču odabra izdvoj prikaz sličn važnos prepozn".split()
    return {
        w[:6]
        for w in re.findall(r"[^\W\d_]{6,}", text.lower())
        if not any(w.startswith(s) for s in skip)
    }


def vanjski():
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


def naredba():
    a = sys.argv[1:]
    opcija = lambda ime, d: a[a.index(ime) + 1] if ime in a else d
    os.chdir(Path(__file__).resolve().parents[1])
    if "--ispiti" in a:
        rows = ispiti(a[0], Path(opcija("--ispiti", "")).resolve(), int(opcija("--od", "2022")))
        with open(f"analiza/{a[0]}/Ispiti-teme.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Ispit", "Pitanje", "Spomenute teme"])
            w.writerows(rows)
        sys.exit()
    if "--cinjenice" in a:
        cinjenice(a[0], opcija("--ref", "origin/main"), Path(opcija("--repo", "../skripte")).resolve())
        sys.exit()
    pokrivenost(a[0], opcija("--ref", "origin/main"), Path(opcija("--repo", "../skripte")).resolve())
    sys.exit()


if __name__ == "__main__":
    naredba() if len(sys.argv) > 1 else vanjski()
