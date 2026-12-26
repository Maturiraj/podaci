"""Neovisna leksička provjera svih redaka, bez zaključka o ostvarenosti."""

from pathlib import Path
import collections, csv, hashlib, json, os, re
from materijali import cache


def read(name):
    return list(csv.reader(open("provjera/" + name + ".csv", encoding="utf-8-sig")))[1:]


def stems(text):
    skip = "pristu učenik primjer navest opisat objasn odredi razlik prepoz uspore analiz procje poveza tumači korist primij razumj isprav prikaz poznav prepoz teksto različ pripre matura zadatk zadaci zadatc ispitn ispit ujedi obilje osnovn navede izdvaja određe pojmov pojedi temelj primjer izraču odabra izdvoj prikaz sličn važnos prepozn".split()
    return {
        w[:6]
        for w in re.findall(r"[^\W\d_]{6,}", text.lower())
        if not any(w.startswith(s) for s in skip)
    }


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
