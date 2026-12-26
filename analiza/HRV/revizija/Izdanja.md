# Hrvatski jezik · provjera matrice i izdanja

## Koja verzija otvara koju vježbu

| Verzija | Skripte | Vježbe | S uputom ili primjerom | Provjera |
|---|---|---:|---:|---|
| [Objava app #54](https://github.com/Maturiraj/app/commit/8872ca32851832953863bf200b3b1e1c427adc0a) | 00288b0 | 206 | 65 | [Zabilježena provjera izdanja](../../../provjera/Skripte-2027.md) |
| [Prijedlog app #57](https://github.com/Maturiraj/app/commit/d618c162d62e524820da7928f828ad3cd3c04cc5) | f4535a4 | 206 | 153 | [21 nalaz u kodu](Nalazi-App57.csv) i usporedba sadržaja s izvozom |
| [Ispravak skripte #32](https://github.com/Maturiraj/skripte/pull/32) | 417ad69 | 206 | 153 | Lokalna provjera odabira zadatka u pregledniku |

[Prvih 65 primjera](Provjera-PR15.csv) zadržava isti uvod, pitanje, uputu, polazište, odgovor i rutu u oba zaključana izdanja. [Dodatnih 88](Kurikulum.csv) proširuje postojeće vježbe. To nije 88 novih zahtjeva NCVVO-a. Za usporedbu su korištene zaključane verzije modula, bez zaključivanja o trenutačnoj produkciji na temelju stanja grane. Prijedlog #57 ne uključuje kasnije ispravke skripti #27 i #32.

## Radna matrica i kasnije odluke

Za svaki ID iz [radne matrice](../Radna-matrica.csv) provjereni su stari par ishoda i plana u [pojedinačnoj prosudbi](../../../rokovi-obradeni/HRV/Provjerene-veze.csv), konačni par u [aktivnim vezama](../../../rokovi-obradeni/HRV/Aktivne-veze.csv) i ruta do vježbe s odgovarajućim identifikatorom.

| Razlika prema početnom prijedlogu | Zapisi |
|---|---:|
| Isti ishod i poglavlje | 2 943 |
| Promijenjen samo ishod | 1 214 |
| Promijenjeno samo poglavlje | 554 |
| Promijenjeno oboje | 495 |
| Ukupno | 5 206 |

Primjer je 2010-IA-1. Prijedlog HRV-18-003 zamijenjen je s HRV-16-002 zbog razlikovanja pravaca prema obilježjima pjesama. Poglavlje pitanja ostaje H32. Učenik otvara srodnu vježbu na `/skripte/hrv/h32#HRV-16-002`. Vježba nije preslika povijesnog pitanja.

Brojevi mjere promjene oznaka, uključujući djelomične veze i povijesne razlike. Nisu broj pogrešno bodovanih zadataka. Redci s nepotvrđenim ključem ostaju otvoreni. Za 16 izuzetih čestica nema aktivne veze. Provjera izvornog koda čuva ranije nalaze, uključujući djelomičnu provjeru vrsta eseja. [Šest oglednih radova](../pisanje/README.md) ne pokriva svaku moguću temu.

## Ponovljiva provjera

U susjednim repozitorijima app i skripte moraju biti dostupni navedeni Git objekti. Za #57 po potrebi dohvatiti granu PR-a. Iz korijena podaci pokrenuti `python alati/hrv_izdanja.py` i `python alati/hrv_regresija.py`.

Prije zakrpe prijelaz s HRV-15-001 na HRV-15-002 na istoj stranici H32 ostavljao je prvi zadatak. Osvježavanje je prikazivalo drugi. Nakon zakrpe lokalni Chromium na 375 i 1280 px otvorio je svih 206 poveznica po širini. Provjereni su pitanje, unos, prikaz oglednog odgovora i skrivanje odgovora pri prijelazu. U poglavljima s više zadataka provjeren je povratak na prethodni nacrt i ponovni prijelaz na posljednji. Prošlo je 345 testova skripti i sigurnosti. Provjera ne uključuje stvarni plaćeni račun.

Za ponovno pokretanje u lokalnom sastavu sa skripte 417ad69 i Playwrightom pokrenuti `PORT=3340 node alati/hrv_poveznice.cjs ../skripte/app/skripte/data/hrv-components/vjezbe2027.json` uz putanju do istog modula koji koristi poslužitelj.
