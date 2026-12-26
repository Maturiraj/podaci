# [Provjera PR-a 8](https://github.com/Maturiraj/ispiti/pull/8) · d3d7c6f

## Opseg odobrenja

Vlasnik je odobrio 21 datoteku nastavnih kvizova. Prag svake datoteke izmjeren je skenerom uz postojeći popis ključeva.

| Skripta | Verzija | Datoteke | Pogodci |
| --- | --- | ---: | ---: |
| skripte #7 Povijest | c72e75f | 5 | 313 |
| skripte #30 Fizika | 0b0988c | 6 | 317 |
| skripte #11 Psihologija | 0b24574 | 10 | 235 |

U odnosu na main dodano je 865 pogodaka, ukupno 43 115 u 194 datoteke. Sačuvani su pragovi svih ranijih 173 datoteka, popis ključeva i pravila za ispite i simulatore. ADR-001 §6 bilježi opseg odobrenja.

## Provjera

- U sastavu s Fizikom prošao je i cijeli skup od 2869 testova aplikacije u 170 datoteka.
- Zasebni lokalni sastavi aplikacije s ovom granom i navedenim verzijama skripti prošli su testove skripti i sigurnosti. Povijest 349/349, Fizika 383/383, Psihologija 388/388.
- U sva tri sastava skener je prošao provjere izolacije uvoza, broja pogodaka i javnih podataka ispita.
- U memoriji je za svaku od 21 datoteke simuliran jedan dodatni pogodak i zasebno je provjerena nova datoteka. Skener je odbio svih 22 prekoračenja.

## Integracija

Nakon zasebnog odobrenja spajanja ovog PR-a treba u aplikaciji zaključati novu verziju modula ispiti i ponovno provjeriti tri PR-a skripti s tom verzijom.

[Obje GitHub provjere](https://github.com/Maturiraj/ispiti/actions/runs/51918081927) prošle su na d3d7c6f. Dodatne lokalne provjere koristile su aplikaciju f6b6e36.
