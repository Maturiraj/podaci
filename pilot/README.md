# Pilot povezivanja ispita i skripti · 2026. I. rok

Obrađeno je deset predmeta i dvanaest planova, s posebnim razinama A i B za matematiku i engleski. Iz 15 izvornih knjižica odnosno PDF-ova izdvojeno je **608 označenih čestica**. Ručni pilot pokriva **53 različite čestice, 54 veze i 51 katalošku stavku**. Pilot je početak 3.–5. faze i ne mjeri pokrivenost cjelokupne arhive.

| Plan | Izdvojene čestice | Ručne veze | Primjer radnje |
|---|---:|---:|---|
| Matematika A | 50 | 4 | P10 · zaključiti o monotonosti funkcije na prirodnoj domeni |
| Matematika B | 40 | 4 | P31.1 · rekonstruirati kvadratnu funkciju iz grafa |
| Engleski A | 66 | 6 | R19 · smjestiti rečenicu na temelju veza u tekstu |
| Engleski B | 51 | 5 | W1 · odgovoriti na tri sadržajne odrednice u neformalnoj poruci |
| Sociologija | 38 | 4 | P7 · razlikovati sustave stratifikacije prema obilježjima |
| Kemija | 70 | 5 | P13 · povezati osmotski tlak i broj otopljenih čestica |
| Fizika | 35 | 5 | P16 · povezati prikaz vala s gibanjem čestice |
| Biologija | 70 | 4 | P3 · usporediti obilježja stanica u Vennovu dijagramu |
| Informatika | 45 | 5 | P26.1 · povezati binarni i heksadekadski zapis registra |
| Povijest | 57 | 3 | P1 · kontekstualizirati proces prema izvoru i karti |
| Geografija | 42 | 4 | P25 · interpretirati kartu raspodjele padalina |
| Psihologija | 44 | 5 | P3 · prepoznati provjerljivu hipotezu istraživanja |
| **Ukupno** | **608** | **54** | |

## Kako koristiti datoteke

- [Cestice.csv](Cestice.csv) vodi do službenog paketa, naziva i otiska SHA256 izvorne datoteke te stranice PDF-a. Pri više numeriranih dijelova pojedini se podzadatci vode zasebno. Za Engleski su mjesta u pravilu početci označenih skupina, a pisanje je u A zaseban esej, u B dio prve knjižice. Oznake R, L i W znače čitanje, slušanje i pisanje, a P se koristi za ostale predmete.
- [Ocjene.csv](Ocjene.csv) je ručni ulaz. [Veze.csv](Veze.csv) dodaje katalošku referencu i poglavlja koja katalog već ima u planu. Odabrano pojedinačno poglavlje jest uži prijedlog za dotičnu radnju. Stupac Aplikacija navodi postojeću lekciju samo kad je prepoznata odgovarajuća aktivna lokacija. Veze za slušanje predložene su prema formatu skupine i traže potvrdu iz snimke.
- [Ishodi.csv](Ishodi.csv) omogućuje obrnutu pretragu svih 1119 stavki iz postojećih `Katalog.csv`, uključujući dodatke. To što 1068 stavki nema vezu znači da su izvan ručno pregledanoga pilot-uzorka. Kad se pretraže i drugi rokovi, za ishod za koji i dalje nema dobroga primjera treba napisati autorsku vježbu.
- [Skripte · MAT, ENG, SOC i KEM](skripte.md) i [Skripte · FIZ, BIO, INF, POV, GEO i PSI](skripte-ostali.md) bilježe stvarni sadržaj i konkretne korake za dopunu.

## Reprodukcija i granice

Iz korijena repozitorija pokrenuti `python alati/pilot.py ../izvori-skripti`. Lokalna arhiva mora sadržavati `indeks/` i `objekti/`, a Python paket PyMuPDF mora biti dostupan. Alat bira redovni paket 2026. I. roka iz `Ulazi.csv`, provjerava URL, veličinu i SHA256 svake knjižice te provjerava slijed oznaka, broj čestica i valjanost ručno dodanih veza. Iz PDF-a se ne izvoze formulacije ispita, prilozi ni ključevi.

Za drugi rok održavati zaseban uzorak dok se ne provjere izmjene formata. Prije prihvaćanja svake veze otvoriti cijelu česticu u izvornom paketu, provjeriti nužnost priloga i potvrditi da tražena radnja opravdava odabrani ishod. Za slušanje dodati potvrđeni identifikator zapisa i vrijeme nakon pregleda snimke. Čestice bez pilot-veze nisu pregledane za dodjelu ishoda.
