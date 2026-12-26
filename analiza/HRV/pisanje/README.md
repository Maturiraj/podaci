# Hrvatski · pisanje za 2026./2027.

[PR 15](https://github.com/Maturiraj/skripte/pull/15) sadrži primjer za Hamleta i [članak sa sažetkom od 212 riječi](Knjiznica.md). [PR 17](https://github.com/Maturiraj/skripte/pull/17) dodaje ostalih pet eseja i odabir primjera u H27. Za usporedbu s ranijim nalazom 11 pogledati [regresijsku provjeru](../revizija/Nalazi-PR15.csv).

| Godišnja stavka | Riječi | Što učenik treba pokazati |
|---|---:|---|
| [Camus · Stranac](Stranac.md) | 516 | Usporediti doživljaj događaja i njegovu rekonstrukciju tijekom suđenja. |
| [Dostojevski · Zločin i kazna](Zlocin.md) | 502 | Suočiti teoriju o iznimnim ljudima s postupcima glavnog lika. |
| [Držić · Novela od Stanca](Stanac.md) | 507 | Objasniti kako se gradi komika pomoću različitog znanja publike i lika. |
| [Matoš · tri novele](Matos.md) | 491 | Povezati detalj iz ranijega prizora s raspletom u svakoj noveli. |
| [Shakespeare · Hamlet](Hamlet.md) | 494 | Protumačiti kako gluma služi provjeri tvrdnji i što ograničava zaključivanje. |
| [Šimić · izbor iz poezije](Simic.md) | 470 | Povezati prijelom stiha i djelovanje lika u Opomeni i Zapuštenoj. |

Učenik dobiva uputu za čitanje, ogledni rad i četiri pitanja s objašnjenjima. Broj riječi računa se razdvajanjem po bjelinama. Za cijele prizore i pjesme učenik koristi svoje izdanje. Materijali su autorska vježba. Pitanja nisu predviđanje teme, a za službene upute i kriterije vrijedi [katalog NCVVO-a](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=26).

## Provjera dopune

Na [reviziji 6d3d8f3](https://github.com/Maturiraj/skripte/commit/6d3d8f3a57f7d06680e7087717530362167e32fb) prošlo je 55 testova modula. U lokalnom Chromiumu na širinama 375 i 1280 provjereni su otvaranje, vidljiv fokus tipkovnice, svih šest tekstova i svih 24 odgovora. Provjera zahtijeva Playwright, Chromium i lokalno sastavljen modul na portu 3337. Staza u naredbama odgovara zasebnoj radnoj kopiji dopune.

```sh
primjeri=../eseji27/app/skripte/data/hrv-components/primjeriPisanja.json
python alati/hrv_primjeri_pisanja.py --sva-djela --provjeri --izlaz "$primjeri"
node alati/hrv_eseji_preglednik.cjs "$primjeri"
```

Za obnovu izvoza izostaviti opciju `--provjeri`. Redovna provjera ranije grane PR-a 15 ostaje odvojena.
