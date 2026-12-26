"""Pravila za vezu matematičke radnje i današnjeg kataloga."""
import re
import unicodedata


# Prvi obrazac utvrđuje sadržaj, drugi izričitu traženu radnju.
RULES = (
    ("11-003", "", "Kompleksni brojevi u Gaussovoj ravnini", r"gauss|kompleksn\w* ravnin", r"prikaz|nacrt|ordinat|kvadrant|tock"),
    ("11-002", "", "Račun s kompleksnim brojevima", r"kompleksn|imaginarn|konjugiran", r"izracun|odred|jednadzb|zbroj|umnozak|modul|konjug"),
    ("11-006", "09-004", "Potencije s racionalnim eksponentom", r"racionaln\w* eksponent|razlomljen\w* eksponent", r"potenc|pojednostavn|izracun"),
    ("11-005", "09-003", "Kvadratni ili kubni korijen", r"(drug\w*|kvadratn\w*|trec\w*|kubn\w*) korijen|√|∛|racionalizir", r"odred|izracun|pojednost|racionalizir|iznos"),
    ("11-004", "09-002", "Potencije s cjelobrojnim eksponentom", r"cjelobrojn\w* eksponent|znanstven\w* zapis|potencij|eksponent", r"cjelobrojn|znanstven\w* zapis|prepis|jednako|izracun|pojednost"),
    ("11-008", "09-006", "Skupovi ili intervalni zapis", r"presjek skup|unij\w* skup|interval|brojevn\w* pravc", r"unij|presjek|odred|rjesenj\w* nejednadzb|pripada"),
    ("11-001", "09-001", "Vrsta broja, djeljivost ili decimalni zapis", r"prirodn\w* broj|cijel\w* broj|racionaln\w* broj|iracionaln|realn\w* broj|znamenk|djeljiv|visekratnik|najveci zajednicki djelitelj|prost\w* broj|periodicn\w* decimaln", r"je li|pripada|odredi|koliko|zbroj|najmanj|najvec|djeljiv|je prost"),
    ("11-007", "09-005", "Račun s algebarskim izrazom", r"algebarsk|polinom|faktoriz|rastavi|pojednostavn\w* (izraz|razlom)|rastaviti|razlik\w* kvadrat|zbroj\w* kvadrat", r"izraz|razlom|rastav|faktor|izracun"),
    ("11-009", "09-007", "Proporcionalnost, postoci ili linearne jednadžbe", r"proporcional|postot|popust|snizen|poskup|povec\w* za|umanj\w* za|sustav jednad|linearn\w* jednad|proporcij|omjer\w* (cijena|masa)|\d\s*%", r"izracun|koliko|postot|odred|rijes|kolik|omjer"),
    ("11-010", "09-008", "Linearna nejednadžba", r"linearn\w* nejednadz|sustav (linearnih )?nejednadz", r"rijes|odred|skup rjes|nacrt"),
    ("11-011", "09-009", "Kvadratna jednadžba ili njezina rješenja", r"kvadratn\w* jednad|rjesenja jednad\w*.{0,45}x\s*2", r"rijes|rjesenj|odred|primij"),
    ("11-012", "09-010", "Diskriminanta, Viète ili broj kvadratnih rješenja", r"diskriminant|viete|vijet|dvostruk\w* rjesenj|zbroj rjesenja kvadratn|umnozak rjesenja kvadratn", r"odred|za koje|izracun|rjesenja|vrijednost"),
    ("11-013", "09-011", "Eksponencijalni ili logaritamski model odnosno jednadžba", r"logaritamsk\w* jednad|eksponencijaln\w* jednad|poluraspad|eksponencijaln\w* (rast|pad)|\blog\s*\d|\bln\s*\(", r"rijes|rjesenj|model|kolik|odred"),
    ("11-014", "", "Trigonometrijska jednadžba", r"trigonometrijsk\w* jednad|\b(?:sin|cos|tan|tg)\s*[(x]", r"rijes\w* jednad|skup rjesenj|rjesenja jednad"),
    ("12-001", "10-001", "Prikazi linearne funkcije", r"linearn\w* funkcij|linearn\w* ovisnost", r"graf|tablic|nacrt|prikaz|ocitaj"),
    ("12-002", "10-002", "Problemska primjena linearne funkcije", r"linearn\w* funkcij|linearn\w* ovisnost", r"vrijednost|cijen|udaljen|vrijeme|promjen|model|kolik"),
    ("12-003", "10-003", "Kvadratna funkcija ili parabola", r"kvadratn\w* funkcij|parabol|tjeme", r"nultoc|tjeme|graf|najvec|najmanj|os simetrije|funkcij|odred|nacrt"),
    ("12-004", "10-004", "Analiza funkcije, domene ili sastava", r"domen|kodomen|kompozicij|inverzn\w* funkcij|bijekc|injekc|surjekc", r"odred|izracun|koja|kolik|sastav"),
    ("12-005", "10-004", "Čitanje grafičkoga prikaza funkcije", r"graf\w* funkcij|koordinatn\w* sustav|graf\w* prikaz", r"ocitaj|na slik|prikaz|nultoc|osi|odred"),
    ("12-006", "10-004", "Svojstva eksponencijalne ili logaritamske funkcije", r"eksponencijaln\w* funkcij|logaritamsk\w* funkcij|logaritam", r"graf|domen|monoton|vrijednost|najvec|najmanj|nejednadz"),
    ("12-007", "09-011", "Problemska primjena eksponencijalne ili logaritamske funkcije", r"eksponencijaln\w* funkcij|logaritamsk\w* funkcij|poluzivot|raspad", r"populacij|rast|vrijeme|godin|kolicin|primjen|stanje"),
    ("12-008", "10-012", "Svojstva trigonometrijskih funkcija", r"trigonometrijsk\w* funkcij|jedinicn\w* kruznic|formul\w* (za|dvostruk)", r"vrijednost|parnost|period|predznak|reduc|jednakost|identitet"),
    ("12-009", "", "Graf trigonometrijske funkcije", r"sinusoid|graf\w* trigonomet|graf.{0,80}(sinus|kosinus|tangens)", r"period|graf|amplitud|nacrt|odred"),
    ("12-010", "", "Problemska primjena trigonometrijske funkcije", r"periodicn\w* funkcij|harmonijsk|sinusoid", r"model|vremen|prikaz|kolik"),
    ("12-011", "10-004", "Svojstva funkcije", r"monoton|parn\w* funkcij|neparn\w* funkcij|rastuc\w* funkcij|pad\w* funkcij|omeđen|ogranicen\w* funkcij", r"odred|koja|koj\w* interval|dokazi|funkcij"),
    ("12-012", "10-005", "Aritmetički ili geometrijski niz", r"aritmetick\w* niz|geometrijsk\w* niz|zbroj prvih \w+ clanova|\bclan\w* niza", r"odredi|izracun|clan|zbroj|omjer|diferenc"),
    ("12-013", "", "Limes niza", r"limes\w* niza|granicn\w* vrijednost niza|konvergencij\w* niza|\blim\b.{0,24}a\s*n", r"limes|granic|izracun|konverg"),
    ("12-014", "", "Limes funkcije", r"limes\w* funkcij|granicn\w* vrijednost funkcij|\blim\b", r"funkcij|limes|vrijednost|izracun|postoji"),
    ("12-015", "", "Derivacija kao nagib ili brzina", r"derivacij|derivir|\bf\s*['′]", r"tangent|brzin|nagib|definicij"),
    ("12-016", "", "Problemska primjena derivacije", r"derivacij|derivir|\bf\s*['′]|optim[a-z]+", r"maksimum|minim|najvec|najmanj|opterec|odred|izracun|derivir"),
    ("12-017", "", "Izvod, ekstremi i graf funkcije", r"derivacij|derivir|\bf\s*['′]|stacionarn\w* tock|lokaln\w* ekstrem", r"monoton|graf|ekstrem|rast|pad|stacion"),
    ("13-001", "10-006", "Karakteristične točke trokuta", r"ortocent|tezist|simetral\w* (kut|stran|duz)|sjecist\w* visin|sredist\w* (upisan|opisan)\w* kruznic", r"trokut|stranic|odred|udaljen|sjecist|konstru"),
    ("13-002", "10-007", "Sličnost trokuta ili Talesova proporcionalnost", r"slicn\w* trokut|tales|paraleln\w* sa stranic|razmjer\w* duzin", r"trokut|duljin|omjer|povrsin|razmjer"),
    ("13-003", "10-008", "Krug, kružnica, luk ili obodni kut", r"obodni kut|sredisnj\w* kut|krug|kruznic|tetiv|krugn\w* (luk|isjecak)", r"polumjer|promjer|opseg|povrsin|kut|tetiv|luk"),
    ("13-004", "10-009", "Prostorni položaj ili udaljenost od ravnine", r"ravnin\w*|mimoilazn\w* pravc", r"udaljen|okomit|paralel|pravac|pravc|kut"),
    ("13-005", "10-010", "Račun s vektorima", r"vektor|skalarni produkt", r"odred|koliko|izracun|duljin|zbroj|kut|okomit|paralel|koordinat"),
    ("13-006", "10-011", "Jednadžba pravca", r"jednadzb\w* pravca|koeficijent smjera|nagib\w* pravca|pravac koji prolazi|udaljenost tocke od pravca", r"pravc|odred|kolik|tock|nagib|koeficijent"),
    ("13-007", "", "Jednadžba kružnice u koordinatama", r"jednadzb\w* kruznic|kruznic\w*.{0,55}koordinat|sredist\w* kruznic\w*.{0,30}[a-z]\s*\(", r"jednadzb|sjecist|tangent|odred|koordinat"),
    ("13-008", "10-012", "Trigonometrijski omjeri u trokutu", r"pravokutn\w* trokut|katet|hipotenuz|trigonometrijsk\w* omjer", r"kut|sinus|kosinus|tangens|duljin|visin|odred|kolik"),
    ("13-009", "10-013", "Poučak o sinusima ili kosinusu", r"poucak\w*.{0,18}(sinus|kosinus)|trokut\w*.{0,95}(dvij\w* stranic|izmed\w* (njih|stranic))", r"kut|duljin|stranic|kolik|sinus|kosinus"),
    ("13-010", "10-014", "Volumen ili oplošje tijela", r"obujam|volumen|oplosje|kvadar|prizm|piramid|valj\w*|stoz\w*|kugl", r"obujam|volumen|oplosje|povrsin\w* plast|litar|litr|koliko stane|kubn"),
    ("13-011", "10-015", "Čitanje ili obrada statističkih podataka", r"medijan|standardn\w* devijacij|prosjek|prosjecn|aritmetick\w* sredin|frekvencij|histogram|stupcast|tablic|dijagram|anket", r"ocitaj|odred|izracun|prosjek|prosjecn|medijan|kolik"),
    ("13-012", "10-016", "Vjerojatnost događaja", r"vjerojatnost|slucajn\w* odab|slucajn\w* izvla|slucajn\w* odabir", r"vjerojatnost|kolik|izracun|odred"),
    ("13-013", "", "Kombinatorno prebrojavanje", r"na koliko (se )?nacina|koliko (se )?razlicit\w*|permutacij|kombinacij|varijacij", r"nacin|razlicit|raspored|kombinacij|brojeva|odab"),
    ("13-014", "", "Obrazložena ili uvjetna vjerojatnost", r"uvjetn\w* vjerojatnost|nezavisn\w* dogadaj|barem jedn|uz uvjet", r"vjerojatnost|obrazloz|dokazi"),
)

OUTSIDE = (
    (r"\bintegral(?:a|u|om|i|e|ima)?\b|\bintegrirajte\b|\bprimitivn\w* funkcij", "Integral ili primitivna funkcija"),
    (r"\b(jednadzb\w* (elips|hiperbol|konik)\w*|ekscentricitet\w*)\b", "Konika izvan potvrđenog skupa ishoda"),
)
GENERAL = (
    ("11-009", "09-007", "Kontekst proporcionalnosti, cijene ili udjela", r"omjer|cijen|satnic|postot|\d %|\bkn\b|eur|smjes|umnozak|razmjer"),
    ("11-007", "09-005", "Uputa za algebarski račun", r"pojednostavn|rastavi|vrijednost izraza|od navedenoga jednako"),
    ("13-010", "10-014", "Prostorno tijelo ili mjerne jedinice", r"kock|kugl|piramid|stoz|valjak|kvadar|prostorn|\blitr"),
    ("12-004", "10-004", "Funkcija ili graf bez dovoljno precizne upute", r"funkcij|\bgraf|nultoc"),
)


def normalized(text):
    letters = unicodedata.normalize("NFKD", text.lower().replace("đ", "d"))
    return " ".join("".join(c for c in letters if not unicodedata.combining(c)).split())


def classify(level, text, shared=""):
    prompt = normalized(text)
    context = normalized(shared)
    for pattern, note in OUTSIDE:
        if re.search(pattern, prompt):
            return "", "Izvan kataloga", note
    if not prompt:
        return "", "Bez veze", "Iz tekstnoga sloja nije izdvojena tražena radnja."

    def matches(source):
        results = []
        for a, b, note, noun, action in RULES:
            if re.search(noun, source):
                code = a if level == "A" else b
                if code:
                    results.append((code, note, bool(re.search(action, prompt))))
        return results

    local = matches(prompt)
    exact = [row for row in local if row[2]]
    if len(exact) == 1 and len(local) == 1:
        code, note, _ = exact[0]
        return code, "Izričit signal", note + ". Prepoznati su sadržaj i radnja."
    pool = exact or local
    if not pool and context:
        pool = matches(context)
    if pool:
        code, note, _ = pool[0]
        extra = " Moguće je preklapanje ishoda." if len(pool) > 1 else ""
        return code, "Prijedlog", note + ". Veza prema pojmu ili zajedničkom uvodu." + extra
    if re.search(r"trokut|cetverokut|kut|povrsin|opseg", prompt):
        return "", "Bez veze", "Ravninska geometrija. Sliku i vrstu potrebnog postupka treba pregledati."
    for a, b, note, pattern in GENERAL:
        if re.search(pattern, prompt):
            return (a if level == "A" else b), "Prijedlog", note + ". Potrebna je stručna potvrda."
    return "", "Bez veze", "Potreban je pregled formule, slike ili šireg konteksta zadatka."
