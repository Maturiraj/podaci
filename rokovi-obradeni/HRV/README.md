# Hrvatski jezik — provjera arhivskih ključeva

[Provjera po ID-u](Provjera-ključeva.csv) · [Sažetak nalaza](Sažetak-ključeva.csv) · [Pregled po ispitu](Po-ispitu.csv)

Obrađena su **5.222 zapisa iz 66 ispitnih knjižica**. Među **2.621 prethodno praznih** zapisa pronađeno je **2.137 mogućih popuna**. Od toga je 65 izdvojeno iz digitalnih ključeva. Preostalih 2.072 očitanja bila su kandidati za vizualnu provjeru. Aktualne odluke prikazane su u [pregledu rokova](Pregled-rokova.csv). Vrijednosti odgovora obrađene su u memoriji i nisu izvezene. Tablica sadrži samo identifikator čestice, status, metodu, stranicu i provjerljivi izvor.

| Nalaz za prethodno prazne zapise | Broj |
|---|---:|
| Izdvojeno iz digitalnoga ključa | 65 |
| Očitano iz skena za provjeru | 1.338 |
| Očitana oznaka na arhivskom listu za provjeru | 734 |
| Nije pouzdano izdvojeno | 177 |
| Povezivanje za ručno očitanje | 73 |
| List LO-2 bez pouzdano očitane oznake | 148 |
| Esej ili sažetak vrednuje se ljestvicom | 86 |
| Ukupno | 2.621 |

Od **2.601 postojećih zapisa**, **2.569** podudara se s izvorom i **32** nose crtice ili oznaku izuzimanja. Dva postupka za digitalne ključeve koriste položaj u PDF-u i, kad položaj nije odrediv, slijed oznake i odgovora u tekstnom sloju. Potonje ponovno čita isti tekst kojim je nastao dio postojećeg indeksa. Broj 2.569 stoga ne znači 2.569 neovisnih ručnih potvrda.

## Pojedinačni pregled

Za svih 5.206 aktivnih zapisa evidentirana je pojedinačna prosudba. Raspodjela potpunih i djelomičnih veza ažurira se u [pregledu](../../NAPREDAK.md). Zasebno se vodi 11 službeno priznatih bodova i 16 zadataka s crticama u ključu. Od 161 neriješene oznake ključa, 160 se odnosi na zimski rok 2010. Za česticu 2010-IA-45 sken sadrži dvije oznake bez priložene odluke. Od 86 uputa za pisanje njih 44 imaju povezanu povijesnu ljestvicu. Preostalima još nedostaje cjelovita ljestvica.

## Provjera dvaju nesklada

- **2019-IIA.** Prva tablica nosi zaglavlje jesenskoga roka. Druga je bez naslova i svih 80 odgovora jednako je zasebnom [ljetnom ključu iz službenog paketa](../../analiza/HRV/Izbor.csv). Razlike prema prvoj tablici postoje na 59 mjesta. Za jesen je odabrana samo prva stranica. Skripta zahtijeva točan otisak obiju datoteka, oba naslova te usporedbu svih 80 redaka.
- **2023-II.** Slikom izvornika potvrđeno je da je zadatak 1 na prvoj stranici. Treća stranica počinje brojem 49. Zasebna znamenka 1 u podzadatku 58.1 bila je pogrešno očitana kao još jedan prvi zadatak. Ograničenje raspona vezano je uz otisak dokumenta.

## Pojedinačni pregled

[Aktivne veze](Aktivne-veze.csv) obuhvaćaju sve izvorne ID-eve, uključujući izuzete. [Status po ispitu](Stanje-po-ispitu.csv) razdvaja programske prijedloge, pojedinačne prosudbe i iznimke. [Odredišta vježbi](Ishodi-aplikacija.csv) provjeravaju se prema podacima iz PR-a 15. To su rute kandidata za izdanje. Broj pregledanih primjera ne dokazuje da je lekcija potpuna. Više pitanja može voditi na istu vježbu.

U 2020. godini razlikujemo 16 čestica koje su izuzete u jesenskim knjižicama i 16 ljetnih pitanja s tekstom, ali s crticama u ključu. Ni za jednu od tih dviju skupina nije potvrđen odgovor za automatsko bodovanje.

[Pojedinačne prosudbe više rokova](Provjerene-veze.csv) vode do izvornika i stranice. Za drugi rok 2026. provjereno je svih 57 samostalnih pitanja, pet podzadataka i dvije upute za pisanje. Od 62 zatvorena zapisa potvrđena je 41 dodjela, 18 je ispravljeno, a tri su djelomične veze sa zahtjevima novoga kataloga. Izbor poglavlja prati gradivo, dok srodna vježba može biti u drugome poglavlju. Za pisanje su izdvojeni zahtjevi upute. Ne pripisuje se automatski cijela nova ljestvica starim zadatcima. [Obrazloženja](../../analiza/HRV/pregled/Kontekst.csv) čuvaju sadržajne odluke. Python pridružuje izvore i provjerava veze s ključevima.

[Ljestvice za 2016. – 2027.](Ljestvice.csv) vežu upute za pisanje uz katalog godine ispita. Do 2022. razlikuj razine A i B i povijesnih 40 bodova za esej. U [ranijim godinama](Nedostupni-katalozi.csv) službene ljestvice nisu potvrđene. Izdanje 2025. izrijekom navodi najmanje jedan bod za sadržaj sažetka odnosno središnju tvrdnju eseja. Izdanje 2027. mijenja opis usmjerenosti razrade i izričito vrednuje povezivanje s književnopovijesnim kontekstom u argumentaciji. [Dopune H27 i H28 u skriptama](https://github.com/Maturiraj/skripte/pull/15) uključuju primjere. Povijesni zadatak ne potvrđuje svaki kriterij aktualnoga izdanja.

Za 2023. [vizualna provjera 70 ćelija](../../analiza/HRV/pregled/Kljucevi-2023.csv) dopunjuje strojno očitanje dvaju skenova. Tablica prikazuje samo stranicu i status čitljivosti. Sirova evidencija strojnog postupka ostaje neizmijenjena.

## Preostale provjere

- **Zimski 2010.** Oba lista LO-2 u objavljenim paketima su prazna. [Provjera kućica](Prazni-obrasci.csv) na četiri stranice potvrdila je 608 potpuno bijelih središta kućica, uz vizualni pregled stranica. Za 160 čestica tih dvaju ispita još treba pronaći zaseban službeni ključ.
- **Stariji listovi i povezivanje.** Sustav traži dosljedne brojeve u stupcu ili pouzdano prepoznat zajednički broj grupe. Računa tamne i plave oznake u očekivanim kućicama. Nejasnoće mogu nastati zbog položaja, boje markiranja, preskoka broja, više dopuštenih odgovora ili naknadne službene odluke o bodovima. Rješenja eseja i sažetka određuje ljestvica.

## Primjeri pisanja

- [Hamlet](../../analiza/HRV/pisanje/Hamlet.md) sadrži uputu za čitanje, izvorni esej od 494 riječi i četiri provjere.
- [Kome odgovara dulji rad knjižnice?](../../analiza/HRV/pisanje/Knjiznica.md) donosi zamišljeni primjer istraživanja, članak, sažetak od 212 riječi i četiri provjere. Broj riječi računa se razdvajanjem po bjelinama.

Za izvoz u H27 i H28 upotrijebi `python alati/hrv_primjeri_pisanja.py`. Opcija `--provjeri` uspoređuje već izvezenu inačicu.

## Obnova

Iz korijena repozitorija pokreni uz Python, PyMuPDF, NumPy, Pillow i Tesseract. Zadana arhiva je `../izvori-skripti/objekti`. Za drugi put koristi `--arhiva`, a za obradu bez prepoznavanja slike `--bez-ocr`. Generiranje s OCR-om može trajati nekoliko minuta.

~~~sh
python alati/hrv_kljucevi.py
python alati/hrv_ljestvice.py
python alati/hrv_kontekst.py
python alati/hrv_obrasci.py
python alati/hrv_aktivne_veze.py
python alati/usporedi_poglavlja.py
python alati/napredak.py
~~~

Skript provjerava SHA-256 upotrijebljenog dokumenta i čuva jednu statusnu odluku po ulaznom ID-u. Rezultati se mogu ponoviti iz istih PDF-ova. Ni ključ ni tekst zadatka ne ulaze u izlazne artefakte.

## Kako čitati napredak

[Pregled rokova](Pregled-rokova.csv) razvrstava svaki aktivni ID u jednu skupinu. Puna veza obuhvaća potvrđenu ili ispravljenu dodjelu zadatka. Pisanje je izdvojeno čak i kad zadatak samo djelomično odgovara današnjemu obliku eseja. Stupac s ljestvicom znači da je pronađen odgovarajući povijesni dokument. Za oznaku „Otvoren ključ” izvor ne omogućuje potvrdu jednoga odgovora. Takve zadatke ne uključivati u automatsko bodovanje.

[Dokazi po ishodu](Ishodi-aplikacija.csv) odvajaju testne zadatke od uputa za pisanje. Jedan esej može imati više zahtjeva pa se brojke iz različitih redaka ne zbrajaju. Primjer ID vodi do obrazloženja i stranica u [pojedinačnim prosudbama](Provjerene-veze.csv). Broj nula ne dokazuje da zahtjev nema vježbu u skripti.

Za skenirane ključeve pojedinačne datoteke u [pregledu](../../analiza/HRV/pregled/) imaju prednost pred rezultatima OCR-a. Pri obnovi se provjeravaju identifikator, otisak izvorne datoteke i raspon stranica. To su tehničke kontrole, a prosudba čitljivosti ostaje urednička.

[Odluke NCVVO-a o priznavanju bodova](../../analiza/HRV/pregled/Bodovi.csv) imaju prednost pred oznakama na listu. Za 11 zadataka od 2012. do 2015. dodijeljen je bod svima. U 2014-IIB-72 oznaka na listu čitljiva je, ali je zbog tiskarske pogreške bod priznat svima. U 2015-IA-35 označene su sve kućice jer nije bio ponuđen točan odgovor. Pri uporabi zadataka za današnju vježbu ne određuj jedini točan odgovor iz takva lista.

## Stariji eseji i granice provjere

Za 18 ispitnih inačica iz 2010. do 2015. pronađeno je [26 ocjenjivačkih obrazaca](Obrasci-eseja.csv). Na prvoj stranici svakoga obrasca provjereni su redci kućica, uključujući nulu. U svim je slučajevima raspodjela 20, 6 i 14 bodova, ukupno 40. U starijoj skupini B ima raspodjelu 3 + 2 + 1 i C ima 4 + 5 + 5. Na novijim obrascima B ima 1 + 4 + 1 i C ima 4 + 6 + 2 + 2. Usporedba pokazuje zašto se i kod jednakoga ukupnog broja bodova opisi ne mogu prenositi između godina.

Za četiri zadatka iz prvoga roka 2011. izdvojeni su [izvorni opisi i adrese](Opisivaci-2011.csv). Službena objava za taj ispit potvrđuje dopušteno odstupanje od donje granice za 10 %. Povezani PDF-ovi nisu dostupni na arhivskim adresama. Upute o duljini i zbroj kućica ne zamjenjuju cjelovite ljestvice. Za ponovnu mrežnu provjeru pokreni `python alati/hrv_opisivaci.py`.

Za [višu razinu prvoga roka 2012.](Obrazlozenja-2012-IA.csv) povezane su i stranice službenih obrazloženja za 72 glavna broja, odnosno 80 testnih čestica uključujući dijelove skupina 51 i 52. Povijesna formulacija ishoda ne prenosi se automatski u 2027. Kod 16 čestica koje traže dodatne podatke o književnicima i djelima izvan navedenoga izbora veza je označena kao djelomična. Tumačenje nepoznatog teksta ostaje primjenjivo ako je za odgovor dovoljan tekst.
