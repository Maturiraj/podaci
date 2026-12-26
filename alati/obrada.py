"""Nastavni postupci za svaki tip zadatka u planovima."""

import re


def activity(k, kind, i, t, g):
    code = k.split("-")[0]
    s = t.lower()
    if kind in ["Preporučeni pokus", "Primjer pokusa"]:
        return "Analizirati opis pokusa i pripremljene podatke. Odvojiti opažanje, kontrolirane uvjete i zaključak. Navesti mogući izvor pogreške."
    if kind == "Likovni primjer":
        return "Uz reprodukciju bez legende utvrditi naziv, autora kada je poznat i razdoblje. Obrazložiti atribuciju dvama vidljivim obilježjima."
    if kind == "Glazbeni primjer":
        return "Na službenom primjeru prepoznati skladatelja i naslov s propisanom oznakom dijela. Opravdati odabir zvukom sastava i obilježjem stila."
    if kind == "Esej 2026./27.":
        return "Izraditi zaseban plan eseja. Odgovoriti na polazno pitanje, izvesti dva argumenta iz ulomka i povezati ih s djelom u cjelini."
    if kind in [
        "Književni tekst",
        "Širi popis za esej",
        "Književni popis",
        "Autori i razdoblja",
    ]:
        return "Za svako navedeno djelo ili razdoblje vezati autora, kontekst i obilježje poetike. Potvrditi tumačenje pojedinošću iz teksta."
    if kind == "Dodatak po stranici":
        return "Za svaku natuknicu pripremiti karticu u oba smjera. U rečenici odrediti oblik i značenje bez uvida u rješenje."
    if code in ["ENG", "SPA", "FRA", "NJEM", "TAL"]:
        c, second = sorted(g)[1:]
        skill = ("R", "L", "W") if k.endswith("A") else ("R", "W", "L")
        mode = skill[int(i >= c) + int(i >= second)]
        if mode == "W":
            if re.search("gramati|pravopis|uređuje|isprav", s):
                return "U vlastitom sastavku označiti i ispraviti pogrešku. Pravilo primijeniti u drugoj rečenici bez promjene smisla."
            if re.search("leksi|rječni|vokabul|stil|regist", s):
                return "Preoblikovati odlomak za drugog primatelja. Obrazložiti promjenu registra, izraza i oslovljavanja."
            return "Napisati tekst prema odrednicama i rasponu riječi za tu razinu. Uz svaku odrednicu označiti rečenicu koja je ispunjava i provjeriti povezanost."
        a = (
            "Preslušati primjer bez prijepisa. "
            if mode == "L"
            else "Pročitati novi tekst zadane razine. "
        )
        if "implicit" in s or "zaključ" in s or "kritič" in s:
            return (
                a
                + "Izvesti neizrečenu poruku iz dvaju signala i odbaciti pogrešno tumačenje uz razlog."
            )
        if "informaci" in s or "detalj" in s:
            return (
                a
                + "Izdvojiti traženi podatak, razlikovati ga od sličnoga i provjeriti prema izvornom iskazu."
            )
        if "predvi" in s or "logič" in s:
            return (
                a
                + "Predložiti nastavak i obrazložiti vezu s prethodnim dijelom pomoću konkretne poveznice."
            )
        return (
            a
            + "Sažeti glavnu misao, izdvojiti potporni detalj i nakon pokušaja potvrditi izbor u izvornom tekstu ili prijepisu."
        )
    if code in ["FIZ", "MAT", "KEM"]:
        if re.search("graf|dijagram|tabli|prikaz|očita", s):
            return "Prevesti jedan prikaz u drugi. Provjeriti oznake, mjerilo i jednu odgovarajuću vrijednost u oba prikaza."
        if re.search(
            "račun|rješ|primjen|odredi|izraz|jednadž|izmjer|modelira|izrač", s
        ):
            return {
                "MAT": "Postaviti matematički model i navesti uvjete. Prikazati račun te provjeriti rezultat uvrštavanjem ili neovisnom procjenom.",
                "FIZ": "Skicirati situaciju, odabrati zakon i prikazati uvrštavanje. Provjeriti dimenziju i fizički smisao rezultata.",
                "KEM": "Zapisati oznake i odnose veličina. U računu pratiti jedinice, a u kemijskom zapisu provjeriti očuvanje atoma i naboja.",
            }[code]
        return {
            "MAT": "Prikazati svojstvo na primjeru i graničnom slučaju. Opravdati svaki prijelaz i navesti uvjet valjanosti.",
            "FIZ": "Predvidjeti ishod promjene jedne veličine. Povezati opažanje s fizičkim zakonom i objasniti ograničenje modela.",
            "KEM": "Usporediti dvije tvari ili procesa na konkretnim podacima. Razliku povezati s građom ili uvjetima i navesti dokaz.",
        }[code]
    if code == "POV":
        return {
            "VP": "Smjestiti događaj na kartu i lentu vremena. Objasniti kako prostor utječe na tijek događaja.",
            "US": "Usporediti dvije interpretacije. Razdvojiti zajedničke podatke od različitih zaključaka i navesti dokaz iz izvora.",
            "RPI": "Odrediti autora, kontekst i svrhu izvora. Provjeriti zaključak neovisnim izvorom i navesti ograničenje.",
            "KP": "Usporediti stanje prije i poslije promjene. Navesti jedan kontinuitet, jednu promjenu i vremenski dokaz.",
            "UP": "Složiti uzročni lanac i odvojiti povod od dugoročnog uzroka te neposredne od kasnijih posljedica.",
            "PP": "Protumačiti događaj iz perspektive dvaju suvremenika i objasniti utjecaj položaja na njihove iskaze.",
        }.get(
            t.split()[0],
            "Usporediti dva primjera iz navedenog razdoblja i dokazati zaključak datiranim izvorom.",
        )
    if code == "BIO":
        if re.search("hipote|podat|istraživ|rezultat|literatur|uzor", s):
            return "Razlikovati hipotezu i rezultat. Označiti varijable i kontrolu te zaključiti samo ono što podaci podupiru."
        if re.search("rasprav|argument|prosud|vredn|opravd", s):
            return "Odvagnuti korist, rizik i ograničenje na konkretnom slučaju. Razdvojiti empirijski podatak od vrijednosnog stava."
        if re.search("nasljeđ|križanj|genotip", s):
            return "Prikazati zadano nasljeđivanje shemom. Obrazložiti odnos genotipa i fenotipa i provjeriti očekivani omjer."
        return "Na shemi ili primjeru povezati razinu organizacije i funkciju. Navesti posljedicu promjene uvjeta i mehanizam koji je objašnjava."
    if code in ["HRV", "MAG", "SRP", "CES", "ITA"]:
        if re.search(
            "esej|sažet|pisan|piše|esszé|písem|scrittu|testo prodotto|пише|есеј|напише",
            s,
        ) or (k == "HRV" and i >= 48):
            return "Sastaviti odgovor na jeziku ispita. Provjeriti svaku odrednicu, redoslijed misli, jezičnu normu i zahtjeve propisanog oblika."
        if (
            re.search(
                "jezi|glas|pism|riječ|leksi|gram|píše|slov|ortograf|lingu|morf|fonol|јези|глас|реч|правоп|nyelv|mondat|szófaj",
                s,
            )
            or kind == "Jezični sadržaj"
        ):
            return "U izvornom primjeru označiti traženu pojavu, opisati pravilo i pokazati učinak promjene na novom primjeru."
        return "Na tekstu ili medijskom predlošku na jeziku ispita izdvojiti traženo obilježje. Odvojiti citat ili opažanje od vlastitog tumačenja."
    if code in ["GRK", "LAT"]:
        if re.search("izgovor|naglas|metri|prozod|heksam|stopa", s):
            return "Označiti relevantne slogove, primijeniti pravilo na novom zapisu i obrazložiti odabir."
        if re.search(
            "mitol|povij|kultur|baštin|naselj|naseob|građev|bogov|ustanov|civiliz|književ",
            s,
        ):
            return "Povezati ime ili pojam s vremenom, mjestom i izvorom. Razlikovati ga od sličnog primjera uz jedno provjerljivo obilježje."
        return "Na izvornom primjeru označiti ključni oblik, funkciju ili izraz. Obrazložiti smisao u kontekstu i provjeriti prijevod."
    if code == "INF":
        if "sažim" in s:
            return "Za dvije datoteke odabrati prikladno sažimanje, izračunati postotak uštede i provjeriti gubitak podataka."
        if "algorit" in s or "programir" in s:
            return "Za tipičan i rubni ulaz zapisati tablicu stanja. Usporediti izlaz s očekivanim i objasniti odstupanje."
        return "Na opisu uporabe računala odabrati rješenje i pokazati učinak izbora. Navesti ograničenje ili rizik druge mogućnosti."
    if code == "LOG" and ("istinos" in s or "valjan" in s):
        return "Formalizirati tvrdnju i provjeriti tablicom ili modelom. Ako ne vrijedi, navesti vrednovanje koje je pobija."
    if code == "PSI" and "prosocijal" in s:
        return "Osmisliti konkretnu intervenciju pomoći. Odrediti prepreku, očekivanu reakciju i mjerljiv znak uspjeha."
    return {
        "SOC": "U opisu društvene situacije imenovati pojam i potkrijepiti ga dvama detaljima. Objasniti zašto srodan pojam slabije odgovara.",
        "PSI": "Na opisu ponašanja prepoznati proces i povezati ga s opažanjem. Razlikovati objašnjenje od nedokazane pretpostavke.",
        "LOG": "Označiti strukturu izraza ili argumenta i obrazložiti primijenjeno pravilo. Provjeriti ga na drugom primjeru.",
        "PIG": "Primijeniti pojam na dokument ili podatak s navedenim datumom. Razlikovati opis stanja od procjene posljedica.",
        "GEO": "Locirati pojavu na karti ili shemi i protumačiti prostorni odnos. Obrazložiti zaključak podatkom i navesti mjerilo kada je relevantno.",
        "FIL": "Rekonstruirati tezu, polazište i argument iz ulomka. Usporediti s drugom pozicijom i odgovoriti na prigovor.",
        "ETI": "Odrediti dionike i sukob vrijednosti. Izvesti sud iz jasno navedenog načela te ga provjeriti vlastitim primjerom i prigovorom.",
        "VJE": "Na zadanom izvoru odrediti pojam i kontekst. Razdvojiti sadržaj izvora, njegovo tumačenje i primjenu na situaciju.",
        "LIU": "Na reprodukciji označiti vidljivo obilježje i povezati ga s tehnikom, funkcijom ili kontekstom. Potvrditi usporedbom s drugim djelom.",
        "GLU": "Na službenom primjeru izdvojiti čujno obilježje, imenovati ga stručnim pojmom i razlikovati ga od srodnog obilježja.",
    }[code]


def criterion(t):
    s = re.sub(r"^[\d. ]+|^(pristupnik|učenik) ", "", t.lower()).replace(
        "pristupnik ", ""
    )
    tests = [
        (
            "uspore|sučelj|porovná|confront|összehasonl|упоред",
            "Usporedba ima zajedničko mjerilo i nalaz za oba primjera.",
        ),
        (
            "razlik|razvrst|klasif|disting|rozliš|разли|megkülön",
            "Odabir je potkrijepljen obilježjem koje isključuje drugu mogućnost.",
        ),
        (
            "argument|obrazlo|rasprav|prosuđ|vrednu|kritič|sostiene|аргумент",
            "Tvrdnja ima dokaz i objašnjenu vezu s dokazom.",
        ),
        (
            "izrač|računa|rješav",
            "Rezultat proizlazi iz prikazanih koraka i zadovoljava početne uvjete.",
        ),
        (
            "analiz|анал|analizz|elemez|rozeb",
            "Izdvojeni su dijelovi i objašnjen je njihov međusobni odnos.",
        ),
        (
            "obja|objas|објас|spiega|vysvětl",
            "Obrazloženje pokazuje kako ili zašto nastaje navedeni odnos.",
        ),
        (
            "zaključ|predvi|predlo|osmisl|isplan",
            "Zaključak slijedi iz zadanih podataka bez dodatne neprovjerene pretpostavke.",
        ),
        (
            "primjen|upotre|корист|примен|usa |applica|použ|alkalmaz",
            "Postupak je ispravno prenesen na novi primjer.",
        ),
        (
            "prepozn|odred|imenu|izdvoj|navest|riconos|individu|felismer|препозн|rozezn",
            "Odgovor jednoznačno određuje traženi podatak, pojam ili primjer.",
        ),
        (
            "opis|опиш|descri|jellem|popíš",
            "Opis obuhvaća ključna obilježja bez zamjene uzroka i posljedice.",
        ),
        (
            "povez|повез|colleg",
            "Za svaki par navedeno je po čemu su sastavnice povezane.",
        ),
        ("prevod|preves", "Prijevod čuva gramatičke odnose i smisao izvornika."),
    ]
    return next((v for pattern, v in tests if re.match(pattern, s)), "")
