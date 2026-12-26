"""Usporedba pretraživog teksta s temama svih poglavlja biologije i logike."""

import json, csv, hashlib, re
from materijali import cache, Path

plans = {p["id"]: p["a"] for p in json.load(open("podaci/plan.json"))}
urls = [l.split("|")[1] for l in Path("provjera/izbor.txt").read_text().splitlines()]
roots = {
    "BIO": "organizacij biomolekul membran prokariot sistematik enzim ATP fotosintez krv probav disanj izlučiv imunos živčan hormon mišić DNA mitoz razmnož križanj mutacij evolucij populacij hranidben bioraznolik hipotez grafikon -",
    "LOG": "sud atomarn konjunkc implikac vezni kvantifik opseg odnos definicij hipotez indukc istinosn tautolog ekvivalen valjan silogiz dokaz premis argument pogrešk -",
}
with open("provjera/Tragovi-skripti.csv", "w", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "Poglavlje",
            "Naslov",
            "Izvor",
            "Traženi početak riječi",
            "Broj stranica ili blokova",
            "Prvih 5 mjesta",
            "Jedinica",
            "URL",
        ]
    )
    for k, i, label in [
        ("BIO", 1, "Galić i Kučanda"),
        ("BIO", 3, "Pomak"),
        ("LOG", 27, "Ćirić"),
    ]:
        u = urls[i - 1]
        p = cache / hashlib.sha256(u.encode()).hexdigest()
        if k == "BIO":
            texts = json.loads(p.with_suffix(".pages").read_text())
        else:
            t = p.with_suffix(".txt").read_text()
            texts = [t[j : j + 2000] for j in range(0, len(t), 2000)]
        for c, root in zip(plans[k], roots[k].split(), strict=True):
            pages = [
                n
                for n, t in enumerate(texts, 1)
                if root != "-" and re.search(r"\b" + root, t, re.I)
            ]
            w.writerow(
                [
                    c["i"],
                    c["t"],
                    label,
                    root,
                    len(pages) if root != "-" else "bez upita",
                    ", ".join(map(str, pages[:5])),
                    "PDF" if k == "BIO" else "blok od 2000 znakova",
                    u,
                ]
            )
