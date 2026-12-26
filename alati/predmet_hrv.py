"""Hrvatski jezik, javno objavljene knjižice od 2010. do 2026."""

from pathlib import Path
import re, csv, json, hashlib, subprocess
from collections import defaultdict, Counter


def flat(t):
    return " ".join(t.replace("\xad", "").replace("\x07", "").split())


def load(folder):
    groups = defaultdict(dict)
    for y, role, k, h, n in list(
        csv.reader(open(folder / "Izbor.csv", encoding="utf-8-sig"))
    )[1:]:
        assert role not in groups[y]
        groups[y][role] = (k, n, h)
    assert len(groups) == 66
    return groups


def extract(exam, t):
    yr = int(exam[:4])
    highest = (
        57
        if yr >= 2023
        else (
            80
            if yr >= 2015
            else (
                72
                if yr >= 2012
                else (
                    66
                    if yr == 2011
                    else {
                        "2010-IA": 66,
                        "2010-IB": 67,
                        "2010-IIA": 68,
                        "2010-IIB": 67,
                        "2010-zimskiA": 67,
                        "2010-zimskiB": 64,
                    }[exam]
                )
            )
        )
    )
    omitted = {
        "2020-IIA": [51, 52, 53, 54, 55, 73, 74, 78],
        "2020-IIB": [50, 52, 53, 54, 55, 76, 78, 79],
    }.get(exam, [])
    if omitted:
        assert sum(s.count("ZADATAK IZUZET") for s in t) == len(omitted)
    pairs = (
        [46, 47]
        if yr in (2013, 2014)
        else (
            [51, 52]
            if yr == 2012
            else (
                [66]
                if yr == 2011
                else (
                    (
                        [44, 64]
                        if exam == "2010-zimskiB"
                        else [43] if exam == "2010-IA" else [highest]
                    )
                    if yr == 2010
                    else []
                )
            )
        )
    )
    candidates = defaultdict(list)
    for j, s in enumerate(t, 1):
        if j < 4:
            continue
        if exam == "2023-II" and j == 8:
            s = s.replace("9.\t\nKoje", "9. Koje")
        if exam == "2025-II" and j == 7:
            s = s.replace("2.\t\nKojim", "2. Kojim")
        matches = list(re.finditer(r"(?m)^[ \t]*(\d{1,2})\.[ \t]*(?=[^\s\d])", s))
        for z, m in enumerate(matches):
            no = int(m[1])
            b = s[m.end() : matches[z + 1].start() if z + 1 < len(matches) else None]
            if no in pairs:
                b = s[m.end() :]
                if no + 1 in pairs:
                    b = re.split(r"(?m)^" + str(no + 1) + r"\.", b)[0]
            score = (
                10
                * bool(
                    re.match(r"(?i)ko|što|u |na |tko|kak|koj|kada|čime|zašto|koliko", b)
                )
                + 5 * bool(re.search(r"(?m)^[ \t]*A\.", b))
                + 2 * ("?" in b)
                + int(len(b) > 55)
                + int(b[:1].isupper())
            )
            candidates[no].append((score, j, b))
    for no in range(1, highest + 1):
        if no in omitted:
            j = next(
                j
                for j, s in enumerate(t, 1)
                if "IZUZET" in s and re.search(r"(?m)^" + str(no) + r"\.", s)
            )
            yield str(no), j, "Izuzeto", ""
            continue
        assert candidates[no], (exam, no)
        score, j, b = max(
            candidates[no],
            key=lambda r: (r[0] if not (no < 6 and r[1] > 12) else -1, -r[1]),
        )
        if no in pairs:
            subs = list(re.finditer(r"(?m)^[ \t]*([1-5])\.[ \t]+(?=\S)", b))
            if not subs:
                print("par", exam, no, repr(b[:90]))
            for m in subs:
                yield str(no) + "." + m[1], j, "Povezivanje", flat(
                    b[: subs[0].start()] + " " + b[m.end() :].splitlines()[0]
                )
        else:
            yield str(no), j, "Izbor", flat(b)
    if yr <= 2011:
        for no in range(highest + 1, highest + 11):
            opts = [
                (j, m[1])
                for j, s in enumerate(t, 1)
                for m in re.finditer(
                    r"(?m)^"
                    + str(no)
                    + r"\.[ \t]*\n(A\.[ \t]*\S[^\n]*(?:\n[^\n]+)?\nB\.[^\n]+)",
                    s,
                )
            ]
            assert len(opts) == 1, (exam, no, opts)
            yield str(no), opts[0][0], "Alternativni izbor", flat(opts[0][1])
    if yr >= 2023:
        for no in range(1, 6):
            opts = [
                (j, m[1])
                for j, s in enumerate(t, 1)
                if j >= 20
                for m in re.finditer(
                    r"(?ms)^58\."
                    + str(no)
                    + r"\.\s*(A\..*?)(?=^58\.\d\.|\(1 bod\)|\Z)",
                    s,
                )
            ]
            assert len(opts) == 1, (exam, no, opts)
            yield "58." + str(no), opts[0][0], "Dopunjavanje", flat(opts[0][1])


# Redoslijed unutar jezičnog dijela. Posljednjih pet mjesta čestice su 58. zadatka.
recent = {
    "2023-I": "P P L Z F S S S N M M G T V H P K F K G",
    "2023-II": "P P L L T S S S N T G M T V L F P P L G",
    "2024-I": "P I P T S G G G M S S T L L L G L M K L",
    "2024-II": "P F S S S N I V T M G T L V H K P G M M",
    "2025-I": "P P V M G G S S S T L L L F H L L K L F",
    "2025-II": "P P V T G G M N S S T L L D H L K L L G",
    "2026-I": "P P V G M T S S N T L F L L L L L K K L",
    "2026-II": "P I V M M T S S S S T F L L H M L L F M",
}
codes = {
    "P": ("Pravopis", 25, "25|26", 191),
    "I": ("Interpunkcija", 26, "25|26", 191),
    "L": ("Leksikologija i značenjski odnosi", 22, "24", 192),
    "Z": ("Značenje riječi", 22, "24", 197),
    "F": ("Frazemi", 22, "24", 197),
    "T": ("Tvorba riječi i morfemi", 22, "20|24", 192),
    "V": ("Glasovi, naglasci i promjene", 19, "19", 192),
    "G": ("Glagoli i nepromjenjive riječi", 20, "21", 192),
    "M": ("Sklonidba i vrste riječi", 20, "20", 192),
    "S": ("Sintaksa", 21, "22|23", 192),
    "N": ("Gramatička norma", 21, "22|23", 191),
    "H": ("Povijest jezika i pisma", 23, "", 198),
    "D": ("Narječja", 24, "", 192),
    "K": ("Tekstne poveznice", 21, "23", 191),
}
language = [
    ("I", "zarez|interpunk|rečeničn.{0,5} znakov"),
    (
        "V",
        "glasovn|naglas|suglasni|samoglas|epentet|palataliz|sibilariz|jotacij|nepostojan|fonem|slogotvor|glasov|otvornik|zatvornik|naglask|jednačenj",
    ),
    ("D", "čakav|kajkav|štokav|narječ|dijalektaln"),
    (
        "H",
        "pismenosti|glagolj|pravopisac|inkunabul|bečki književni|ljudevit gaj|prv.{0,8}hrvatsk.{0,6}(?:rječnik|gramatik)|povijest.{0,9}jezik|ilirsk.{0,5}pokret|metod[au]?\\b.{0,9}ćiril|grafij",
    ),
    (
        "T",
        "morfem|tvorb|tvoren|prefiks|sufiks|korijen|osnov.{0,5} (?:riječi|imenice)|slaganjem|izvedenic|nastala od",
    ),
    (
        "P",
        "pravopis|napisan|velik.{0,10}mal.{0,8}slov|pisanj.{0,5}(?:imena|broj)|rastavljen|napisa",
    ),
    ("F", "frazem|frazeolog"),
    (
        "S",
        "sintag|sintak|subjekt|predikat|objekt|atribut|apozic|služb|zavisno|složena|nezavisn|surečen|preoblik|red riječi|osobn.{0,4}rečenic|rečeničn.{0,4} član|priložn.{0,4}oznak|sročnost|upravlja[nj]|pridruživan|rečenic.{0,7}(?:mjesna|uzročna|namjerna|vremenska|pogodbena)",
    ),
    (
        "G",
        "glagol|aorist|perfekt|futur|prezent|infinitiv|kondicional|imperativ|particip|prijedlog|veznik|prilog|usklik|čestic|nepromjenj",
    ),
    (
        "M",
        "imenic|pridjev|zamjenic|padež|množin|jednin|sklonid|sklanj|dativ|genitiv|instrumental|akuzativ|lokativ|nominativ|vokativ|superlativ|komparativ|brojev|vrst.{0,7}riječi",
    ),
    ("Z", "što znači|značenje riječi|znači podcrtan"),
    (
        "L",
        "značenj|leks|arhaiz|rječnik|antonim|sinonim|homonim|posuđen|tuđic|pleonaz|hiperoni|hiponi|nazivlj|bliskozna|istozna|standardn.{0,5}jezik.{0,20}pripada|metonim|eponim|antonim|stil[uoa]|toponim|antroponim|termin|žargon|regionaliz|ustaljen|izraz",
    ),
    ("N", "gramatičk|normom|standardn|praviln|točn.{0,4}upotrijeb"),
]
lit = [
    (29, "12", "Matoš", "matoš|camao|cvijet sa raskršća"),
    (30, "13", "Šimić", "šimić|opomena|preobraženj"),
    (12, "04", "Marulić", "marulić|judit"),
    (13, "06", "Gundulić", "gundulić|dubravk"),
    (14, "08", "Mažuranić", "mažuranić|smail"),
    (15, "10", "Šenoa", "šeno|prijan lovr"),
    (16, "13", "Krleža", "krlež|glembaj|leone"),
    (
        1,
        "01",
        "Antika",
        "antičk|antik[aeui]|vergil|ilijad|odisej|homer|sofok|antigon|katarz|eneid|edip|eshil|biblij|euripid|ovidij",
    ),
    (
        2,
        "02|03",
        "Srednji vijek",
        "srednjovjek|srednji vijek|dante|pakao|bašćan|trubadur|božanstven.{0,3} komedij",
    ),
    (
        3,
        "04|05",
        "Humanizam i renesansa",
        "renesans|humaniz|držić|stanc[au]|dundo|shakes|hamlet|petrarc|boccacc|dekame|hektorović|zoran[ić]|luc[ić]|cervant|don quij|don kih",
    ),
    (
        4,
        "06|07",
        "Barok i klasicizam",
        "barok|klasiciz|klasicist|calder|moli|tartuff|škrtac|život je san|racine|corneille",
    ),
    (5, "07", "Prosvjetiteljstvo", "prosvjetitelj|voltaire|candide|reljković|kačić"),
    (
        6,
        "08|09",
        "Romantizam",
        "romanti|iliriz|preporod|vraz|goethe|werther|puškin|onjegin|byron|preradović|mažurani|poe[au]?\\b",
    ),
    (
        7,
        "10|11",
        "Realizam i naturalizam",
        "realiz|realistič|naturaliz|dostojev|raskolj|zločin i kazn|novak|stipanči|balzac|tolstoj|kovačić|registraturi|goriot|gogolj|kozara[cč]|gjalski|kranjčević|flaubert|turg[ea]n",
    ),
    (
        8,
        "12|13|14",
        "Moderna i avangarda",
        "modern[aeiu]|simboliz|avangard|ekspresion|futuriz|impresion|kafk|preobražaj|begović|baudelaire|vidrić|v o j n o v i ć|vojnović|ujević|joyce|proust|leskovar",
    ),
    (
        9,
        "14|15|16",
        "Egzistencijalizam i apsurd",
        "camus|stranac|meursault|egzistencijal|beckett|godot|ionesco",
    ),
    (
        10,
        "15|16",
        "Suvremena književnost",
        "postmodern|marinković|kiklop|šoljan|suvremen.{0,5}književ|brešan|šen[o]*l|slamnig|selimović|andrić|mihalić|pavličić|ranko",
    ),
]


def classify(exam, no, form, text):
    y = int(exam[:4])
    n = int(no.split(".")[0])
    stem = re.split(r"\s[Aa]\.\s", text)[0].lower()

    def match(s):
        return re.search(s, stem)

    def result(topic, ch, app, idx, reason, level="Prijedlog"):
        p, m = divmod(idx, 10)
        if idx == 160:
            p, m = 15, 10
        return [topic, "HRV-%02d-%03d" % (p, m), "H%02d" % ch, app, level, reason]

    def lang(c, why, level="Prijedlog"):
        topic, ch, app, idx = codes[c]
        if match("pogreš|netoč|nepravil"):
            idx = 195
        elif match("upotrijeb|točn.{0,3}oblik|napisan") and idx == 192:
            idx = 191
        return result(topic, ch, app, idx, why, level)

    if form == "Izuzeto":
        return ["", "", "", "", "Izuzeto", "NCVVO je izuzeo sadržaj."]
    if y >= 2023 and n >= 43:
        pos = n - 43 if n < 58 else 14 + int(no.split(".")[1])
        return lang(
            recent[exam].split()[pos],
            "Pregled jezičnog zadatka i ponuđenih odgovora",
            "Tematski pregled",
        )
    if form == "Alternativni izbor":
        return lang("P", "Izbor oblika u tekstu", "Provjeriti")
    if form == "Povezivanje":
        return result(
            "Povezivanje književnih pojmova, djela i autora",
            32,
            "",
            181 if match("autor|pisci") else 185,
            "Uputa i pojedini par",
            "Provjeriti",
        )
    if y >= 2023 and 21 <= n <= 30:
        choices = {
            "2023-I": [5, 1, 4, 1, 13, 5, 3, 1, 16, 16],
            "2023-II": [5, 1, 3, 1, 13, 16, 16, 13, 17, 9],
            "2024-I": [5, 3, 3, 1, 17, 5, 1, 3, 16, 16],
            "2024-II": [5, 1, 4, 16, 1, 5, 16, 1, 10, 1],
            "2025-I": [5, 17, 1, 1, 1, 17, 16, 1, 1, 1],
            "2025-II": [5, 1, 3, 1, 1, 17, 16, 1, 17, 13],
            "2026-I": [5, 1, 3, 16, 17, 5, 16, 13, 16, 1],
            "2026-II": [5, 3, 2, 1, 16, 5, 1, 1, 17, 17],
        }
        ix = choices[exam][n - 21]
        label = {
            1: "Izdvajanje podatka",
            2: "Dokaz za zaključak",
            3: "Uzrok i posljedica",
            4: "Usporedba",
            5: "Namjena",
            9: "Tumačenje iskaza",
            10: "Značenje izraza",
            13: "Stav autora",
            16: "Stil i učinak",
            17: "Ustroj i vrsta teksta",
        }
        return [
            "Neknjiževni tekst · " + label[ix],
            "HRV-17-%03d" % ix,
            "H31",
            "",
            "Tematski pregled",
            "Pregled radnje u pitanju, provjeriti prema polaznom tekstu",
        ]
    if y == 2022 and 22 <= n <= 30:
        ix = 1
        for pat, v in [
            ("stav|mišljen|autoro", 13),
            ("svrh|namjen", 5),
            ("tema|temu", 6),
            ("zaključ|proizlaz", 7),
            ("osnovn|glavn", 8),
            ("znači|značenj", 10),
            ("odnosi.*riječ|zamjen", 11),
            ("graf|tablic", 12),
            ("činjenic", 14),
            ("potkrijep", 15),
            ("struktur", 17),
        ]:
            if match(pat):
                ix = v
                break
        return [
            "Čitanje neknjiževnog teksta",
            "HRV-17-%03d" % ix,
            "H31",
            "",
            "Prijedlog" if ix != 1 else "Provjeriti",
            "Položaj u knjižici i radnja pitanja",
        ]
    grammar = (
        y >= 2015 and n >= 56 or 2013 <= y <= 2014 and n >= 48 or y == 2012 and n >= 53
    )
    if grammar or y < 2012:
        for c, pat in language:
            if match(pat):
                return lang(c, "Signal u pitanju: " + match(pat)[0][:35])
        if grammar:
            return lang(
                "N", "Granica jezičnog dijela, pregledati primjer", "Provjeriti"
            )
    if match(
        "stilsk.{0,10}(?:figur|sredstv|postup)|metafor|metonim|personifik|usporedb|epitet|eufemiz|sinestezij|oksimoron|hiperbol|elipsa|anafor|epifor|aliteracij|asonanc|inverzij|retoričk|alegorij|antitez|ironij|simbolom|onomatopej|trop[aui]"
    ):
        return result("Stilske figure", 17, "17|18", 182, "Pojam u pitanju")
    if match(
        "vrst.{0,8}stiha|stihom|\\brim[aeu]\\b|versifik|strofa se|broj slog|osmerac|dvanaester|jedanaester|heksamet|sonet|bugaršti"
    ):
        return result("Stih, rima i strofa", 18, "", 182, "Versifikacija")
    reading = n <= (
        {2012: 40, 2013: 35, 2014: 35, 2015: 35, 2016: 35, 2022: 21}.get(
            y, 20 if y >= 2023 else 30 if y >= 2017 else 42
        )
    )
    if not reading or match(
        "razdoblj|poetik|autor|djela u cjelini|pisac|književn.{0,6}prav"
    ):
        for ch, app, title, pat in lit:
            if match(pat):
                return result(
                    title,
                    ch,
                    app,
                    183 if match("razdoblj|obiljež|pravac|poetik") else 181,
                    "Prepoznata odrednica u pitanju",
                )
    if match(
        "književn.{0,8}(?:vrst|rod)|epika|lirsk.{0,5}pjesm|kompozicij|pripovjed|dramsk|tragedi|novel[aeu]|komedij|dijalog|monolog|karakterizacij|didaskal"
    ):
        return result(
            "Teorija književnosti i pripovijedanje",
            32,
            "",
            161 if reading else 182,
            "Književna sastavnica",
        )
    if reading:
        if match("razdoblj|poetik|romantičarsk|realističk"):
            return result(
                "Razdoblje u ulomku", 32, "", 162, "Obilježja razdoblja u tekstu"
            )
        for pat, topic, idx in [
            (
                "neizravno|što.*iskaz|što.*želi reći|parafraz|što.*poruč",
                "Tumačenje iskaza",
                159,
            ),
            ("motiv", "Uloga motiva", 156),
            ("razlog|zašto|uzrok|posljedic", "Uzrok i posljedica", 153),
            ("poruk|idej|misao", "Osnovna misao", 155),
            ("tem[au] ", "Tema teksta", 154),
            ("preneseno|simbol", "Preneseno značenje", 158),
            ("znači|značenj", "Značenje u kontekstu", 157),
            ("zamjenic|odnosi se podcrtan", "Upućivanje", 160),
            (
                "kako|osobina|odnos|lik[au]|raspoloženj|ugođaj|doživlj|ton |osjećaj|motiv",
                "Interpretacija i likovi",
                161,
            ),
        ]:
            if match(pat):
                return result(topic, 32, "", idx, "Radnja uz polazni tekst")
        return result(
            "Čitanje uz polazni tekst",
            32,
            "",
            151,
            "Provjeriti izravno ili implicitno značenje",
            "Provjeriti",
        )
    return result(
        "Književna djela, autori i vrste",
        32,
        "",
        185 if match("ulomak|pripada|stihov") else 181,
        "Bez jednoznačnog autora u pitanju",
        "Provjeriti",
    )


topics = {
    2010: "Zločin i kazna|Sport i industrija|O romanima i knjigama|Zločin i kazna|Preobrazba|Opća kultura|Povijest čitanja|U registraturi|Kaštelan o Šimiću|Nemec o romanu U registraturi|Vrijeme i opuštanje|U registraturi",
    2011: "Otac Goriot|Novak o Šimiću|U registraturi|Albatros|Dundo Maroje|Hrvatski jezik u EU-u|Zločin i kazna|Rodu o jeziku|Otac Goriot|Esej Viktora Žmegača|Zločin i kazna|Opomena",
    2012: "Stranac|Dekameron|Preobrazba|Pjesma mrtvog pjesnika|Stranac|Posljednji Stipančići",
    2013: "Povratak Filipa Latinovicza|Gospoda Glembajevi|Antigona|Posljednji Stipančići",
    2014: "Kratki izlet|Nora|Dundo Maroje|Antigona",
    2015: "Patnje mladog Werthera|Mističan sonet|Lovac u žitu|Dekameron",
    2016: "Povratak Filipa Latinovicza|Hamlet|Posljednji Stipančići|Utjeha kose",
    2017: "Bijeg|Posljednji Stipančići|Djevojčici mjesto igračke|Antigona",
    2018: "Hamlet|Opomena|Zločin i kazna|Zločin i kazna",
    2019: "Igračka vjetrova|Gospoda Glembajevi|Preobrazba|Nora",
    2020: "Otac Goriot|Hamlet|U registraturi|U registraturi",
    2021: "Povratak Filipa Latinovicza|U registraturi|U registraturi|Hamlet",
    2022: "Patnje mladoga Werthera|Stranac|Gospoda Glembajevi|Zločin i kazna",
    2023: "Gospoda Glembajevi|Posljednji Stipančići",
    2024: "Zločin i kazna|Stranac",
    2025: "Prijan Lovro|Preobražaj",
    2026: "Život je san|Patnje mladoga Werthera",
}
summaries = "Domaća zadaća|Društvene mreže i samopoštovanje|Pčele|Školska disciplina|Pismenost|Putovanja|Priroda i zdravlje|Digitalno plaćanje".split(
    "|"
)


def run(k, data, pdftext, write, folder):
    packs, docs, targets = data
    groups = load(folder)
    questions = []
    for exam, g in sorted(groups.items()):
        y = int(exam[:4])
        keys = defaultdict(set)
        source = ""
        if "ključ" in g:
            pk, nm, h = g["ključ"]
            source = pk + " · " + nm + " · " + h
            s = "\n".join(pdftext(h))
            if y >= 2016:
                for no, key in re.findall(
                    r"(?m)^\s*(\d{1,2}(?:\.\d)?)\.\s*([A-H]|[-_]{2,})\s*$", s
                ):
                    keys[no].add(key if len(key) == 1 else "Crtice u ključu")

        def add(role, no, page, kind, desc, key="", src=""):
            pack, name, h = g[role]
            questions.append(
                [
                    exam + "-" + no,
                    exam,
                    no,
                    kind,
                    *desc,
                    key,
                    src,
                    pack,
                    name,
                    h,
                    page,
                    packs[pack][8],
                ]
            )

        rows = list(extract(exam, pdftext(g["test"][2])))
        assert len(rows) == (62 if y >= 2023 else 80) and sorted(
            r[1] for r in rows
        ) == [r[1] for r in rows], exam
        for no, page, form, body in rows:
            key = next(iter(keys[no])) if len(keys[no]) == 1 else ""
            add("test", no, page, form, classify(exam, no, form, body), key, source)
        ix = (
            ["IA", "IB", "IIA", "IIB", "zimskiA", "zimskiB"]
            if y < 2023
            else ["I", "II"]
        ).index(exam.split("-")[1])
        for role in ["esej", "sažetak"]:
            essay = role == "esej"
            if not essay and y < 2023:
                continue
            pages = (
                ([4, 6] if y < 2012 else [4] if y < 2016 else [1])
                if essay
                else ([4] if y == 2023 else [8])
            )
            t = pdftext(g[role][2])
            for j, page in enumerate(pages):
                assert role in t[page - 1].lower(), (exam, role)
                topic = (
                    topics[y].split("|")[ix * len(pages) + j]
                    if essay
                    else summaries[(y - 2023) * 2 + ix]
                )
                dst = "27" if essay else "28"
                ids = "|".join(
                    f"HRV-{21 if essay else 20}-{i:03}" for i in range(1, 10)
                )
                add(
                    role,
                    ("E" if essay else "S") + str(j + 1),
                    page,
                    role.capitalize(),
                    [
                        topic,
                        ids,
                        "H" + dst,
                        dst,
                        "Okvir pisanja",
                        "Današnja rubrika za vježbu, provjeriti primjenjivost po kriteriju",
                    ],
                )
    assert sum(q[8] == "Izuzeto" for q in questions) == 16
    return questions, *audit(folder, write)


def audit(folder, write):
    repo = Path("../skripte")
    rev = "42979811b729e0f699aa0945a78225951e9bb02f"
    path = "app/skripte/data/hrv-components/"

    def read(name):
        return subprocess.check_output(
            ["git", "-C", str(repo), "show", rev + ":" + path + name]
        ).decode()

    def link(i, line):
        return f"https://github.com/Maturiraj/skripte/blob/{rev}/{path}poglavlje{i:02}.jsx#L{line}"

    def ref(p):
        return f"https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page={p}"

    app = {
        f"{int(i):02}": title
        for i, title in re.findall(
            r"broj: (\d+),\s*sekcija: '[^']+',\s*naslov: '([^']+)'", read("index.js")
        )
    }
    assert len(app) == 28, len(app)
    evidence = []
    inventory = []
    for i in range(1, 29):
        name = f"poglavlje{i:02}.jsx"
        s = read(name)
        start = len(evidence)
        for n, line in enumerate(s.splitlines(), 1):
            for pat, label in [
                (r'data-star="2026"', "Godišnji izbor"),
                (r"2025[./]+(?:20)?26|HRV-2026\.pdf", "Godina ili katalog"),
                (
                    r"350|450|14400|240 min|40\s*%" if i == 27 else "(?!)",
                    "Provjeriti kontekst broja u eseju",
                ),
            ]:
                if re.search(pat, line):
                    evidence.append([f"{i:02}", label, n, link(i, n)])
        inventory.append(
            [
                f"{i:02}",
                app[f"{i:02}"],
                len(evidence) - start,
                s.count('data-star="2026"'),
                link(i, 1),
            ]
        )
    write(
        folder / "Skripte.csv",
        ["Broj", "Aplikacija", "Signali za pregled", "Oznake 2026", "Kod"],
        inventory,
    )
    write(
        folder / "Dokazi-skripti.csv",
        ["Broj", "Signal, nije nužno greška", "Redak", "Kod"],
        evidence,
    )
    fixes = []

    def fix(pr, area, old, new, i, n, p):
        fixes.append([pr, area, old, new, link(i, n), ref(p)])

    fix(
        "P0",
        "H27 · duljina",
        "Provjera prihvaća 350–450 riječi.",
        "Cilj ≥440, bez gornje zabrane. Odvojiti toleranciju od 10 % za vrednovanje (str. 27). Testirati 395, 396, 439, 440 i 451 riječ.",
        27,
        13029,
        25,
    )
    for n, t in [
        (325, "Upozorenja"),
        (429, "Lekcija"),
        (6881, "Kviz"),
        (7046, "Pojmovnik"),
        (12683, "Pokazivač napretka"),
        (12941, "Kontrolni popis"),
        (13433, "Uputa za AI"),
    ]:
        fix(
            "P0",
            "H27 · " + t,
            "Zastarjeli prag ili raspon.",
            "Primijeniti zajedničko pravilo duljine. Ne kažnjavati tekst iznad 450 riječi.",
            27,
            n,
            27,
        )
    fix(
        "P0",
        "H27 · vrijeme",
        "Zadano 14 400 sekundi.",
        "Postaviti 9600 sekundi (160 min) i provjeriti obnovu spremljene vježbe u retku 12876.",
        27,
        12305,
        28,
    )
    fix(
        "P0",
        "H27 · bodovi",
        "Navodi se 40 %.",
        "Prikazati pet kriterija po 0–3, ponder 2, do 30 od 110 bodova. Odvojeno objasniti uvjete prolaza dijelova.",
        27,
        303,
        25,
    )
    fix(
        "P1",
        "H27 · vrste eseja",
        "Stariji oblici i postotci.",
        "Označiti povijesne zadatke. Za aktualni format uvježbati polazno pitanje, tezu i argumentaciju na ulomku i djelu.",
        27,
        203,
        25,
    )
    fix(
        "P0",
        "Godišnji izbor",
        "Oznake 2026. u navigaciji.",
        "Jedan izvor oznaka za Stranca, Zločin i kaznu, Novelu od Stanca, Hamleta, Matoševe novele (Camao, Cvijet sa raskršća, Kip domovine leta 188*) i Šimićevu poeziju. Ostalo zadržati za test.",
        1,
        156,
        22,
    )
    fix(
        "P0",
        "Katalog",
        "Poveznica na HRV-2026.",
        "Zamijeniti godišnji izvor i provjeriti sve retke u Dokazi-skripti.csv.",
        1,
        557,
        22,
    )
    fix(
        "P1",
        "H28 · duljina",
        "Omjer 15–20 % može zavesti.",
        "Zadržati 200–250 riječi i 80 minuta. Odvojiti toleranciju 10 % na obje granice (str. 25) od cilja.",
        28,
        303,
        23,
    )
    fix(
        "P1",
        "H28 · parafraza",
        "Automatska kazna za pet uzastopnih riječi.",
        "Označiti kao savjet za vježbu. Objasniti službene uvjete nevrednovanja i dati primjer parafraze.",
        28,
        311,
        25,
    )
    fix(
        "P1",
        "H28 · bodovanje",
        "Pravopis kao zasebnih 20 %.",
        "Uskladiti s trima kriterijima po 0–3 i ponderom 2, ukupno 18.",
        28,
        381,
        23,
    )
    for ch, action, page in [
        (
            "H18",
            "Usporediti stih, strofu i rimu na istome primjeru. Povezati s figurama bez zamjene oznaka.",
            18,
        ),
        ("H23", "Dodati vremensku crtu pisama, gramatika i rječnika s primjerima.", 19),
        (
            "H24",
            "Provjeriti uključuje li leksikologija prepoznavanje narječja na ulomcima.",
            19,
        ),
        (
            "H31",
            "Dodati dva neknjiževna teksta po vježbi s pitanjima o namjeni, podatcima, stavu i stilu te zasebne vježbe za grafove.",
            17,
        ),
        (
            "H32",
            "Uvesti vježbe čitanja nepoznatog ulomka. Tražiti označavanje dokaza za odgovor i objašnjenje pogrešnih mogućnosti.",
            15,
        ),
    ]:
        fixes.append(
            [
                "P1",
                ch,
                "Nema istoimenog samostalnog poglavlja. Provjeriti ugrađene lekcije.",
                action,
                "Skripte.csv i Poglavlja.csv",
                ref(page),
            ]
        )
    return app, fixes


def after_report():
    from hrv_vjezbe import generate

    generate()
