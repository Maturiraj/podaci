# Provjera dviju prijava o ispitnim podatcima

**Dva zadatka pregledana i dva ispravljena.** Otvorio sam stranice obiju knjižica i obaju ključeva te potvrdio da PDF-ovi iz trenutačno dostupnih paketa NCVVO-a imaju iste SHA-256 sažetke kao lokalni arhivski primjerci.

| Zadatak | Status | Dokaz i izmjena |
| --- | --- | --- |
| Engleski A, 2023. II, čitanje 26 (D-S060) | Potvrđeno i ispravljeno | Knjižica str. 12 daje rečenicu, a str. 13 nudi četiri mogućnosti istim redoslijedom kao simulator. Objavljeni ključ na str. 1 razlikuje se od dotadašnjeg bodovanja u simulatoru. Aktivna arhivska stranica uz taj paket ne navodi ispravak. Simulator sada boduje prema objavljenom ključu, a obrazloženje dostupno uz ključ opisuje razliku u odnosu na uobičajenu jezičnu uporabu. [Paket NCVVO-a](https://www.ncvvo.hr/wp-content/uploads/2023/08/ENGA23jesen.zip) · [Arhivska stranica](https://www.ncvvo.hr/drzavna-matura-2022-2023-drugi-rok/) |
| Sociologija, 2018. II, 35.2 (D-S032) | Potvrđeno i ispravljeno | Tekst je na str. 22 knjižice, a 35.2 je pitanje kratkog odgovora za jedan bod na str. 23. Ključ na str. 8 navodi jedan precizan pojam. Simulator je prikazivao prošireni odgovor s nekoliko pojmova. Referentni odgovor sada slijedi objavljeni ključ, a čestica se i dalje provjerava ručno. [Paket NCVVO-a](https://www.ncvvo.hr/wp-content/uploads/2018/08/SOC18jesen.zip) · [Arhivska stranica](https://www.ncvvo.hr/drzavna-matura-2017-2018-jesenski-rok/) |

## SHA-256 službenih PDF-ova

| Zadatak | Knjižica | Ključ |
| --- | --- | --- |
| ENG-A-2023-II-R26 | `1851a59c226a58f5891f539c45cbce80f60af75fd5bc700f7d5838e40ae14e19` | `4b18ba12bc4ba037912e46e2a01e3dbbee0c6ff5f02bb5fe3998536038f64f55` |
| SOC-2018-II-P35.2 | `2eee31afe21ac52630293be761c977cd0291f32ff0ed7fa7299a1a7788457a55` | `52102192c7a7cd6f80ec987b890bae2912f8a0d6c514c5e627126dc5fda1eb08` |

## Provjera simulatora

Zasebni Engleski simulator u modulu `ispiti` učitava ispit iz istog spremišta modula `sadrzaj`. Lokalna provjera preko aktivnih adaptera učitala je oba javna ispita i oba spremišta rješenja. Za Engleski je isprobala sve četiri mogućnosti i potvrdila da bod donosi samo ona iz objavljenog ključa. Za Sociologiju je potvrdila službeni model odgovora i da čestica ostaje izuzeta iz automatske ocjene. Za oba pitanja provjereno je da javni JSON nema polje rješenja. Provjera je izvršena lokalno kroz adaptere, bez prijave putem preglednika.

Izvor generatora za Engleski usklađen je u modulu ispiti, u lib/engleski-simulator/exams.js. Podatci su u datotekama `lib/data/eng/secrets/vis_2023_jesen.json` i `lib/data/soc/secrets/2018_jesen.json` u modulu `sadrzaj`.
