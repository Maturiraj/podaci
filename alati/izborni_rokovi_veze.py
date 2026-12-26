"""Konzervativni prijedlozi prema tekstu čestice i aktualnim ishodima."""

from collections import Counter
import math
import re

STOP = set("""
ako ali bez biti bilo cega cemu cijeli dopuniti jedan jedne jest kakav kakva kakvo koji
kojeg kojegakojem kojoj koju koje kojejsu koja kome kojoj kako koliko kojegm kojima jer kao
moze mogu mora morao naime nakon njegov njezin njemu njega onda ovoga ovaj ovoj ono onaj
ona otome ove ovih ovim njihov prema pri prije primjer primjeru upravo prikazan prikazuje
prikazu prikazane razliciti sada sljedeci sljedece sljedeca sljedecih sljedecoj sljedecem
svaka svaki svih svoj svoje svoje sto tocna tocan tocno tvrdnja tvrdnje ucenik ucenici
pristupnik odnosi zadatak zadatka zadatku zadatke odgovarajuci odgovor odgovora odgovore
velicina velicine koliko koja koliko pripada pripadaju pri onda osobe osoba osoba osoba
naveden navedeni navedene procijenite izracunajte prepoznaj opisati cirkus ostali
prepoznavati povezati povezuje povezu obrazloziti obrazlaze objasniti objasnjava
opisuje analizirati analizira razlikovati razlikuje usporediti usporeduje primjenjivati
primjenjuje primijeniti primijenite svrha uloga odnos primjena slucaj slucaju obiljezja
osnovni glavni podrucja nacin zadani naznacen sadrzaj oblik stupanj utjecaj vaznost
broj povijest hrvatski hrvatska pokazuje prouci promotri potrebno pomoću temelju
""".split())
ACTION = (
    (
        r"izracun|odred.{0,14}iznos|kolik.{0,24}(?:masa|brzin|nabolj|napon|vrijeme)|pretvor",
        "izračun ili pretvorba",
    ),
    (r"uspored|razlik|razvrst|svrst", "usporedba ili razvrstavanje"),
    (r"objasn|obrazloz|zasto|uzrok|posljedic", "objašnjenje odnosa ili razloga"),
    (
        r"protumac|analiz|zakljuc|graf|dijagram|podac|izvor|na kart",
        "analiza ili tumačenje",
    ),
    (r"primijen|primjen|upotrijeb|nacrt", "primjena pravila ili prikaza"),
    (r"prepozn|nave|imenuj|koj[aeiou]|kakav", "prepoznavanje ili navođenje"),
)


def normalize(text):
    from izborni_rokovi import plain

    return plain(text)


def words(text):
    return [word for word in re.findall(r"[a-z]{4,}", text) if word not in STOP]


def roots(tokens):
    return {token[:5] for token in tokens}


def act(text):
    for pattern, label in ACTION:
        if re.search(pattern, text):
            return label
    return ""


def profile(label):
    tokens = words(normalize(label))
    stems = [word[:5] for word in tokens]
    return set(stems), set(zip(stems, stems[1:])), act(normalize(label))


class Matcher:
    def __init__(self, targets, chapters):
        self.targets = {
            row["ID"]: (row, profile(row["Zahtjev"]))
            for row in targets
            if row["Vrsta"] in {"Kataloška stavka", "Razrada fizike"} and row["Plan"]
        }
        self.chapters = {
            row["Poglavlje"]: (row["Naslov"], profile(row["Naslov"]))
            for row in chapters
        }
        counter = Counter(
            stem for _, (stems, _, _) in self.targets.values() for stem in stems
        )
        self.weights = {
            stem: math.log1p(len(self.targets) / (1 + frequency))
            for stem, frequency in counter.items()
        }

    def score(self, profile, question, complete, kind):
        styles, word_pairs, expected_kind = profile
        actual = styles & question[0]
        if not actual:
            return 0.0, 0, 0
        fallback = styles & (complete - actual)
        phrase = len(word_pairs & question[1])
        factor = (max(2, len(styles))) ** 0.42
        score = (
            sum(self.weights.get(word, 2.5) for word in actual)
            + 0.24 * sum(self.weights.get(word, 2.5) for word in fallback)
            + 2.8 * phrase
        ) / factor
        if kind and kind == expected_kind:
            score += 0.32
        return score, len(actual), phrase

    def choose(self, body):
        pieces = re.split(r"(?m)\s+(?=[A-D][.)](?:\s|$))", body, maxsplit=1)
        stem = normalize(pieces[0])
        if len(stem) < 10:
            return (
                "",
                "",
                "Bez prijedloga",
                "Tekst tražene radnje prekratak je za usporedbu",
            )
        if len(stem) > 1300:
            stem = stem[:650]
        question = profile(stem)
        complete = roots(words(normalize(body[:2400])))
        kind = act(stem)
        outcomes = sorted(
            (
                (self.score(target_profile, question, complete, kind), identifier)
                for identifier, (_, target_profile) in self.targets.items()
            ),
            reverse=True,
        )
        chapters = sorted(
            (
                (self.score(chapter, question, complete, kind), identifier)
                for identifier, (_, chapter) in self.chapters.items()
            ),
            reverse=True,
        )
        (best, hits, phrases), identifier = outcomes[0]
        row = self.targets[identifier][0]
        domains = [chapter.strip() for chapter in row["Plan"].split(",")]
        second = outcomes[1][0][0] if len(outcomes) > 1 else 0
        (chapter_score, chapter_hits, chapter_phrases), chapter_id = chapters[0]

        if (
            hits >= 2
            and (phrases or hits >= 3)
            and best >= 3.2
            and best - second >= 0.55
        ):
            chapter = (
                chapter_id
                if chapter_id in domains
                else domains[0] if len(domains) == 1 else ""
            )
            note = (
                f"{hits} tematska pojma i {phrases} podudarna para pojmova u upitu; "
                + (kind or "traženu radnju treba potvrditi")
            )
            return identifier, chapter, "Strojni prijedlog ishoda", note

        topic_second = chapters[1][0][0] if len(chapters) > 1 else 0
        if (
            chapter_hits >= 2
            and (chapter_phrases or chapter_hits >= 3)
            and chapter_score >= 3.0
            and chapter_score - topic_second >= 0.55
        ):
            return (
                "",
                chapter_id,
                "Strojni prijedlog poglavlja",
                f"Tematska podudarnost s poglavljem: {chapter_hits} pojma u upitu",
            )
        return (
            "",
            "",
            "Bez prijedloga",
            "Tekst ne daje dovoljno razlikovan tematski signal za pojedinačni ishod ili poglavlje",
        )
