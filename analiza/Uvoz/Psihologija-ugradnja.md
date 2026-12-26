# Psihologija · Ps11

[PR 11](https://github.com/Maturiraj/skripte/pull/11) zadržava deset modula i 28 poglavlja. U trećem modulu, u poglavlju o operantnom i socijalnom učenju, dodana je matrica 2 × 2 za promjenu učestalosti ponašanja te dodavanje i uklanjanje podražaja. Primjer oduzimanja tableta pokazuje zašto treba znati što se dogodilo s ponašanjem. Primjer pohvale koju učenica doživljava neugodno provjerava razliku između namjere i učinka. Datum prvog roka je 11. lipnja 2027. u 9 sati.

[Provjera prikaza](../../alati/psi_preglednik.cjs) na 375 i 1280 px prošla je kroz oba riješena zadatka i pet pitanja kviza. Prošla su 162 testa područja skripti. Šira provjera prijavila je deset novih datoteka nastavnih kvizova u sigurnosnom popisu. Prije produkcije potrebni su rješavanje prijave i nastavnički pregled.

## Revizija na 908c243

[85 veza za 54 zahtjeva](../PSI/Lekcije-PR11.csv) upućuju na lekcije, primjere u zadacima, postupke (T) ili obrazloženja kviza (Q) u PR-u. Broj u oznaci vježbe vrijedi unutar stvarnog poglavlja. Stupac Plan upućuje na izvorni plan, koji ima drukčiju numeraciju. U [bilješkama](../PSI/Pregled-PR11.txt) prvi broj označava redni broj poglavlja, drugi odjeljak teorije (0 za sažetak obveznih pojmova). Ponoviti s kopijom skripti na navedenom commitu pomoću `python alati/psi_lekcije.py ../psizip27`.

Veze uključuju i najbliži djelomični primjer. One nisu potvrda cjelovitosti. U drugom prolazu dopunjene su vježbe za nacrt istraživanja (A7), razvoj ličnosti (B18), selektivnu percepciju (C5) i obilježja grupe (C11). Slijede usporedbe modela inteligencije i teorija ličnosti te primjena rezultata istraživanja pri odupiranju pritisku.

Ispravljeni su tumačenje IQ-a, primjena dobnih normi i utjecaj jezika na rezultat. Provjerena je podjela iz zadatka 43 drugog roka 2026. U lokalnom sastavu s ispiti #8 d3d7c6f prošlo je 389 testova skripti i sigurnosti. Provjera izvornog stabla Psihologije ostala je na 235 pogodaka unutar odobrenog popisa. Na obje širine svih 12 zadataka i 27 pitanja u šest poglavlja prošlo je bez vodoravnog prelijevanja i pogrešaka stranice. To nije provjera produkcije.

[GitHub na 908c243](https://github.com/Maturiraj/skripte/actions/runs/51923143587/job/160534940078) prijavio je 2876 prolaza i jedan pad zbog nedostajuće stavke sigurnosnog popisa u sastavu bez dopune iz [ispiti #8](https://github.com/Maturiraj/ispiti/pull/8). Zaseban lokalni sastav aplikacije 996ac36 s oba PR-a ima drukčiji broj testova. U prvom pokretanju 2874 testa prošla su, a test samostalnog prikaza sociologije nakon 250 ms zatekao je prazan prikaz. Bez izmjena koda prošlo je svih šest testova te datoteke pa svih 2875 testova ponovljenog punog skupa. Provjeriti vremenski osjetljiv test ako se ponovi. Za spajanje i dalje treba zelena provjera na odgovarajućem sastavu.
