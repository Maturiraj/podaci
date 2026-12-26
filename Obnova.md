# Priprema i obnova podataka

Za lokalni rad koristi Python 3.12 ili noviji, GnuPG 2 i GitHub CLI. Sve naredbe osim obnove izvode se iz korijena repozitorija. Uvodna obrada stvara otprilike 22 GB podataka. Za obnovu svih godišta predvidi i prostor za privremene datoteke.

## Šifrirana kopija

Privatni ključ čuvaj izvan Git repozitorija, u sigurnoj pohrani. Gubitak privatnog ključa znači gubitak mogućnosti dešifriranja kopije. Javni ključ u repozitoriju služi samo za šifriranje. Otisak javnog ključa je `649284762C6B1F0BAB29B358C3119A5776D538DD`.

```bash
python3 alati/obnovi.py /putanja/privatni-kljuc-podaci-2027.asc /putanja/obnovljeno 2027 2026
python3 alati/izdvoji.py SOC /putanja/obnovljeno /putanja/predmeti --godina 2026
```

Godina označuje završnu godinu ciklusa. Paket 2027 sadrži kataloge i podatke u trenutku pokretanja arhiviranja. Za najnovije tablice koristi trenutni Git commit. Paketi od 2010. do 2026. sadrže pojedinačne priloge i indekse. Za sva godišta u jednom pozivu poslije odredišta navedi sve godine od 2010 do 2027 odvojene razmakom. Odredište mora biti prazno. CLI preuzima godišnji šifrirani opis pa pripadajuće dijelove, a Python nakon dešifriranja provjerava SHA-256 svakog TAR-a. Alat za izdvajanje dodatno provjerava SHA-256 izdvojenih datoteka.

Izvornici u `objekti/ab/abcdef…` nose ime kontrolnog zbroja radi uklanjanja duplikata. `indeks/<ID>.json` povezuje naziv svake datoteke s izvornim paketom. Obnova vraća sadržaj, bez izvornog ZIP omota. Dvije inačice teksta ili datoteke s istim nazivom nemaju zajednički identifikator osim kad su im bajtovi jednaki. Glazbeni primjeri nisu dio paketa za obnovu. Zaštićene snimke traže se u ovlaštenoj zbirci.

## Obnova u čistom okruženju

Sigurnosna kopija ni privatni ključ nisu potrebni za provjeru tablica. Naredbe se izvode iz korijena repozitorija:

```bash
python3 -m pip install -r requirements.txt
python3 alati/predmemorija.py                 # službeni PDF-ovi i katalozi u ../izvori-skripti
git clone https://github.com/Maturiraj/skripte ../skripte
git -C ../skripte fetch origin pull/15/head && git -C ../skripte checkout FETCH_HEAD
python3 alati/obnovi_pregled.py
```

Provjereno 26. 12. 2026. Svih 2.190 paketa dostupnih na ncvvo.hr ima isti otisak kao u [popisu](podaci/Paketi.csv), svih 9.771 PDF-ova i 40 datoteka za 2027. je obnovljeno, a obnova daje iste tablice kao u repozitoriju.

| Alat | Što traži izvan repozitorija | Kako do toga |
|---|---|---|
| `provjeri_analizu`, `provjeri_faze`, `napredak` | ništa | radi odmah |
| `prosudbe` i ostali koraci obnove s ključevima | `../izvori-skripti/objekti` | `predmemorija.py` |
| `liu_eseji` | `../izvori-skripti/katalozi` | `predmemorija.py` |
| `hrv_izvoz`, `hrv_primjeri_pisanja` | `../skripte` na commitu iz PR-a 15 | naredbe gore |
| `provjeri_snimke`, `eng_vremena`, `eng_ponavljanje` | snimke slušanja | `predmemorija.py --zvuk ENG-A ENG-B` |
| `obnovi` | privatni ključ vlasnika | samo za sigurnosnu kopiju |

## Pregled čestica

`python3 alati/pregled_radni.py pripremi KEM` izrađuje radne listove s knjižicom, ključem i katalogom u `../rad-pregled`. Stranice bez tekstnoga sloja prepoznaje Tesseract. Kratki retci pregleda provjeravaju se naredbom `provjeri KEM`, a `spremi KEM` ih pretvara u tablice konteksta. Zatim pokreni `prosudbe.py`, `napredak.py` i `pregled_sazetak.py`. Radni listovi sadrže tekst ispita i ostaju izvan repozitorija.

## Ponovni dohvat iz javnih izvora

```bash
python3 -m pip install -r requirements.txt
python3 alati/katalozi.py
python3 alati/rokovi.py
python3 alati/preuzmi.py > dohvat.log
python3 alati/ponovi.py >> dohvat.log
python3 alati/popis.py
python3 alati/pdf_indeks.py
python3 alati/izvori.py
python3 alati/planovi.py
python3 alati/predmeti.py
python3 alati/tragovi.py
python3 alati/recenzija.py
python3 alati/pregled.py
python3 alati/provjera.py
python3 alati/baza.py
```

Prije ažuriranja usporedi izvore i sačuvaj prethodnu verziju. Alat za kalendare koristi položaje riječi na stranicama i dvije ručno provjerene spojene ćelije za francuski i latinski u kalendarima 2027. Pri promjeni formata provjeri sve datume. Indeksirane adrese preskaču se pri ponavljanju preuzimanja. Za osvježavanje istog URL-a koristi novu praznu mapu. Status HTTP u popisu bilježi pokušaj s određenog računala i može se promijeniti. Neuspjeli ZIP ne smatra se potpunim.

Radni plan u `podaci/plan.json` je urednička podjela gradiva, a Python iz njega izrađuje Markdown po predmetima. `Poglavlja-2027.csv` početna je radna tablica za ručnu recenziju. Izmjene u njoj treba prenijeti u glavni plan prije sljedeće izrade. Kod povezivanja s provedenim ispitima koristi oznaku predmeta i razinu, jezik, godinu, rok, broj knjižice te oznaku zadatka.

## Upiti bez velikih datoteka

Za SQLite dovoljan je samo `python3 alati/baza.py` iz preuzetog repozitorija. Nema potrebe ponovno preuzimati arhivu.

```sql
SELECT * FROM pretraga WHERE pretraga MATCH 'pokretljivosti';
SELECT godina, rok, naziv, stranice, url FROM knjizice
WHERE plan='SOC' AND godina=2026 ORDER BY rok,naziv;
SELECT oznaka, naslov, url FROM tragovi WHERE plan='SOC' AND oznaka='S15';
```

Pogled `knjizice` uključuje i listove, priloge te ključeve. Stupac `tip` je procjena prema imenu i naslovnici. Za ručnu provjeru otvori puni dokument. Ne objavljivati ključeve u klijentskoj aplikaciji.


## Zapis provjere izdanja matura-2027-v1

GitHub Actions ponovno je dohvatio 2.194 lokalno dostupne adrese ispita i priloga te 40 datoteka za 2027. Ulazni kontrolni zbrojevi podudarali su se s lokalnim dohvatom. Rezultati i popis dijelova nalaze se u [zapisniku](podaci/Dohvat-GitHub.csv) i [tablici kontrolnih zbrojeva](podaci/Kopija.csv).

Izdanje ima 36 šifriranih TAR dijelova i 18 šifriranih godišnjih opisa. Provjereni su svi godišnji opisi i dostupnost pripadajućih dijelova. Potpuna probna obnova izvršena je za 2027. i 2026. Usporedba svih 12 priloga za Sociologiju 2026. s izvornicima prošla je bez razlika.

Za novo izdanje odaberi novu oznaku u skripti za kopiju i stvori zaseban nacrt izdanja. Postojeće izdanje zadrži radi ponovljivosti. Ne pohranjuj privatni ključ u Git, Actions ili GitHub Releases.
