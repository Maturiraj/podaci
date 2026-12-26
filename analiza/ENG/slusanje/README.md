# Engleski · orijentacijska vremena slušanja

[Vremena](Vremena.csv) za oba roka 2023. i 2024. obuhvaćaju 100 čestica na višoj i 80 na osnovnoj razini. Sve su prijedlozi za preslušavanje. **Nijedna nije pribrojena potvrđenim vezama.** Za te knjižice nisu pronađeni službeni prijepisi. [Službeni prijepisi](../pregled/Slusanje.md) vode se zasebno.

Sekunde se mjere unutar pojedine numerirane datoteke. Prvi prolaz i ponavljanje približni su početci konteksta za slušanje, a ne granice za rezanje audiozapisa. Na drugom zadatku svaka se situacija odmah ponavlja. U ostalima se vraća cijeli niz ili razgovor. Prijepis može netočno prepoznati negaciju, ime, brojku ili granicu govornika. Prijedlog ishoda temelji se na radnom prijepisu, knjižici i usporedbi s ključem. Neovisno treba provjeriti zvuk, redoslijed i jasnoću.

## Posebne dvojbe 2023.

- [Prvi rok](2023-I.txt) traži dodatnu provjeru cijene i valute, slovkanja prezimena i razlikovanja triju događaja iz povijesti atrakcije.
- [Drugi rok](2023-II.txt) traži usporedbu izgovorenih naziva aplikacija i brojki tijekom utakmice.

## Posebne dvojbe prvoga roka 2024.

- A21 razlikuje povijesnu predodžbu o sportu od izvorne namjere.
- B6 zahtijeva izravnu provjeru izgovorenih slova. Automatski ispravak imena može sakriti razliku.
- B9 spominje više postotaka. Potrebno je provjeriti skupinu i svojstvo uz svaku brojku.
- B16 razlikuje savjete prije učenja od sadržaja prve lekcije.
- B20 traži usporedbu opisa pamćenja i ponavljanja riječi s formulacijom ponuđene mogućnosti.

## Posebne dvojbe drugoga roka 2024.

- A14 zahtijeva razlikovanje naziva tečajeva koje radni prijepis različito zapisuje.
- B6 i B20 zahtijevaju provjeru brojki u kontekstu vremena i cijene.
- B10 zahtijeva slušnu provjeru izgovorenih slova.

## Obnova

Iz korijena podaci pokrenuti `python alati/eng_vremena.py`. Skripta provjerava otiske 32 snimke i osam knjižica s ključevima, trajanje, oznake u PDF-u, sastavnice i valjanost oznaka ishoda. Svaki ulaz, uključujući [2024-I.txt](2024-I.txt) i [2024-II.txt](2024-II.txt), sadrži razinu, broj datoteke, dva vremena, završni broj ishoda i razlog za provjeru. Upitnik označuje dvojbu. Vrijedi za ovdje pregledani format knjižica i ključeva.

Za lokalnu pripremu radnog prijepisa upotrijebljeni su FFmpeg, faster-whisper 1.2.1, CTranslate2 4.9.5 i Systran/faster-whisper-base.en s provjerom otiska težina. Primjer naredbe je `python alati/eng_lokalni_govor.py /put/do/modela ENG-A-2024-I ENG-B-2024-I --dijelovi 2 4 6 8`. Predmemorija je u lokalnoj arhivi izvornika. Ne učitavati snimke, ključeve ili prijepise u javni repozitorij.

## Neovisna provjera vremenskih oznaka

Nakon stvaranja tablice vremena pokrenuti `OPENBLAS_NUM_THREADS=1 python alati/eng_ponavljanje.py` uz SciPy, NumPy i FFmpeg. [Mjerenja](Ponavljanja.csv) uspoređuju do 12 sekundi izvornoga zvuka na 4 kHz s okolinom predloženog ponavljanja (±8 sekundi). Traži se najveća normalizirana korelacija. Radni kriterij je najmanje 0,65 uz odstupanje najviše četiri sekunde. To je provjera ponavljanja istog zvuka. Ne dokazuje da je odabran pravi dio pitanja niti da je ishod ispravan.

Za 2023. prošlo je 89 od 90 parova. Ostaje viša razina prvog roka, čestica 22. Za 2024. prošlo je 87 od 90 parova. Za višu razinu prvog roka (9 i 13) te osnovnu razinu drugog roka (13) ostaviti ručnu provjeru zbog slabije korelacije. Iznimke u zvuku i sadržajne dvojbe iz tablice vremena vode se odvojeno.
