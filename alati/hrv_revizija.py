"""Pretvaranje uredničkih oznaka u veze. Nikad ne mijenja tuđe odluke."""

from analiza import read, write, root, pdftext
from predmet_hrv import extract, load, lit
from hashlib import sha256
import re

folder = root / "HRV"
reviewer = "Codex · pregled zahtjeva 1"
topics = {}


def group(page, ch, apps, items):
    for code, (n, label) in items.items():
        topics[code] = (f"HRV-{page}-{n:03}", f"H{ch:02}", apps, label)


group(
    15,
    32,
    "",
    {
        "1": (1, "Izdvojiti podatak o događaju, osobi ili okolnosti"),
        "3": (3, "Odrediti povod ili posljedicu radnje"),
        "4": (4, "Odrediti o čemu tekst govori"),
        "5": (5, "Odrediti glavnu misao ili poantu"),
        "6": (6, "Objasniti ulogu detalja ili osjetilne slike"),
        "7": (7, "Protumačiti izraz u kontekstu ulomka"),
        "8": (8, "Odrediti preneseni smisao izraza"),
        "9": (9, "Preoblikovati smisao iskaza ili stihova"),
        "X": (10, "Povezati izraz s onim na što upućuje"),
        "Y": (11, "Prepoznati organizaciju dijelova teksta"),
    },
)
group(
    16,
    32,
    "",
    {
        "L": (1, "Zaključiti o liku, glasu ili postupku na temelju ulomka"),
        "R": (2, "Povezati stilsko obilježje ulomka s razdobljem"),
        "Z": (3, "Objasniti učinak dijela teksta na cjelinu"),
    },
)
group(
    17,
    31,
    "",
    {
        "i": (1, "Izdvojiti podatak iz neknjiževnog izvora"),
        "u": (2, "Pronaći informaciju koja usmjerava odluku"),
        "j": (3, "Pronaći uzročno-posljedičnu vezu"),
        "q": (4, "Izdvojiti usporedbu iz teksta"),
        "w": (5, "Prepoznati komunikacijsku namjeru"),
        "k": (7, "Izvesti posljedicu pretpostavljenog postupka"),
        "t": (8, "Izdvojiti središnju tezu"),
        "s": (9, "Preoblikovati autorovo objašnjenje"),
        "r": (11, "Utvrditi na što upućuje izraz u tekstu"),
        "a": (13, "Utvrditi autorovo stajalište"),
        "d": (15, "Pronaći primjer kojim autor podupire tvrdnju"),
    },
)
group(
    18,
    32,
    "",
    {
        "A": (1, "Prisjetiti se podatka o djelu ili književniku"),
        "B": (2, "Razlikovati književnoteorijske pojmove"),
        "C": (3, "Povezati pisca ili obilježje s razdobljem"),
        "D": (4, "Prepoznati književni postupak ili vrstu na primjeru"),
        "E": (5, "Prepoznati izvor citata ili autora prema primjeru"),
        "K": (1, "Povezati lik s djelom, postupkom ili replikom"),
        "Q": (1, "Povezati autora s naslovom ili tekstom"),
        "W": (5, "Odrediti djelo iz kojega je ulomak"),
    },
)
group(18, 17, "17|18", {"F": (4, "Izdvojiti stilsku figuru u konkretnom primjeru")})
group(18, 18, "", {"V": (2, "Odrediti stih, ritam ili vrstu strofe")})
group(19, 23, "", {"h": (8, "Prepoznati jezičnopovijesni izvor, pismo ili osobu")})
group(
    19,
    20,
    "20|21",
    {
        "m": (2, "Razlikovati oblike i vrste riječi"),
        "Gn": (1, "Primijeniti pravilo sklonidbe"),
        "Gg": (2, "Izdvojiti nepromjenjive riječi"),
        "Gm": (3, "Razvrstati oblike prema rodu, broju ili osnovnom obliku"),
        "Om": (1, "Odabrati padežni oblik u datumu"),
    },
)
group(
    19,
    21,
    "22|23",
    {
        "Gb": (2, "Prepoznati područje sintakse"),
        "n": (5, "Utvrditi vrstu jezičnog odstupanja u stihu ili rečenici"),
    },
)
group(
    19,
    22,
    "24",
    {
        "f": (7, "Odrediti bliskoznačnicu"),
        "Gl": (2, "Razvrstati lekseme prema imenu, odnosu, podrijetlu ili uporabi"),
        "Ge": (6, "Odabrati izraz za smjer kretanja"),
        "Ga": (1, "Odrediti odgovarajući etnik"),
        "Gf": (7, "Prepoznati značenje frazema"),
        "Gt": (1, "Tvoriti umanjenicu"),
        "Gy": (5, "Izdvojiti pogrešan spojnik"),
        "Oe": (6, "Razlikovati značenja prema kontekstu"),
        "b": (4, "Usporediti dva primjera i izvesti zajedničko pravilo"),
        "style": (2, "Prepoznati funkcionalni stil iz jezičnog obilježja"),
    },
)
group(
    19,
    19,
    "19",
    {
        "Gv": (3, "Razvrstati prema naglasku, glasovnom sastavu ili slogovima"),
        "Gx": (5, "Izdvojiti pogrešan naglasak"),
    },
)
group(19, 26, "25|26", {"z": (1, "Odrediti uporabu rečeničnog znaka")})
group(
    19,
    25,
    "25|26",
    {
        c: (1, t)
        for c, t in {
            "Ou": "Razlikovati veliko i malo početno slovo",
            "Op": "Odabrati zapis broja, kratice ili znaka",
            "Os": "Odabrati sastavljeno, rastavljeno ili polusloženičko pisanje",
            "On": "Primijeniti pravilo zapisa riječi ili imena",
            "Oj": "Odabrati pravilan zapis refleksa jata",
            "Oc": "Razlikovati č i ć ili dž i đ u pisanju",
            "Og": "Zabilježiti glasovnu promjenu",
            "o": "Odrediti pravilno napisan naziv",
        }.items()
    },
)
group(
    17,
    31,
    "",
    {
        "meaning": (10, "Protumačiti izraz u autorovu opisu pisaca"),
        "purpose": (16, "Objasniti učinak primjera u izlaganju"),
    },
)
topics["GF"] = topics["F"]
topics["Gh"] = topics["h"]
group(
    19,
    19,
    "19",
    {"b": (4, "Usporediti primjere i zaključiti o zajedničkoj glasovnoj promjeni")},
)


def decision(c, b):
    stem = re.split(r"\s[Aa]\.\s|\?", b)[0].lower()
    if c == "Gb" and "stil" in stem:
        c = "style"
    if c == "P":
        rule, example = b.split(". ", 1)
        stem = example.lower()
        if "stihov" in rule:
            c = "E"
        elif re.search("razdoblj|smjerov", rule):
            c = "C"
        elif "obilježja" in rule:
            c = "B"
        elif re.search("vrst|rodom", rule):
            c = "D"
        elif "slug" in rule:
            c = "K"
            stem = "dundo"
        elif "lik " in rule:
            c = "K"
        else:
            c = "Q"
    out, ch, app, label = topics[c]
    if c in "ACKQWE":
        for n, a, title, pat in lit:
            if re.search(pat, stem):
                ch = f"H{n:02}"
                app = a
                label += " · " + title
                break
    if c == "Gl":
        if re.search("etnik|oronim|imen|patronim|ekonim|etnonim|ktetik|egzonim", stem):
            label = "Razvrstati imena i izvedenice"
        elif "odnos" in stem:
            label = "Odrediti značenjski odnos leksema"
        else:
            label = "Odrediti podrijetlo ili uporabni sloj leksema"
    if c == "Gv":
        label = (
            "Odrediti mjesto naglaska"
            if "nagla" in stem
            else "Razlikovati slogove i foneme"
        )
    return [label, out, ch, app]


def generate():
    choices = {k: spec for k, *spec in read(folder / "Odluke.csv")}
    assert len(choices) == 1841
    old = {r[0]: r for r in read(folder / "Revizije.csv")}
    rows = []
    audit = []
    for exam, g in load(folder).items():
        h = g["test"][2]
        pages = pdftext(h)
        for n, p, form, b in extract(exam, pages):
            k = exam + "-" + n
            if k not in choices:
                continue
            digest, c, orig_out, orig_ch = choices[k]
            assert (
                sha256(b.encode()).hexdigest() == digest and b and pages[p - 1].strip()
            ), k
            label, out, ch, app = decision(c, b)
            if c == "P":
                label = "Povezivanje · " + label
            note = {
                "P": "Uputa i pojedini član para",
                "O": "Razlika između dvaju zapisa",
            }.get(c[0], "Tražena radnja i predmet pitanja")
            note += f" na str. {p} · {label.lower()}"
            row = [k, h, label, out, ch, app, note, reviewer]
            if k in old and old[k][-1] != reviewer:
                row = old[k]
            rows.append(row)
            audit.append([k, p, len(b), c, *row[2:6], digest, orig_out, orig_ch])
    assert {r[0] for r in rows} == choices.keys() and len(rows) == 1841
    rows.extend(r for k, r in old.items() if k not in choices)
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
        rows,
    )
    write(
        folder / "Provjera-1841.csv",
        [
            "ID",
            "Stranica",
            "Znakova izdvojeno",
            "Oznaka",
            "Radnja",
            "Ishod",
            "Plan",
            "Aplikacija",
            "SHA256 čestice",
            "Prvotni ishod",
            "Prvotno poglavlje",
        ],
        audit,
    )


if __name__ == "__main__":
    generate()
