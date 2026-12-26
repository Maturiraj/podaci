# Matematika · napredak u kvizu

[PR 35](https://github.com/Maturiraj/skripte/pull/35) · [izmjena 2daa9a2](https://github.com/Maturiraj/skripte/commit/2daa9a270064b358a212b3dc22b1925a70df55ef)

U poglavlju P19 više razine otvaranje kartica postavljalo je 94 %, 96 % i 99 % bez riješenog pitanja. U P01–P21 nova oznaka „Svladano u kvizu” broji različita pitanja na koja je učenik barem jednom točno odgovorio u tom pregledniku. Prikaz 1/12 znači 8 % nakon zaokruživanja. Promjena kartice, pogrešan odgovor i ponovno rješavanje već svladanog pitanja ne povećavaju broj. Postotak ne opisuje svladanost cijeloga poglavlja ili ocjenu na maturi.

Pohranjuju se samo oznake pitanja po poglavlju. Ranije postotke nije moguće pouzdano pretvoriti u oznake. Oni ostaju sačuvani. Novi pokazatelj počinje od nule. U slučaju zabrane pohrane napredak traje dok je dokument otvoren. Nije uvedena sinkronizacija s drugim uređajima. Osnovna razina koristi naslov MAT-B i više ne komunicira preko pohrane za MAT-A.

## Provjera

- Lokalno je prošlo 349 testova skripti i zaštite ispitnih podataka, uključujući odvajanje razina i blokiranu pohranu.
- [Provjera poglavlja](../../alati/mat_napredak.cjs) u Chromiumu na 375 i 1280 px prošla je 21 poglavlje na svakoj širini. Svaki je kviz imao 12 pitanja. Ispitani su stari postotak od 99 %, nepoznati identifikator, promjena kartica, pogrešan i točan odgovor, povratak, popunjavanje do 12/12 i ponovni ulazak. Provjerena je i širina pokazatelja u bočnom izborniku.
- [Provjera aplikacije](../../alati/mat_razine.cjs) na obje širine otvorila je P19 više razine, riješila jedno pitanje, ušla u P01 osnovne razine i vratila se na P19. Prikaz je zadržao 1/12. Korišten je lokalni sastav aplikacije 996ac36. Prijava na stvarni račun nije bila dio provjere.

Za ponavljanje iz korijena podaci s dostupnim Playwrightom i Chromiumom slijede naredbe. Skripte moraju biti na 2daa9a2 i lokalni poslužitelj mora koristiti isto izdanje.

~~~sh
../app/node_modules/.bin/esbuild ../skripte/app/skripte/data/mat/visa/index.js --bundle --platform=node --outfile=/tmp/mat-visa.cjs
node alati/mat_napredak.cjs /tmp/mat-visa.cjs
PORT=3340 node alati/mat_razine.cjs
~~~

[Obje GitHub provjere](https://github.com/Maturiraj/skripte/actions/runs/51921382803) prošle su na 2daa9a2. [Zajednička provjera pet izmjena](../../provjera/Sastav-57.md) rađena je zasebno.
