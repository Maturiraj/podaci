# Fizika: analiza predmeta (nacrt, 26. 12. 2026.)

**Status:** nedovršen nacrt, spremljen da se ne izgubi. Još nije usklađen s [predloškom](https://github.com/Maturiraj/agent-ops/blob/main/docs/PLAN-PO-PREDMETIMA.md), a kostur ispita nije pregledan. Dovršava se kad ispiti fizike budu u bazi.

## 1. Izvori i stanje
- `podaci` grana `feat/rokovi-2027` (f5d13a6): `analiza/FIZ` (Katalog, Plan, `pregled/`), `predmeti/FIZ.md`.
- Katalog: 191 stavka (30 kataloških, 8 fizičke analize, 109 razrade, 44 preporučena pokusa). Plan: 32 poglavlja.
- Nova skripta (`skripte#30`): 36 lekcija u 6 modula, svaka sa zadatcima i kvizom, većina s formulama. Draft `skripte#91` dodaje 7 crteža.
- Ispit: prvi rok 7. 6. 2027., drugi 26. 8. 2027. (`predmeti/FIZ.md`).

## 2. Ispiti i teme
1219 redaka zadataka iz 64 datoteke (2010.–2026.), 1212 potvrđeno, 7 otvoreno. Od 2022.: 356. Jedan se zadatak broji u svakom poglavlju kojem je pridružen.

| Poglavlja plana | Svi rokovi | Od 2022. |
|---|---:|---:|
| Grafovi i mjerenje (02) | 120 | 35 |
| Newton i trenje (06) | 106 | 31 |
| Toplina, plin, termodinamika (13–15, zajednički broj) | 101 | 33–34 |
| Valovi i zvuk (23) | 94 | 30 |
| Indukcija (21) | 94 | 25 |
| Naboj i polje (16) | 88 | 29 |
| Rad i energija (08) | 87 | 25 |
| Titranje (22) | 87 | 22 |
| Strujni krugovi i snaga (18–19, zajednički) | 78 | 21 |
| Jezgra (29) | 73 | 22 |

Najrjeđe: svemir (30) 3, jedinice (01) 4, strujanje (12) 16, potencijal i kapacitet (17) 16.
Brojevi služe za redoslijed rada. Učeniku se ne prikazuju i ne pretvaraju se u „često na maturi”.

## 3. Ručna provjera 13 slabo pokrivenih stavki
Provjereno pretragom i čitanjem isječaka lekcija na grani `feat/fiz-crtezi`, ne čitanjem svih lekcija.

| Stavka | Zahtjev | Nalaz |
|---|---|---|
| D22-002 | rješavanje problema zakonima | pokriveno zadatcima u lekcijama |
| D22-004, D22-006 | povezivanje i raščlamba grafova | djelomično: postoji lekcija o grafovima, nema vježbe povezivanja grafova |
| D27-001, -002, -003 | vizualizacija, cilj, izbor podataka | djelomično: savjeti po zadatcima, nema zajedničkog postupka |
| D27-007 | vrednovanje rezultata | nedostaje (nisam našao procjenu smislenosti ni reda veličine) |
| D28-010 | graf izmjerenih veličina | pokriveno (Mjerenja, pogreške i grafovi) |
| D28-027 | trigonometrija | pokriveno kroz primjenu |
| D28-028 | logaritamske i eksponencijalne funkcije | nedostaje (samo poluraspad) |
| D29-013 | pokus: p i V pri stalnoj T | teorija postoji (izoterma), pokus nisam našao |
| D29-020 | pokus: protjecanje fluida | teorija postoji (kontinuitet, Bernoulli), pokus nisam našao |
| D30-004 | brzina zvuka odjekom | nedostaje |

Ostalih 41 preporučenih pokusa nisam ručno provjerio, a automatska usporedba po riječima tu nije pouzdana. To je prvi sljedeći posao.

## 4. Vanjski izvori (samo teme i ideje, bez preuzimanja teksta, zadataka i slika)
Pregledani su samo rezultati pretrage, ne sami sadržaji.

| Izvor | Čemu služi | Napomena |
|---|---|---|
| [Kurikulum Fizike (MZO)](https://mzo.gov.hr/UserDocsImages//dokumenti/Publikacije/Predmetni//Kurikulum%20nastavnog%20predmeta%20Fizika%20za%20osnovne%20skole%20i%20gimnazije.pdf) | ishodi po razredima, pokusi | službeno |
| [gradivo.hr](https://res.cloudinary.com/gradivo-hr/image/upload/v1737462033/kdrmmhzsp6sqhubmjw8p.pdf) | popis tema hrvatske besplatne skripte | prava nisu provjerena |
| [Repozitorij PMF-a](https://repozitorij.pmf.unizg.hr/islandora/object/pmf:12497/datastream/PDF/view) | radovi o teškoćama učenika na maturi | pročitati prije tvrdnji o čestim pogreškama |
| [OpenStax College Physics 2e](https://openstax.org/books/college-physics-2e/pages/preface) | redoslijed tema, strategije rješavanja | CC BY 4.0 |
| [PhET](https://phet.colorado.edu/mn/licensing/html) | ideje za simulacije | uvjeti za komercijalnu uporabu nisu jednoznačni; raditi vlastite |
| [The Physics Classroom](https://direct.physicsclassroom.com/Class/index.cfm) | grafovi i vektori korak po korak | samo ideje |

## 5. Posebni dijelovi fizike (prijedlog, redom)
1. **Grafovi:** jedan dio za nagib, površinu i povezivanje grafova (s,t – v,t – a,t), s vlastitim zadatcima. Najjači razlog: 120 zadataka uz poglavlje 02.
2. **Postupak po koracima:** skica, poznato i traženo, zakon, SI, račun, provjera jedinice i reda veličine. Zatvara D27.
3. **Mjerne jedinice:** mali pretvarač s prikazom postupka i provjera dimenzija.
4. **Pokusi:** kratka kartica (što se mjeri, tablica, graf, izvor pogreške), prvo za p–V, fluide i odjek.
5. **Formule i kalkulator:** formula sa značenjem i jedinicama svake veličine; račun tek nakon učenikova pokušaja. Službeni popis formula provjeriti prema katalogu.
6. **Vektori:** zbrajanje i rastavljanje povlačenjem, uz statični prikaz.
7. **Simulacije:** male i vlastite (kosi hitac, strujni krug, val, leća), svaka sa statičnom zamjenom. Stare skripte nemaju simulacija (20 `canvas` elemenata su štoperice).

Matematički dodatak za D28-028 (eksponencijalna i logaritamska funkcija) ide uz radioaktivnost.
