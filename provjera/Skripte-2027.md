# Zajednička lokalna provjera skripti

Polazište je [app 996ac36](https://github.com/Maturiraj/app/commit/996ac36078ef971688a7e331952de9c1ef24cd6d) sa zaključanim verzijama svih ostalih modula. Odvojena radna kopija skripti obuhvatila je sljedeće izmjene.

| Prijedlog | Revizija | Opseg |
|---|---|---|
| [15](https://github.com/Maturiraj/skripte/pull/15) | 75cb4e1 | Hrvatski i vježbe |
| [17](https://github.com/Maturiraj/skripte/pull/17) | 6d3d8f3 | Izbor šest eseja, uključuje 15 |
| [16](https://github.com/Maturiraj/skripte/pull/16) | 960b9ae | Matematika i Engleski |
| [18](https://github.com/Maturiraj/skripte/pull/18) | c77ec54 | Kemija |

Na reviziju 17 primijenjene su razlike 16 i 18 prema c57b9b5. Revizija 16 uključuje izmjene glavne grane iz 03ac15f. Dobiveno stablo Git ima identifikator `64a5d6e2712a5f6ae226283530bd310f41d8024a`. Provjerena je podudarnost svih 93 promijenjenih datoteka sa sastavljenom lokalnom aplikacijom. Prošlo je 67 testova u pet datoteka i provjera izloženosti ključeva.

## Chromium, širine 375 i 1280 px

- [Hrvatski](../alati/hrv_preglednik.cjs) obuhvaća 206 vježbi i 65 zahtjeva. [Pisanje](../alati/hrv_eseji_preglednik.cjs) obuhvaća šest eseja s provjerama. [Kemija](../alati/kem_preglednik.cjs) obuhvaća pet poglavlja, 12 primjera i 15 pitanja. Sve su tri provjere ponovljene nakon usklađivanja s PR-om 19.
- [Matematika i Engleski](../alati/upute_preglednik.cjs) ponovno su provjereni uz reviziju 16 960b9ae. Na objema širinama provjereni su trajanje, broj zadataka i ukupni bodovi A i B, zbroj 60/60 na A, A P00A, P18–P20 s otvaranjem kviza i povratnom informacijom nakon odgovora te B P02 i P16. Za Engleski provjereni su A10, A14 te svih pet odgovora u B11 uz simuliranu nedostupnost sinteze govora.
- Nije provjerena kvaliteta stvarnoga glasa, prijavljen korisnik, sinkronizacija s oblakom ni fizički mobitel. Ovo je lokalna provjera u razvojnome načinu. Rezultati naknadne provjere izdanja 54 navedeni su na kraju.

## Stanje nakon spajanja u modulu

GitHub bilježi spajanje prijedloga 15–19. Stablo modula [00288b0](https://github.com/Maturiraj/skripte/commit/00288b01bacfe01af4d2b8ba6da42774b2e4d9a8) podudara se s gore navedenim lokalnim stablom. [App PR 54](https://github.com/Maturiraj/app/pull/54) zaključava tu verziju na reviziji f6b6e36. Ponovljena provjera bez lokalnog preklapanja modula sastavila je 1491 datoteku, potvrdila vlasništvo, 67 testova i skeniranje ključeva.

## Odvojena nadogradnja Hrvatskoga

[PR 22](https://github.com/Maturiraj/skripte/pull/22) na 39c7e03 dodaje [88 dopuna](../analiza/HRV/revizija/Kurikulum.csv). Učenik na istoj stranici vidi članak i tablicu u D13-019 te obje priče u D13-026. Uz Hamletovu dvojbu u D14-010 nalazi se zasebna kratka autorska objava za usporedbu. Za rad s pojedinim djelima i dalje je potrebno vlastito izdanje, a za provjeru leksika rječnik.

Na stablu `c5d2a06c72358f4e206a4a8f6ef21f2eddfce5c5` prošlo je svih 70 testova i pregled ključeva. U Chromiumu su na 375 i 1280 px otvorene sve vježbe (206), prikazane sve 153 upute i odgovori te provjerena obnova nacrta nakon osvježavanja u odabranim poglavljima. Broj 153 uključuje 65 ispitnih stavki, 40 kurikulumskih ishoda, 21 vježbu čitanja djela, 21 vježbu argumentacije i 6 stavki godišnjeg izbora. To nije broj različitih djela ili potvrda iscrpnosti sadržaja.

Za obnovu usporedbe u grani PR-a 22 pokrenuti iz podaci uz lokalno dostupne repozitorije i poslužitelj.

```sh
f=../kurikulum27/app/skripte/data/hrv-components/vjezbe2027.json
python alati/hrv_kurikulum.py --provjeri "$f"
PORT=3340 node alati/hrv_preglednik.cjs "$f"
```

## Produkcijska provjera izdanja 54

[App #54](https://github.com/Maturiraj/app/pull/54) spojen je nakon odobrenja u [8872ca3](https://github.com/Maturiraj/app/commit/8872ca32851832953863bf200b3b1e1c427adc0a). [Provjera maina](https://github.com/Maturiraj/app/actions/runs/51913710287) je prošla. Zaključani modul skripti je `00288b01bacfe01af4d2b8ba6da42774b2e4d9a8`. Zasebno odobreni PR 22 je u [mainu modula](https://github.com/Maturiraj/skripte/commit/0e821ac20b7164032225894dbdec3614968f7f09). Njegovih 88 dodatnih uputa čeka zasebno izdanje aplikacije.

Vercel je za produkcijsku objavu `dpl_8namtmoaL1mZ5QxitNwb7aoNMQ4Y` vratio puni SHA izdanja 54 i stanje READY. Nakon promocije provjerena je veza javne domene s tom objavom. Anonimni dohvat na [maturiraj.vercel.app](https://maturiraj.vercel.app/skripte?sub=hrv) i izravna adresa objave vraćaju isti identifikator izgradnje `Pnx2pPdZFysy3ddQELjHZ`. Za četiri upita sub=hrv, mat, eng i kem dobiven je HTTP 200. Za maturiraj.hr nije potvrđena povezanost s ovim projektom.

U Chromiumu su za obje širine, 375 i 1280 px, na javnom izdanju ponovljene četiri gornje provjere. Otvoreno je svih 206 vježbi Hrvatskog, provjereno 65 uputa, čuvanje unosa nakon osvježavanja i šest oglednih eseja. Prošli su navedeni primjeri Matematike i Engleskog te pet poglavlja Kemije bez vodoravnog preljeva. To ne potvrđuje cijeli katalog ni reprodukciju glasom na uređaju koji ima instaliran glas.
