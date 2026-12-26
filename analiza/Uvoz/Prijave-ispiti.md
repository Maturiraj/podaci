# Provjera 19 prijava za simulatore

Pregledano je svih 19 prijava. Svaka je uspoređena s knjižicom i ključem NCVVO-a. U svih 19 pronađena je greška u prikazu, ocjenjivanju ili referentnom odgovoru. U tablicama su zasebno navedeni status svake stavke i brojevi stranica PDF-a.

| Skupina | Potvrđeno i ispravljeno | Nije greška | Pojedinačni nalazi |
|---|---:|---:|---|
| Matematika A | 5 | 0 | [Knjižice, ključevi i stranice](MAT-A-provjera.md) |
| Matematika B | 12 | 0 | [Knjižice, ključevi i stranice](MAT-B-provjera.md) |
| Engleski A i Sociologija | 2 | 0 | [Knjižice, ključevi i stranice](ENG-SOC-provjera.md) |
| **Ukupno** | **19** | **0** | |

U Matematici B oznake u ključu već su odgovarale izvornicima. Problemi su nastali pri prijepisu. U Engleskom se jezično očekivanje i službeno bodovanje razlikuju. Simulator slijedi objavljeni ključ. Za Sociologiju je zadržana ručna procjena.

## Predaja i provjere

- [sadrzaj #5](https://github.com/Maturiraj/sadrzaj/pull/5) obuhvaća 17 matematičkih zadataka i jedan iz Sociologije.
- [ispiti #13](https://github.com/Maturiraj/ispiti/pull/13) i [sadrzaj #6](https://github.com/Maturiraj/sadrzaj/pull/6) čine povezanu izmjenu Engleskog. Prvi mijenja izvor, drugi izlaz generatora. Zajedno ih treba zaključati u aplikaciji.
- Na prvom lokalnom pokretanju 2469 testova prošlo je i jedan je pao jer stari izvor nije odgovarao novom zapisu. Nakon dopune izvora generator je obnovio 70 ispita s 3009 pitanja, a ciljna datoteka bila je bajt po bajt jednaka predanoj. Na zajedničkom sastavu svih 19 popravaka prošlo je 2470 testova u 126 datoteka i provjera zaštite ključeva bez povećanja dopuštenih iznimaka. Pojedinačne provjere u kojima je drugi modul na staroj verziji nisu dokaz za zajednički sastav.

Izmjene još nisu spojene ni objavljene. Popis se odnosi na dostavljene prijave, a ne na potpunu provjeru svih povijesnih zadataka.

Na GitHubu je prošao PR 5. Na pojedinačnim provjerama PR-ova 13 i 6 palo je točno jedno uspoređivanje izvora s generiranim zapisom za isti zadatak. Drugi par PR-ova [ispiti 14](https://github.com/Maturiraj/ispiti/pull/14) i [sadrzaj 7](https://github.com/Maturiraj/sadrzaj/pull/7) naknadno je zahvatio iste datoteke. Prije spajanja treba usporediti izmjene i izabrati jedinstven izvor za objavu.

## Usporedba preklapanja

Usporedba verzija `sadrzaj` #5 (b6523bf) i #6 (f21894e) te `ispiti` #13 (a2c06f7) s verzijama `sadrzaj` #7 (38ff1a5) i `ispiti` #14 (8f9477e) pokazala je isto bodovanje svih 19 zajedničkih zadataka. U matematičkim zadatcima razlikuju se zapis brojeva i potencija, razmaci, dvije formulacije pitanja i obrazloženja. U Engleskom se razlikuje obrazloženje. Ispravak Sociologije je jednak. Pri integraciji treba odabrati samo jednu verziju svakoga preklopljenog zadatka i ponovno usporediti izvor s izlazom generatora. Dodatnih 11 prijava iz #7 nije obuhvaćeno ovom usporedbom.
