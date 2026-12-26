"""Drugi prolaz po redu za pregled HRV-a, lokalno i bez izvoza ispitnog teksta."""

import argparse
import csv
import hashlib
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import fitz
from predmet_hrv import extract, lit

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "analiza" / "HRV"
OUTPUT = FOLDER / "pregled"
ARCHIVE = ROOT.parent / "izvori-skripti" / "objekti"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(name, fields, rows):
    with (OUTPUT / name).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)


def pdf_pages(objects, digest):
    raw = (objects / digest[:2] / digest).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("SHA256 dokumenta ne odgovara indeksu")
    with fitz.open(stream=raw, filetype="pdf") as document:
        return [page.get_text() for page in document]


def normalize(text):
    return " ".join(
        unicodedata.normalize("NFC", text).replace("\u00ad", "").lower().split()
    )


def question_stem(body):
    return re.split(r"\sA[.)]\s", body, maxsplit=1)[0].strip()


def match(pattern, text):
    return re.search(pattern, text) is not None


def result(page, number, plan, evidence):
    return f"HRV-{page:02}-{number:03}", f"H{plan:02}", evidence


def is_language_section(year, number):
    if year >= 2023:
        return number >= 43
    if year >= 2015:
        return number >= 56
    if year >= 2013:
        return number >= 48
    return year == 2012 and number >= 53


def is_reading_section(year, number):
    return number <= {2012: 40, 2013: 35, 2014: 35, 2015: 35, 2016: 35, 2022: 21}.get(
        year, 20 if year >= 2023 else 30 if year >= 2017 else 42
    )


LANGUAGE_TOPICS = (
    (
        26,
        r"pravopisn.{0,7} znak|interpunk|zarez|točk[aeiou] sa zarezom|navodnic|spojnic|\bcrtic",
    ),
    (
        25,
        r"točno napisan|ispravno napisan|pravilno napisan|pravopis|pisanje|pogrešno napisan|početn.{0,8} slov|velik.{0,7} slov|sastavljen.{0,10}rastavljen",
    ),
    (
        19,
        r"glasovn.{0,10} promjen|naglas|suglasni|samoglas|epentet|palataliz|sibilariz|jotacij|nepostojan[oa] a\b|fonem|slogotvor|otvornik|zatvornik|jednačenj",
    ),
    (24, r"čakav|kajkav|štokav|narječ|dijalekt"),
    (
        23,
        r"glagolj|bašćansk|inkunabul|bečki književni|ljudevit gaj|prv.{0,8}hrvatsk.{0,6}(?:rječnik|gramatik)|povijest.{0,9}jezik|ilirsk.{0,5}pokret",
    ),
    (
        21,
        r"sintag|sintak|subjekt|predikat|objekt|atribut|apozic|(?:služb[a-z]*|red riječi) u rečenic|rečeničn.{0,7}član|surečen|(?:ne)?zavisnoslož|(?:ne)?zavisno slož|sročnost|priložn.{0,6}oznak|tekstn.{0,7}(?:vez|povez)|konektor",
    ),
    (
        22,
        r"leks|frazem|frazeolog|značenj|bliskozna|sinonim|antonim|homonim|hiperonim|posuđenic|arhaiz|tuđic|pleonaz|toponim|etnik|ktetik|termin|žargon|regionaliz|stilski obilježen",
    ),
    (
        20,
        r"morfem|tvorb|tvoren|prefiks|sufiks|korijen|izvedenic|umanjenic|uvećanic|glagol|aorist|perfekt|futur|prezent|infinitiv|kondicional|imperativ|particip|prijedlog|veznik|prilog|usklik|čestic|nepromjenj|imenic|pridjev|zamjenic|padež|množin|jednin|sklonid|sklanj|dativ|genitiv|instrumental|akuzativ|lokativ|nominativ|vokativ|superlativ|komparativ|vrst.{0,7}riječi",
    ),
)
LANGUAGE_LABEL = {
    19: "glasovi, glasovne promjene ili naglasak",
    20: "oblik, vrsta ili tvorba riječi",
    21: "rečenični ustroj ili tekstne veze",
    22: "leksički odnos, izraz ili značenje",
    23: "povijest jezika i pisma",
    24: "narječje",
    25: "pravopisni zapis",
    26: "rečenični znak",
}


def language_rule(stem, body, number):
    subject = normalize(stem)
    scope = "u pitanju"
    targets = [plan for plan, pattern in LANGUAGE_TOPICS if match(pattern, subject)]
    if not targets and number.startswith("58."):
        # Čestice 58 navode alternative. Za odluku se traži zajednički jasan signal.
        subject = normalize(body)
        targets = [plan for plan, pattern in LANGUAGE_TOPICS if match(pattern, subject)]
        scope = "u ponuđenim rješenjima čestice primjene"
    if not targets:
        return None
    if 26 in targets:
        plan = 26
    elif 25 in targets:
        plan = 25
    elif 21 in targets and match(
        r"služb|rečeničn.{0,7}član|surečen|sintag|povez|konektor", subject
    ):
        plan = 21
    elif len(targets) == 1:
        plan = targets[0]
    else:
        return None
    if plan == 23:
        return result(19, 8, plan, "Povijesnojezični pojam " + scope)
    if match(r"pogrešn|netočn|nepraviln|u suprotnosti|odstup", subject):
        number = 5
        action = "Izdvajanje odstupanja"
    elif plan in {25, 26} or match(
        r"praviln|točno upotrijeb|točan oblik|primjen|uporaba", subject
    ):
        number = 1
        action = "Primjena jezičnog pravila"
    elif plan == 22 and match(
        r"što znači|koje je značenje|što se podrazumijeva|što izražava", subject
    ):
        number = 7
        action = "Tumačenje značenja"
    elif match(
        r"koj[aieou] se.{0,75}(?:glasovn.{0,10} promjen|pravilo).{0,30}(?:provel|događ|primjen)|koje su.{0,30}promjene",
        subject,
    ):
        number = 3
        action = "Razvrstavanje prema jezičnom pravilu"
    elif (
        match(r"\bkoj[iaeu]|\bkak[av]|\bšto je|\bkoliko", subject)
        and scope == "u pitanju"
    ):
        number = 2
        action = "Prepoznavanje jezične kategorije"
    else:
        return None
    return result(19, number, plan, f"{action}: {LANGUAGE_LABEL[plan]} {scope}")


VERSE = r"vrst[aeiou].{0,10}stih|vrst[aeiou].{0,10}rim|vrst[aeiou].{0,10}strof|stihom je|versifik|strofa se|broj slog|osmerac|dvanaester|jedanaester|heksamet|bugaršti|tercin|katren"
FIGURE = r"stilsk.{0,12}figur|metafor|metonim|personifik|epitet|eufemiz|sinestezij|oksimoron|hiperbol|anafor|epifor|aliteracij|asonanc|alegorij|antitez|ironij|onomatopej|\btrop"
THEORY = r"književn.{0,8}(?:vrst|rod)|epika|lirsk.{0,5}pjesm|kompozicij|pripovjed|dramsk|tragedi|novel[aeu]|komedij|dijalog|monolog|karakterizacij|didaskal"
READING_CUES = r"polazn|ulomk|(?:ov[ao]j|naveden.{0,7}) tekst|stihov|odlomk|replik|podcrt|pjesm[ie] u|u pjesm"
LIT_IDENTIFICATION = r"(?:tko je|koj[ieaou] je|koj[aeiou]m|koj[aeiou] su).{0,30}(?:autor|napisa|pisac|djela pripada)|iz koj[aeou]ga je djela|tko je napisao|koj[aeiou]m djelu pripada"
LIT_CONTEXT = r"književn.{0,13}razdoblj|književn.{0,13}prav|stilsk.{0,10}razdoblj|pripad.{0,32}razdoblj|razdoblj.{0,20}pripad"


def literary_rule(stem, reading):
    tied_to_text = match(READING_CUES, stem)
    if (
        match(r"\b(?:utječe|pridonosi|postignut|učinak|uloga|funkcija)\b", stem)
        and match(
            r"pripovjed|kompozic|stil|dijalog|monolog|ponavlj|prizor|strukt|lik|ton|ugođaj",
            stem,
        )
        and reading
    ):
        if match(r"strukt|kompozic|raspored", stem):
            return result(16, 3, 32, "Procjena učinka organizacije književnog ulomka")
        return result(16, 1, 32, "Učinak književnog postupka u ulomku")
    if match(VERSE, stem) and (match(r"koj[aeiou]|koliko|kakav", stem)):
        number = (
            2
            if match(r"što je|naziv za|kako se naziva", stem) and not tied_to_text
            else 4
        )
        return result(18, number, 18, "Prepoznavanje stiha, strofe ili rime")
    if (
        match(FIGURE, stem)
        and match(r"koj[aeiou]|što je|kako se naziva", stem)
        and not match(r"zašto|znač|smisao|učin|uloga|funkcij|poruk|tumač", stem)
    ):
        number = (
            2
            if match(r"što je|koj[aie] je definicij", stem) and not tied_to_text
            else 4
        )
        return result(18, number, 17, "Imenovanje ili razlikovanje stilske figure")
    titles = [
        (plan, name) for plan, _apps, name, pattern in lit if match(pattern, stem)
    ]
    chapter = titles[0][0] if titles else 32
    if match(LIT_IDENTIFICATION, stem):
        if tied_to_text:
            if match(
                r"iz koj[aeou]ga je djela|koj[aeiou]m djelu pripada|(?:ulomak|stihovi).{0,20}(?:napisa|pripada)",
                stem,
            ):
                return result(
                    18,
                    5,
                    chapter,
                    "Identifikacija autora ili djela iz navedenog primjera",
                )
            return None
        if not match(r"pripovjed|autorov|na početku|u kojoj|na završetku", stem):
            return result(18, 1, chapter, "Književni podatak o autoru i djelu")
    if match(LIT_CONTEXT, stem):
        if tied_to_text and reading:
            return result(
                16, 2, 32, "Zaključivanje o razdoblju na temelju književnog ulomka"
            )
        return result(18, 3, chapter, "Razvrstavanje po književnopovijesnom razdoblju")
    if (
        match(THEORY, stem)
        and match(
            r"(?:koj.{0,45}(?:vrst[a-z]*|rod[a-z]*)|kako se naziva|\bšto je\b)", stem
        )
        and not match(r"zašto|znač|smisao|učin|uloga|funkcij|poruk|tumač", stem)
    ):
        return result(
            18,
            4 if tied_to_text else 2,
            chapter,
            "Razvrstavanje književnog primjera ili pojma",
        )
    if not reading:
        return None
    if match(r"(?:koj[aieou] je|odredi).{0,20}\btem[aeu]\b", stem):
        return result(15, 4, 32, "Određivanje teme književnog teksta")
    if match(
        r"(?:osnovn[aeu]|glavn[aeu]).{0,12}(?:mis[al]|idej[aeu])|koj[aou] je.{0,12}poruka",
        stem,
    ):
        return result(15, 5, 32, "Određivanje osnovne misli književnog teksta")
    if match(r"na koga se odnosi|na što se odnosi|na što upućuje.{0,25}zamjenic", stem):
        return result(15, 10, 32, "Utvrđivanje upućivačkog odnosa")
    if match(r"preneseno značenj|prenesen.{0,10}smisl", stem):
        return result(15, 8, 32, "Tumačenje prenesenog značenja")
    if match(r"što znači.{0,30}(?:riječ|izraz)|značenje.{0,12}(?:riječ|izraz)", stem):
        return result(15, 7, 32, "Tumačenje riječi ili izraza u ulomku")
    if match(
        r"parafraz|što.{0,45}(?:želi reći|podrazumijeva pod|misli kad)|kako treba razumjeti|kako se može protumačiti",
        stem,
    ):
        return result(15, 9, 32, "Tumačenje ili preoblikovanje kraćeg iskaza")
    if match(
        r"(?:uloga|značenje|funkcija).{0,26}(?:motiva|pojedinost)|što.{0,25}simbolizira",
        stem,
    ):
        return result(15, 6, 32, "Procjena uloge motiva ili pojedinosti")
    if match(
        r"kako je.{0,35}prikazan|kako se.{0,35}osjeć|koj[aieu].{0,30}osobin|kak.{0,20}je odnos|koj[aou].{0,18}ugođaj|koj[aou].{0,18}raspoloženj",
        stem,
    ):
        return result(16, 1, 32, "Zaključivanje o liku, odnosu ili ugođaju iz ulomka")
    if match(r"izravno.{0,15}naved", stem) and match(r"uzrok|razlog|posljedic", stem):
        return result(15, 3, 32, "Izdvajanje izrijekom navedenog uzroka ili posljedice")
    if match(r"izravno.{0,15}naved|izričito.{0,15}naved", stem):
        return result(15, 1, 32, "Izdvajanje izravno navedenog podatka")
    return None


def nonfiction_rule(stem):
    rules = (
        (20, r"vjerodostojn|pouzdanost izvora", "Procjena vjerodostojnosti izvora"),
        (
            12,
            r"u (?:tablici|grafikonu|grafičk.{0,10} prikazu)|iz (?:tablice|grafikona)|(?:tablica|grafikon) prikazuje",
            "Tumačenje podatka iz tablice ili grafikona",
        ),
        (
            14,
            r"koj.{0,25}je činjenic|činjenic.{0,20}stav|izdvaja činjenic",
            "Razlikovanje činjenice i stava",
        ),
        (
            15,
            r"čime.{0,30}potkrijep|koj.{0,25}potkrijep|činjenic.{0,20}podupire",
            "Prepoznavanje dokaza kojim autor podupire tvrdnju",
        ),
        (
            13,
            r"stav.{0,15}autor|autorov.{0,10}stav|mišljenj.{0,18}autor|autorov.{0,10}mišljenj",
            "Utvrđivanje autorova stava",
        ),
        (
            5,
            r"koj.{0,13}(?:svrha|namjena)|s kojom.{0,8}(?:svrhom|namjerom)|koj.{0,20}namjera",
            "Utvrđivanje namjene neknjiževnog teksta",
        ),
        (
            6,
            r"koj.{0,14}tema|o čemu.{0,12}(?:tekst|govori)",
            "Utvrđivanje teme neknjiževnog teksta",
        ),
        (
            8,
            r"(?:osnovn[aeu]|glavn[aeu]).{0,12}(?:mis[al]|idej[aeu])",
            "Utvrđivanje osnovne ideje teksta",
        ),
        (
            11,
            r"na koga se odnosi|na što se odnosi|na što upućuje.{0,28}zamjenic",
            "Određivanje upućivačkog odnosa u tekstu",
        ),
        (
            10,
            r"što znači.{0,38}(?:riječ|izraz)|značenje.{0,18}(?:riječ|izraz)",
            "Tumačenje riječi ili izraza u tekstu",
        ),
        (
            9,
            r"parafraz|kako se može protumačiti|što.{0,35}želi reći",
            "Parafraziranje ili tumačenje iskaza",
        ),
        (
            16,
            r"koj.{0,30}učinak.{0,25}(?:stil|postup)|zašto.{0,42}(?:navod|pitanje|primjer|izraz)|stil.{0,25}(?:pridonosi|postiže)",
            "Zaključivanje o učinku stilskog postupka",
        ),
        (
            17,
            r"kako.{0,32}(?:raspored|struktura|ustroj).{0,20}(?:pridonosi|postiže)|zašto.{0,35}odlomk",
            "Zaključivanje o ulozi organizacije teksta",
        ),
        (
            4,
            r"s čim.{0,40}uspoređ|koj[aieou].{0,30}usporedba",
            "Izdvajanje usporedbe iz teksta",
        ),
        (
            3,
            r"izravno.{0,15}naved.{0,20}(?:uzrok|razlog|posljedic)",
            "Izdvajanje izravno navedenog uzroka ili posljedice",
        ),
        (
            7,
            r"što bi se.{0,40}dogodilo|koj[aoue].{0,30}bi.{0,30}posljedic",
            "Izvođenje neizravne posljedice",
        ),
        (
            1,
            r"izravno.{0,15}naved|izričito.{0,15}naved|prema podatcima (?:iz|u) tekst",
            "Izdvajanje izravno navedenog podatka",
        ),
    )
    for number, pattern, evidence in rules:
        if match(pattern, stem):
            return result(17, number, 31, evidence)
    return None


def classify_stem(source, body):
    year = int(source["Ispit"][:4])
    number = int(source["Broj"].split(".")[0])
    stem = normalize(question_stem(body))
    if (year >= 2023 and 21 <= number <= 30) or (year == 2022 and 22 <= number <= 30):
        return nonfiction_rule(stem)
    if is_language_section(year, number):
        return language_rule(stem, body, source["Broj"])
    # U starijim knjižicama raspored i žanr polaznog teksta nisu uvijek jednoznačni.
    if match(
        r"hrvatsk.{0,15}(?:standardn.{0,7}jezik|pravopis)|koja je glasovna promjena|koj.{0,20}rečenični član",
        stem,
    ):
        return language_rule(stem, body, source["Broj"])
    reading = is_reading_section(year, number)
    known_literary = year >= 2023 or match(
        r"\b(?:u|iz) (?:pjesm|roman|novel|pripovijet|dram|komedij|odlomku romana)|lirsk|stih|prizor|pripovjed",
        stem,
    )
    return literary_rule(stem, reading and known_literary)


def writing_rule(source, pages, page):
    essay = source["Tip"] == "Esej"
    # Alternativne teme dijele PDF, pa se vežu samo na vlastitu stranicu i prvu sljedeću.
    segment = normalize(" ".join(pages[page - 1 : page + 1]))
    marker = "esej" if essay else "sažet"
    if marker not in segment:
        return None
    if essay and not match(
        r"smjernic|polazn|uput[aeiou]|interpret|rasprav|ulom|riječi|zadat", segment
    ):
        return None
    if not essay and not match(
        r"polazn|sažmi|sažmite|svojim riječima|smjernic|zadat", segment
    ):
        return None
    return (
        "",
        "H27" if essay else "H28",
        f"U knjižici potvrđen {'esejski zadatak' if essay else 'zadatak sažimanja'}; pojedinačni kriteriji aktualne rubrike nisu izjednačeni s povijesnim kriterijima.",
    )


def review(objects):
    queue = read_csv(FOLDER / "Za-pregled.csv")
    sources = {row["ID"]: row for row in read_csv(FOLDER / "Pitanja.csv")}
    outcomes = {row["Ishod"] for row in read_csv(FOLDER / "Ishodi.csv")}
    plans = {row["Poglavlje"] for row in read_csv(FOLDER / "Plan.csv")}
    if len({row["ID"] for row in queue}) != len(queue):
        raise ValueError("ID u redu za pregled nije jedinstven")
    pages_cache = {}
    extraction_cache = {}
    summaries = Counter()
    groups = defaultdict(list)

    for pending in queue:
        identifier = pending["ID"]
        source = sources[identifier]
        digest = pending["SHA256"]
        page = int(pending["PDF stranica"])
        if digest != source["SHA256"] or page != int(source["PDF stranica"]):
            raise ValueError(f"Nesklad ulazne evidencije za {identifier}")
        kind = source["Tip"]
        new_outcome = new_plan = item_digest = ""
        status = "Potrebna recenzija"
        evidence = ""
        pages = pages_cache.get(digest)
        if pages is None:
            try:
                pages = pdf_pages(objects, digest)
            except (OSError, ValueError, RuntimeError) as error:
                pages = type(error).__name__
            pages_cache[digest] = pages

        if isinstance(pages, str):
            evidence = f"Lokalni PDF nije potvrđen ({pages})"
        elif not 1 <= page <= len(pages):
            evidence = "Stranica nije u granicama PDF-a"
        elif kind in {"Esej", "Sažetak"}:
            writing = writing_rule(source, pages, page)
            if writing:
                new_outcome, new_plan, evidence = writing
                status = "Okvir vježbe"
            else:
                evidence = "Dostupan je PDF, ali sadržaj na označenim stranicama ne potvrđuje vrstu pisanja"
        else:
            cache_key = source["Ispit"], digest
            if cache_key not in extraction_cache:
                try:
                    extraction_cache[cache_key] = {
                        number: (pdf_page, pdf_kind, body)
                        for number, pdf_page, pdf_kind, body in extract(
                            source["Ispit"], pages
                        )
                    }
                except (AssertionError, KeyError, ValueError):
                    extraction_cache[cache_key] = {}
            candidate = extraction_cache[cache_key].get(source["Broj"])
            if (
                not candidate
                or candidate[:2] != (page, kind)
                or not candidate[2].strip()
            ):
                evidence = "Izdvajanje nije pouzdano povezalo česticu sa stranicom i vrstom iz evidencije"
            else:
                body = candidate[2]
                item_digest = hashlib.sha256(body.encode()).hexdigest()
                mapped = classify_stem(source, body)
                year = int(source["Ispit"][:4])
                number = int(source["Broj"].split(".")[0])
                tied_to_text = match(READING_CUES, normalize(question_stem(body)))
                if mapped:
                    new_outcome, new_plan, evidence = mapped
                    status = (
                        "Potvrđen obrazac"
                        if (new_outcome, new_plan)
                        == (pending["Ishodi"], pending["Plan"])
                        else "Ispravak prema obrascu"
                    )
                elif tied_to_text and year >= 2023 and 1 <= number <= 30:
                    new_plan = "H32" if number <= 20 else "H31"
                    status = "Potvrđena samo domena"
                    evidence = "Sadržaj upućuje na polazni tekst; mjesto u modernoj knjižici potvrđuje vrstu čitanja"
                else:
                    evidence = "Čestica izdvojena; tražena radnja ili njezin neposredni kontekst ne daju dovoljno siguran ishod"

        if (new_outcome and new_outcome not in outcomes) or (
            new_plan and new_plan not in plans
        ):
            raise ValueError(
                f"Nepoznata dodjela za {identifier}: {new_outcome}, {new_plan}"
            )
        summaries[status] += 1
        groups[(status, new_outcome, new_plan, evidence)].append(identifier)
        yield (
            identifier,
            digest,
            page,
            kind,
            pending["Status"],
            pending["Ishodi"],
            pending["Plan"],
            new_outcome,
            new_plan,
            status,
            evidence,
            pending["URL"],
            item_digest,
        )
    yield summaries, groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--objekti", type=Path, default=ARCHIVE, help="Direktorij sa SHA256 objektima"
    )
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    records = list(review(args.objekti))
    summaries, groups = records.pop()
    headers = [
        "ID",
        "SHA256",
        "PDF stranica",
        "Tip",
        "Prvotni status",
        "Prvotni ishod",
        "Prvotni plan",
        "Predloženi ishod",
        "Predloženi plan",
        "Status pregleda",
        "Dokaz",
        "Izvor",
        "SHA256 izdvojene čestice",
    ]
    write_csv("Veze-pregleda.csv", headers, records)
    write_csv(
        "Skupine.csv",
        [
            "Status pregleda",
            "Predloženi ishod",
            "Predloženi plan",
            "Dokaz",
            "Broj",
            "Primjeri ID",
        ],
        [(*key, len(ids), " | ".join(ids[:3])) for key, ids in sorted(groups.items())],
    )
    write_csv(
        "Za-rucni-pregled.csv",
        headers,
        (
            row
            for row in records
            if row[9] in {"Potrebna recenzija", "Potvrđena samo domena"}
        ),
    )
    print(
        f"Ukupno {len(records)}; "
        + "; ".join(f"{key}: {value}" for key, value in summaries.items())
    )


if __name__ == "__main__":
    main()
