# Kemija · opseg prve revizije

[Usporedba s katalogom](Revizija.csv) prati 106 kataloških stavki i 17 naslova pokusa. U pet dostupnih poglavlja pronađen je povezan sadržaj za 22 stavke. Preostalih 101 nema zasebnu obradu u tom modulu. Drugi do osmi modul zasad imaju samo najave. Brojevi poglavlja plana i redoslijed u aplikaciji razlikuju se pa svaki dokaz vodi na konkretne retke izvornog koda.

[PR 18](https://github.com/Maturiraj/skripte/pull/18) ispravlja pogreške u računu relativne atomske mase klora, razlikovanju energije orbitala i redoslijeda popunjavanja, usporedbi elektronegativnosti i afiniteta te polarnosti veza i molekula. Učenik na primjeru Cl⁻ i Ar provjerava broj elektrona i razlikuje ga od broja protona.

## Lokalna provjera c77ec54

U sastavljenoj aplikaciji prošlo je 50 testova za skripte i provjera izloženosti ključeva. [Provjera u Chromiumu](../../alati/kem_preglednik.cjs) na 375 i 1280 px otvorila je svih 12 rješenja te za svih 15 pitanja odabrala predviđen odgovor i provjerila prikaz objašnjenja. Nije bilo iznimki stranice ni vodoravnog prelijevanja dokumenta. Ponoviti uz lokalni poslužitelj na priključku 3338 i Playwright dostupan Nodeu.

```sh
python alati/kem_revizija.py
node alati/kem_preglednik.cjs ../skripte/app/skripte/data/kem/modules.js
```

Ove provjere ne potvrđuju sve distraktore, sve uvjete kataloga ni produkciju. Sljedeći su koraci dopuna navedenih vježbi i izrada nedostajućih cjelina prema planu.
