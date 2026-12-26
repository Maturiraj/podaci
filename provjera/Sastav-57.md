# Lokalna provjera pet izmjena na osnovi app #57

Na [app d618c16](https://github.com/Maturiraj/app/commit/d618c162d62e524820da7928f828ad3cd3c04cc5) aplikacija redovito preuzima skripte f4535a4. U zasebnoj radnoj kopiji isprobane su sljedeće izmjene zajedno.

| Skripte | Verzija | Predmet provjere |
|---|---|---|
| [#27](https://github.com/Maturiraj/skripte/pull/27) | 1e45c91 | Sociologija, fontovi i sadržaj |
| [#32](https://github.com/Maturiraj/skripte/pull/32) | 417ad69 | Poveznice unutar poglavlja Hrvatskog |
| [#33](https://github.com/Maturiraj/skripte/pull/33) | 7409a3e | Primjena na šest novih primjera |
| [#34](https://github.com/Maturiraj/skripte/pull/34) | 6ed22a2 | Očuvanje prikaza pri učitavanju plana iz računa |
| [#35](https://github.com/Maturiraj/skripte/pull/35) | 2daa9a2 | Napredak i razine Matematike |

Stablo probnog modula bilo je `6289716d3ae562d74ac99fc8877c1b23e94e6f14`. Za ponavljanje uzeti zasebnu kopiju skripti na 7409a3e. Primijeniti razlike od f4535a4 do 417ad69, zatim do 6ed22a2, 2daa9a2 i 1e45c91. Svaka razlika računa se prema f4535a4. Provjeriti otisak stabla i u zasebnoj aplikaciji sastaviti modul pomoću `node scripts/integration/sastavi.mjs --prepisi --modul skripte=/put/do/probne/kopije`.

Prošlo je svih 2.844 testova u 170 datoteka putem `node scripts/integration/provjera.mjs`. Skener `node scripts/security/exam-secret-scan.mjs` prošao je provjere uvoza, ranijih pragova i javnih podataka ispita. U sastavu je provjerena podudarnost pet ključnih datoteka s probnim modulom. Nije promijenjen sigurnosni popis.

To je lokalna integracijska provjera. Sam app #57 ne sadrži navedenih pet izmjena. Nakon odobrenja i spajanja modula treba ažurirati zaključanu verziju u aplikaciji, ponoviti provjere i prije objave dobiti odobrenje za točno izdanje. Nisu korišteni stvarni Standard i Pro računi.

U dodatnom lokalnom sastavu istih pet izmjena uz [ispiti #8](https://github.com/Maturiraj/ispiti/pull/8) na d3d7c6f prošlo je svih 358 testova skripti i sigurnosti te sva tri sloja skenera. Ovaj uži prolaz nije ponavljanje svih 2.844 testova. Skripte Povijesti, Fizike i Psihologije provjerene su [zasebno](../analiza/Uvoz/Provjera-kvizova-PR8.md).
