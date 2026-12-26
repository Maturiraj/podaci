"""Pripremi i provjeri zakrpu HRV-a bez izmjena susjednog repozitorija skripti."""
import argparse
import difflib
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COMPONENTS = Path("app/skripte/data/hrv-components")
OUTPUT = ROOT / "analiza/HRV/revizija/Ispravci.patch"
INDEX_LABELS = {
    2: ("Srednji vijek i hrvatska pismenost", "Bašćanska ploča, Vinodolski zakonik i srednjovjekovna književnost"),
    3: ("Europska renesansa", "Humanizam, Petrarca, Shakespeare i Cervantes"),
    4: ("Barok i klasicizam", "Calderón, Molière, Racine, Corneille, Milton"),
    5: ("Prosvjetiteljstvo i predromantizam", "Goethe, Schiller, Rousseau, Voltaire"),
    6: ("Europski romantizam", "Puškin, Byron, Goethe i obilježja romantizma"),
    7: ("Realizam i Dostojevski", "Psihološki realizam, Zločin i kazna, Raskoljnikov i Sonja"),
    8: ("Moderna i Kafka", "Moderna, ekspresionizam, Preobražaj"),
    9: ("Egzistencijalizam i Camus", "Apsurd, Stranac, Meursault"),
    10: ("Postmoderna", "Metafikcija, intertekstualnost, pastiš i parodija"),
    11: ("Stari hrvatski pisci", "Marulić, Hektorović, Lucić, Zoranić, Držić i petrarkisti"),
    12: ("Marulić i Judita", "Hrvatska renesansa, pjevanja, alegorija i dvanaesterac"),
    13: ("Gundulić i Dubravka", "Hrvatski barok, pastorala i alegorija Dubrovnika"),
    14: ("Hrvatski narodni preporod i Mažuranić", "Preporod, Mažuranić i Smrt Smail-age Čengića"),
    15: ("Šenoa i Prijan Lovro", "Hrvatski realizam, Šenoin književni kontekst i analiza djela"),
    16: ("Krleža i Gospoda Glembajevi", "Hrvatska književnost 20. stoljeća i analiza drame"),
    17: ("Stilske figure", "Tropi i druge stilske figure s primjerima"),
    18: ("Versifikacija", "Vrste stiha, metar, ritam, rima i strofa"),
    19: ("Fonetika i fonologija", "Glasovni sustav, glasovne promjene i naglasci"),
    20: ("Morfologija", "Vrste i oblici riječi, padeži, glagolski oblici i tvorba"),
    21: ("Sintaksa", "Sintagme, rečenični članovi i složene rečenice"),
    22: ("Leksikologija", "Značenje riječi, semantički odnosi i frazemi"),
    23: ("Povijest hrvatskoga jezika", "Razdoblja, pisma, spomenici, gramatike, rječnici i standardizacija"),
    24: ("Hrvatska narječja", "Kajkavsko, čakavsko i štokavsko narječje, refleksi jata i analiza primjera"),
    25: ("Pravopis", "Veliko i malo slovo, pisanje glasova, sastavljeno i rastavljeno pisanje"),
    26: ("Interpunkcija", "Zarez, crtica, spojnica, navodnici i dvotočje"),
    27: ("Školski esej", "Interpretacijski esej i usporedna podvrsta, najmanje 440 riječi, 160 minuta"),
    28: ("Sažetak", "Tema, namjena i stav autora, 200–250 riječi, 80 minuta"),
}
REPLACEMENTS = {
    COMPONENTS / "chapters.js": (
        ("Shakespeare Hamlet (obvezatno čitanje 2027)", "Shakespeareov Hamlet (izbor za esej 2026./2027.)"),
        ("Calderón Život je san (ispitno djelo 2027)", "Calderónovo djelo Život je san (popis za čitanje)"),
        ("Goethe Patnje mladog Werthera (ispitno djelo 2027)", "Goetheove Patnje mladog Werthera (popis za čitanje)"),
        ("Zločin i kazna (obvezatno 2027)", "Zločin i kazna (izbor za esej 2026./2027.)"),
        ("Preobražaj (obvezatno 2027)", "Preobražaj (popis za čitanje)"),
        ("Stranac (obvezatno 2027)", "Stranac (izbor za esej 2026./2027.)"),
        ("Mažuranić's Smrt", "Mažuranićevo djelo Smrt"),
        ("matura · pisanje · plagijat detektor", "matura · pisanje · provjera podudaranja"),
    ),
    COMPONENTS / "poglavlje16.jsx": (
        ("Camao, Moći ću, Cvijet sa raskršća", "Camao, Cvijet sa raskršća, Kip domovine leta 188*"),
        ("(D19) — Oproštaj, Svakidašnja jadikovka, Notturno", "(D23) — Oproštaj, Svakidašnja jadikovka, Notturno"),
        ("<th>Ključno djelo 2027.</th>", "<th>Djela i primjeri za čitanje</th>"),
    ),
    COMPONENTS / "poglavlje18.jsx": (
        ("(distih, kvartet, sonet)?", "(distih, tercet, katren)?"),
        ("Distih (2), tercet (3), kvartet (4), sonet (14)...", "Distih (2), tercet (3), katren (4), sestina (6), oktava (8)"),
        ("Od distiha do soneta</td><td>Kad prepoznaješ formu pjesme", "Distih, tercet, katren i druge strofe</td><td>Kad prepoznaješ građu pjesme"),
        ("Mogu imenovati strofe od distiha (2) do soneta (14).", "Mogu razlikovati strofe prema broju stihova i prepoznati sonet kao oblik pjesme."),
    ),
    COMPONENTS / "poglavlje28.jsx": (
        # Stari zadani sat migrira na 80 min. Ne diramo izbor 30 i 40 min.
        ("sumState.timerDuration = state.duration || 4800;", "sumState.timerDuration = state.duration === 3600 ? 4800 : (state.duration || 4800);"),
        ("wsState.timerDuration = state.duration || 4800;", "wsState.timerDuration = state.duration === 3600 ? 4800 : (state.duration || 4800);"),
        ("pomoću <strong>provjera podudaranjaa u Workspace-u</strong>", "uz <strong>provjeru podudaranja u radnom prostoru</strong>"),
        ("Autor povezuje večernju dostupnost knjižnica s češćim učenjem učenika u njima.", "Prema autoru, učenici češće uče u knjižnicama nakon nastave ako su knjižnice dulje otvorene."),
        ("Sažetak prepričava — ne komentira.", "Sažetak sažima autorove glavne misli i prenosi njegov stav."),
    ),
    Path("app/skripte/hrv/page.jsx"): (
        ("h12:{short:'Marulić · Judita',sub:'prva hrvatska tiskana knjiga'}", "h12:{short:'Marulić · Judita',sub:'hrvatski renesansni ep'}"),
    ),
}


def update_index(source):
    for number, (title, description) in INDEX_LABELS.items():
        pattern = rf"(id: 'poglavlje-{number:02}',\n    broj: {number},\n    sekcija: '[^']+',\n    )naslov: '[^']*',\n    opis: '[^']*',"
        value = f"naslov: '{title}',\n    opis: '{description}',"
        source, count = re.subn(pattern, lambda match: match[1] + value, source)
        if count != 1:
            raise ValueError(f"Nije nađen jedinstveni zapis H{number:02}.")
    return source


def update_text(source, replacements):
    for old, new in replacements:
        if source.count(old) != 1:
            raise ValueError(f"Nije nađen jedinstveni izvorni tekst: {old}")
        source = source.replace(old, new)
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skripte", type=Path, default=ROOT.parent / "skripte")
    args = parser.parse_args()
    index_path = COMPONENTS / "index.js"
    patches = []
    for path in [index_path, *REPLACEMENTS]:
        source = (args.skripte / path).read_bytes().decode("utf-8")
        modified = update_index(source) if path == index_path else update_text(source, REPLACEMENTS[path])
        if modified != source:
            patches.extend(difflib.unified_diff(
                source.splitlines(keepends=True),
                modified.splitlines(keepends=True),
                fromfile=f"a/{path}",
                tofile=f"b/{path}",
            ))
    patch = "".join(patches).encode("utf-8")
    subprocess.run(["git", "apply", "--check", "-"], cwd=args.skripte, input=patch, check=True)
    OUTPUT.write_bytes(patch)
    print(f"Provjerena zakrpa: {OUTPUT}")


if __name__ == "__main__":
    main()
