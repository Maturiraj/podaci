# Sociologija nakon PR-a 25

[PR 27](https://github.com/Maturiraj/skripte/pull/27) polazi od spojenog [PR-a 25](https://github.com/Maturiraj/skripte/pull/25). Provjerena je revizija `1e45c91f5bc519cb279afcead14cb29550a94d50`. [GitHubove provjere](https://github.com/Maturiraj/skripte/pull/27/checks) odnose se na posljednju reviziju. Izdanje 54 aplikacije zaključano je na stariju verziju.

## Sadržaj

- [Hrvatska enciklopedija](https://www.enciklopedija.hr/clanak/demografska-tranzicija) i [grafikon LZMK-a](https://enciklopedija.hr/slike/he/slike/Demografska_tranzicija.jpg) razlikuju predtranzicijsku, tranzicijsku i posttranzicijsku etapu razvoja stanovništva. To je trodijelna podjela korištena u S01, S03 i S12. Hrvatska ulazi u treću etapu tijekom 1980-ih. Prirodni pad ovisi o broju živorođenih i umrlih. Za ukupnu promjenu stanovništva valja pribrojiti migracijski saldo. Broj djece po ženi nije stopa nataliteta.
- Broj etapa ne pripisujemo [katalogu 2026./2027.](https://www.ncvvo.hr/wp-content/uploads/2026/09/SOC-2027.pdf). Zadržane su izolacija i pohrana iz spojenog PR-a 28. Njegovu podjelu s dodatnom fazom zamijenila je podjela iz grafikona LZMK-a.
- S01 ima jednu glavnu tablicu i 70 pojmova. U S02–S12 su ostali primjeri za pojedinu temu. Gumb nakon kontrolne liste vodi na pretraživi pojmovnik S01.

## Provjera i granice nalaza

[Chromium](../../alati/soc_preglednik.cjs) je na 375 i 1280 px otvorio po 97 kartica kroz 12 poglavlja. Provjereni su lokalni Instrument Sans i DM Serif Display na hrvatskim znakovima, inicijalizacija kviza, aktivni sadržaj kartica, pretraga iz S12 i širina dokumenta. U okvirima nije bilo zahtjeva za Google Fonts. Lokalno je prošlo 119 testova modula. Generator je u skripte pod scripts/skripta-prompts/sociologija-emit.mjs i uvozi sociologija-2027.mjs.

[Prijedlozi za 60 kataloških stavki](Poglavlja-PR27.csv) zadržavaju zasebno numeriranje plana od 29 cjelina. Izravne poveznice odnose se na 12 dostupnih poglavlja kandidata. [Python](../../alati/soc_poglavlja.py) pronalazi trag unutar odabranog poglavlja, uključujući interaktivni grafički prikaz kolektivnog ponašanja u S12. Trag treba sadržajno provjeriti uz primjer, vježbu i obrazloženo rješenje. [Izvorna revizija S01](Revizija.md) ostaje povijesni presjek.
