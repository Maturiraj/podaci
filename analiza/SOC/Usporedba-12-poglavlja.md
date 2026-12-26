# Sociologija: 12 spojenih poglavlja prema katalogu

Izvor: `skripte` main. Potpuna tablica: [Usporedba-12-poglavlja.csv](Usporedba-12-poglavlja.csv). Kandidati alata: [Pokrivenost-kandidati.csv](Pokrivenost-kandidati.csv).

## Nalaz
- 60 stavki: **22 puno**, **35 djelomično**, **3 nema** (SOC-10-014, SOC-10-023, SOC-11-024).
- „Puno” znači objašnjenje, primjer i pitanje s obrazloženjem. Ocjenu je dao model; alat samo nalazi kandidate po korijenima riječi i strog je, pa se njegove brojke razlikuju.
- Najviše viška: siromaštvo, obrazovanje, religija i ideologija, rad i ekonomija, urbanizacija i demografija. Katalog 2027. ih ne traži kao zasebne ishode. Institucije (11-015, 11-019) traži, pa ih ne treba brisati bez traga.
- Katalog navodi samo obrazovne ishode, bez popisa autora i pojmova.

## Prijedlog nove podjele (15 poglavlja i priprema za ispit)
Svaka stavka je u točno jednom poglavlju. S = spojeno poglavlje na mainu, D = dopunsko (#75, #84).

| # | Poglavlje | Stavke (SOC-) | Građa |
|---|---|---|---|
| 1 | Sociološki pogled i imaginacija | 09-001 09-002 | S01 |
| 2 | Znanost, metode i etape istraživanja | 09-003 09-004 09-005 | S02, D01 |
| 3 | Teorijske perspektive i klasici | 09-011 09-012 09-013 | S01 |
| 4 | Društva, promjena i razine analize | 09-006 09-007 09-008 09-009 11-014 11-018 | S03, D02 |
| 5 | Kultura, norme, vrijednosti i supkulture | 09-010 10-001 10-002 10-003 11-002 | S04, D03 |
| 6 | Devijantnost i društvena kontrola | 10-004 10-005 10-006 | S04, D11 |
| 7 | Nejednakost, stratifikacija i pokretljivost | 10-007 10-008 10-009 10-010 | S06, S07 |
| 8 | Identitet | 10-011 10-012 10-013 10-014 | S05, D04, D05 |
| 9 | Obitelj, uloge i promjene | 10-015 10-016 10-017 10-018 10-019 10-020 | S08, D06 |
| 10 | Brak i životni stilovi | 10-021 10-022 10-023 | S08, D05 |
| 11 | Djelovanje, interakcija i grupe | 11-001 11-003 11-004 | S05, D07 |
| 12 | Kolektivno ponašanje i pokreti | 11-005 11-006 11-007 | S12, D08 |
| 13 | Socijalizacija | 11-008 11-009 11-010 11-011 | S05, D09 |
| 14 | Struktura, položaji, uloge i institucije | 11-012 11-013 11-015 11-016 11-017 11-019 11-020 | S05, S09–S11, D10, D11 |
| 15 | Globalizacija, kultura, tehnologija i zdravlje | 11-021 11-022 11-023 11-024 | S11, D12 |
| 16 | Priprema za ispit: zadatci uz tekst i grafikon | bez vlastitih stavki | novo |

Višak se seli u neobvezni dio „Za one koji žele više”, ne briše se. Skripta se ne mijenja dok vlasnik ne odobri.

## Alat
`python alati/tragovi_ishoda.py SOC [--repo ../skripte] [--ref origin/main]` radi za svaki predmet koji ima `analiza/<PREDMET>/Katalog.csv`.
