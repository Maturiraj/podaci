# Zajednička lokalna provjera skripti

Polazište je [app 996ac36](https://github.com/Maturiraj/app/commit/996ac36078ef971688a7e331952de9c1ef24cd6d) sa zaključanim verzijama svih ostalih modula. Odvojena radna kopija skripti obuhvatila je sljedeće izmjene.

| Prijedlog | Revizija | Opseg |
|---|---|---|
| [15](https://github.com/Maturiraj/skripte/pull/15) | 75cb4e1 | Hrvatski i vježbe |
| [17](https://github.com/Maturiraj/skripte/pull/17) | 6d3d8f3 | Izbor šest eseja, uključuje 15 |
| [16](https://github.com/Maturiraj/skripte/pull/16) | 2de9610 | Matematika i Engleski |
| [18](https://github.com/Maturiraj/skripte/pull/18) | c77ec54 | Kemija |

Na reviziju 17 primijenjene su razlike 16 i 18 prema c57b9b5. Dobiveno stablo Git ima identifikator `7fc2a6466c0cd00bab75b337f01755c778a09205`. Provjerena je podudarnost svih 93 promijenjenih datoteka sa sastavljenom lokalnom aplikacijom. Prošlo je 67 testova u pet datoteka i provjera izloženosti ključeva.

## Chromium, širine 375 i 1280 px

- [Hrvatski](../alati/hrv_preglednik.cjs) obuhvaća 206 vježbi i 65 zahtjeva. [Pisanje](../alati/hrv_eseji_preglednik.cjs) obuhvaća šest eseja s provjerama. [Kemija](../alati/kem_preglednik.cjs) obuhvaća pet poglavlja, 12 primjera i 15 pitanja. Te provjere izvršene su s početnom revizijom 16 a931a8c, prije posljednjih promjena u Matematici.
- [Matematika i Engleski](../alati/upute_preglednik.cjs) ponovno su provjereni uz reviziju 16 2de9610. Na objema širinama provjereni su trajanje, broj zadataka i ukupni bodovi A i B, zbroj 60/60 na A, A P00A, P18–P20 s otvaranjem kviza i povratnom informacijom nakon odgovora te B P02 i P16. Za Engleski provjereni su A10, A14 te svih pet odgovora u B11 uz simuliranu nedostupnost sinteze govora.
- Nije provjerena kvaliteta stvarnoga glasa, prijavljen korisnik, sinkronizacija s oblakom ni fizički mobitel. Ovo je lokalna provjera u razvojnome načinu. Objava i provjera produkcije čekaju odobrenje odgovarajućega izdanja.
