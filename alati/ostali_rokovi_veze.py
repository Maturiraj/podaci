"""Konzervativne veze prema formulaciji tražene radnje ili uputi skupine."""
import re
import unicodedata


def normal(text):
    return "".join(char for char in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(char))


# Uz svaki signal naveden je ID iz postojeće matrice i najbliže poglavlje plana.
LATIN = (
    (r"klasicn\w* izgovor|tradicionaln\w* izgovor", "10-001", "33-001", "01", "01", "Izgovor"),
    (r"mjesto naglaska|naglasak u rijeci", "10-002", "33-002", "01", "01", "Naglasak"),
    (r"preoblikujte|iz jednine u mnozinu|iz mnozine u jedninu|iz pasiva u aktiv|iz aktiva u pasiv", "10-005", "33-005", "04", "07", "Preoblikovanje zadanog oblika"),
    (r"vrstu (podcrtan\w* )?zavisne recenic|koja je vrsta zavisn", "10-009", "34-003", "14", "11", "Vrsta zavisne rečenice"),
    (r"gramaticki odred|gramaticki oblik|kojem je padez|kojom je deklinacij|odredite padez", "10-003", "33-003", "01", "02", "Prepoznavanje gramatičkog oblika"),
    (r"dopunite recenicu (tocnim )?latinskim oblikom|upisivanjem praviln\w* oblik", "10-006", "33-006", "04", "05", "Primjena oblika u rečenici"),
    (r"koja je konstrukcija|koju konstrukciju|prepoznajte konstrukciju|ablativ apsolutni|akuzativ s infinitiv", "10-007", "33-007", "09", "12", "Gramatička konstrukcija"),
    (r"daktilsk\w* heksamet|elegijsk\w* distih|metrick\w* shem", "10-010", "", "16", "", "Metrika"),
    (r"rjecnicki oblik|antonim|sinonim|znacenje podcrtane rijeci", "10-013", "33-009", "17", "01", "Značenje riječi ili rječnički oblik"),
    (r"odredite funkciju|odredite sluzbu|koja je sluzba", "11-001", "34-001", "08", "09", "Rečenična služba"),
    (r"prevedite|prijevod (rijeci|recenic|teksta)|latinsk\w* prijevod", "11-005", "34-005", "15", "13", "Prijevod riječi ili iskaza"),
    (r"prema polaznom tekstu|prema sadrzaju (polaznog )?teksta|na temelju polaznog teksta", "11-004", "34-004", "18", "13", "Razumijevanje polaznog teksta"),
    (r"stilska figura|stilsku figuru|stilske figure", "11-025", "", "16", "", "Stilska figura"),
    (r"rimsk\w* vojsk|rimsk\w* legij|legionari", "12-003", "35-006", "19", "15", "Rimska vojska"),
    (r"koja se rimsk\w* gradevin|rimsk\w* gradevin|kojem rimskom gradu", "12-005", "35-004", "20", "16", "Rimska građevina"),
    (r"latinsk\w* podrijetl|latinizam", "12-006", "33-010", "17", "14", "Latinsko podrijetlo riječi"),
    (r"latinsk\w* poslovic|latinsk\w* izrek|latinsk\w* kratic", "12-008", "35-008", "17", "14", "Izreka ili kratica"),
)

RULES = {
    "GRK": (
        (r"sluzb\w* .{0,12}recenic|sluzbu podcrtan", "09-001", "GRK-10", "Rečenična služba u grčkome"),
        (r"izaberite (tocan|ispravan) prijevod|koji je prijevod", "09-006", "GRK-12", "Izbor prijevoda"),
        (r"prevedite|dopunite prijevod|potpuno preved", "09-007", "GRK-12", "Prijevod polaznog iskaza"),
        (r"gramaticki odred|gramaticki oblik|opisite zadane oblike", "10-009", "GRK-05", "Gramatički oblik"),
        (r"koji je naglas|pravila o naglas", "10-008", "GRK-01", "Naglasak"),
        (r"rjecnicki oblik|znacenje rijeci", "10-013", "GRK-13", "Rječnički oblik ili značenje"),
        (r"grck\w* podrijetl", "10-014", "GRK-14", "Grčko podrijetlo riječi"),
        (r"metrick\w* shem|daktilsk\w* heksamet|jam\w* trimet", "10-004", "GRK-18", "Prepoznavanje metra ili sheme"),
        (r"grck\w* kazalist|kazalisn\w* term", "11-016", "GRK-19", "Pojam grčkoga kazališta"),
        (r"prema polaznom tekstu|prema sadrzaju (polaznog )?teksta", "09-004", "GRK-15", "Razumijevanje polaznog teksta"),
    ),
    "CES": (
        (r"slovni druh|ve ktere osobe|v kterem pade|spravny tvar|podle jakeho vzoru", "09-002", "CES-03", "Vrsta ili oblik riječi"),
        (r"antonym|synonym|homonym", "09-006", "CES-06", "Leksički odnos"),
        (r"pravidl\w* (ceskeho )?pravopis|pravopisne|interpunkc", "09-014", "CES-05", "Interpunkcija", r"interpunkc"),
        (r"literarn\w* zanr|literarn\w* druh", "10-003", "CES-07", "Književni rod ili vrsta"),
        (r"v prectenem uryvku|podle textu|hlavnim tematem|v ukazce", "10-002", "CES-15", "Razumijevanje teksta"),
        (r"rymu|jaky rym|jak se nazyva rym", "", "CES-08", "Rima"),
    ),
    "SRP": (
        (r"стилск\w* фигур|која се фигура", "15-004", "SRP-07", "Stilska figura"),
        (r"литерарн\w* жанр|књижевн\w* врст|који је жанр", "15-002", "SRP-07", "Književna vrsta"),
        (r"угао снимања|филмск\w* (кадар|средств|план)", "24-014", "SRP-16", "Filmsko izražajno sredstvo"),
        (r"функционалн\w* стил|којим стилом", "23-009", "SRP-06", "Funkcionalni stil"),
        (r"дијалект|нареч[јј]", "23-006", "SRP-06", "Dijalekt ili narječje"),
        (r"правопис|велик\w* почетн\w* слов", "21-007", "SRP-01", "Pravopis"),
        (r"гласовн\w* промен|гласовн\w* промјен", "", "SRP-02", "Glasovna promjena"),
        (r"глаголск\w* облик|којем падеж|врсте придев|врсте речи", "", "SRP-03", "Morfološka kategorija"),
        (r"синтагм|врст\w* речениц|однос међу речениц", "", "SRP-05", "Sintaksa"),
        (r"реч настала|творб\w* речи|префикс|суфикс", "", "SRP-04", "Tvorba riječi"),
        (r"књижевн\w* епох|којем књижевном периоду", "", "SRP-07", "Književnopovijesna pripadnost"),
    ),
    "MAG": (
        (r"mufaj|munem", "19-001", "MAG-01", "Književna vrsta"),
        (r"szofaj|rag\w*|toldalek", "15-013", "MAG-12", "Vrsta riječi ili oblik"),
        (r"szokepzes|szoalkotas|szoosszetetel", "16-003", "MAG-11", "Tvorba riječi"),
        (r"maganhangzo|massalhangzo|zongesseg", "16-001", "MAG-10", "Glasovni sustav"),
        (r"szinonim|rokon ertelmu|azonos alaku", "17-001", "MAG-14", "Leksičko značenje"),
        (r"a szoveg alapjan|olvassa el a szoveget|szovegreszlet alapjan", "14-001", "MAG-15", "Podatak iz ulomka"),
        (r"verslab|rimkeplet|szonett|str ofa|strofa", "19-004", "MAG-02", "Pjesnički oblik"),
    ),
    "ITA": (
        (r"una metafora|figura retorica|una similitudine|una metonimia", "", "ITA-02", "Stilska figura"),
        (r"voce narrante|narratore|focalizzazione", "", "ITA-03", "Pripovjedna perspektiva"),
        (r"contesto storico|periodo storico", "17-006", "ITA-01", "Književnopovijesni kontekst"),
        (r"biografia dell.autore|vita dell.autore", "17-007", "ITA-01", "Podatak o autorovu životu"),
        (r"morfologic|classe grammaticale|quale pronome|modo del verbo|tempo verbale", "16-020", "ITA-11", "Morfološka analiza"),
        (r"subordinata|proposizione|complemento oggetto|analisi logica", "", "ITA-12", "Sintaksa rečenice"),
        (r"sinonimo|antonimo|registro linguistico", "", "ITA-13", "Leksičko značenje ili registar"),
        (r"ortograf|grafia corretta|punteggiatur", "", "ITA-15", "Pravopis ili interpunkcija"),
    ),
}
WRITING = {
    "CES": ("11-001", "CES-16"),
    "SRP": ("24-004", "SRP-18"),
    "MAG": ("15-006", "MAG-17"),
    "ITA": ("17-012", "ITA-17"),
}


def suggest(plan, form, method, text):
    if form == "Pisanje":
        code, chapter = WRITING[plan]
        if method == "Samo naslovnica":
            return "", chapter, "Samo poglavlje", "Naslovnica identificira pisanje. Uputa za konkretni zadatak nije potvrđena."
        return code, chapter, "Veza na sastavnicu", "U knjižici je pronađena uputa za pisani rad. Veza opisuje sastavnicu, bez procjene svih kriterija."
    if form == "Skupina s potpitanjima":
        return "", "", "Zajednička uputa", "Veze se procjenjuju po tiskanim potpitanjima."
    direct, _, shared = text.partition("\n")
    for fragment, classification in ((direct, "Tematski prijedlog"), (shared, "Uputa skupine")):
        stem = normal(fragment)
        if plan.startswith("LAT"):
            higher = plan == "LAT-A"
            for pattern, a, b, pa, pb, topic in LATIN:
                code, chapter = (a, pa) if higher else (b, pb)
                if code and re.search(pattern, stem):
                    return code, f"LAT{plan[-1]}-{chapter}", classification, topic
        else:
            for pattern, code, chapter, topic, *condition in RULES[plan]:
                if re.search(pattern, stem) and (not condition or re.search(condition[0], stem)):
                    return code, chapter, classification if code else "Samo poglavlje", topic
    return "", "", "Bez prijedloga", "Tekstni sloj nije dao dovoljno razlikovan signal. Potreban je pregled cijele čestice."
