# Engleski · orijentacijska vremena slušanja

[Vremena](Vremena.csv) za oba roka od 2021. do 2026. obuhvaćaju 300 čestica na višoj i 240 na osnovnoj razini. Sve su prijedlozi za preslušavanje. **Nijedna nije pribrojena potvrđenim vezama.** Za te knjižice nisu pronađeni službeni prijepisi. [Službeni prijepisi](../pregled/Slusanje.md) vode se zasebno.

Sekunde se mjere unutar pojedine numerirane datoteke. Prvi prolaz i ponavljanje približni su početci konteksta za slušanje, a ne granice za rezanje audiozapisa. Na drugom zadatku svaka se situacija odmah ponavlja. U ostalima se vraća cijeli niz ili razgovor. Prijepis može netočno prepoznati negaciju, ime, brojku ili granicu govornika. Prijedlog ishoda temelji se na radnom prijepisu, knjižici i usporedbi s ključem. Neovisno treba provjeriti zvuk, redoslijed i jasnoću.

## Posebne dvojbe 2025. i 2026.

- [2025. prvi rok](2025-I.txt) · B7 slovkanje i B20 referentno vrijeme za izračun.
- [2025. drugi rok](2025-II.txt) · B6 slovkanje, B9 usporedba cijena i B20 vrijeme iduće prognoze.
- [2026. prvi rok](2026-I.txt) · A13 negacija, B7 slovkanje i B10 odnos roka i financiranja.
- [2026. drugi rok](2026-II.txt) · A9 razlika između vlastite procjene i utjehe prijatelja, A18 promjena perspektive, B6 računanje polaska, B7 slovkanje i B16 broj različitih načina prijevoza.

## Posebne dvojbe 2021. i 2022.

- [2021. prvi rok](2021-I.txt) · B6 i [2021. drugi rok](2021-II.txt) · B7 zahtijevaju izravnu provjeru slovkanja.
- [2022. prvi rok](2022-I.txt) · A17 naziv modela, B7 slovkanje.
- [2022. drugi rok](2022-II.txt) · A12 referent zamjenice u opisu nastavnika, A18 zaključak iz opisa društvenih tema, A25 redoslijed planova i B6 slovkanje.

Za oba roka 2021. oznaka inačice povezuje naslovnicu knjižice s pripadajućim ključem. Prvi rok nosi oznake D-S039 (A) i D-S050 (B). U objema skeniranim datotekama vizualno su provjereni godina, razina, oznaka, naslov donjega odjeljka i rasponi od 1 do 25 odnosno 1 do 20 na jedinoj stranici. OCR na tim stranicama zamjenjuje pojedina slova brojkama. Iznimka se primjenjuje samo na provjerene otiske datoteka. Za drugi rok (D-S043 i D-S054) provjerava se tekst odjeljka „Ispit slušanja”. Za 2021. i 2022. prošlo je svih 180 provjera ponavljanja zvuka.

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

Iz korijena podaci pokrenuti `python alati/eng_vremena.py`. Skripta provjerava otiske 96 snimki, 24 knjižice i 24 ključa, trajanje, oznake u PDF-u, sastavnice i valjanost oznaka ishoda. Svaki ulaz, uključujući [2024-I.txt](2024-I.txt) i [2024-II.txt](2024-II.txt), sadrži razinu, broj datoteke, dva vremena, završni broj ishoda i razlog za provjeru. Upitnik označuje dvojbu. Vrijedi za ovdje pregledani format knjižica i ključeva.

Za lokalnu pripremu radnog prijepisa upotrijebljeni su FFmpeg, faster-whisper 1.2.1, CTranslate2 4.9.5 i Systran/faster-whisper-base.en s provjerom otiska težina. Primjer naredbe je `python alati/eng_lokalni_govor.py /put/do/modela ENG-A-2024-I ENG-B-2024-I --dijelovi 2 4 6 8`. Predmemorija je u lokalnoj arhivi izvornika. Ne učitavati snimke, ključeve ili prijepise u javni repozitorij.

## Neovisna provjera vremenskih oznaka

Nakon stvaranja tablice vremena pokrenuti `OPENBLAS_NUM_THREADS=1 python alati/eng_ponavljanje.py` uz SciPy, NumPy i FFmpeg. [Mjerenja](Ponavljanja.csv) uspoređuju do 12 sekundi izvornoga zvuka na 4 kHz s okolinom predloženog ponavljanja (±8 sekundi). Traži se najveća normalizirana korelacija. Radni kriterij je najmanje 0,65 uz odstupanje najviše četiri sekunde. To je provjera ponavljanja istog zvuka. Ne dokazuje da je odabran pravi dio pitanja niti da je ishod ispravan.

Za 2023. prošlo je 89 od 90 parova. Ostaje viša razina prvog roka, čestica 22. Za 2024. prošlo je 87 od 90 parova. Za višu razinu prvog roka (9 i 13) te osnovnu razinu drugog roka (13) ostaviti ručnu provjeru zbog slabije korelacije. Iznimke u zvuku i sadržajne dvojbe iz tablice vremena vode se odvojeno.


Za 2025. prošlo je 89 od 90 parova, za 2026. svih 90. Na prvom roku 2025. za A16 korelacija je 0,588 u standardnom prozoru od 12 sekundi. Kraći prozor daje bolji rezultat, ali za usporedivost zadržana je prva mjera. Ukupno je 535 od 540 podudaranja zvuka i 35 posebno označenih sadržajnih dvojbi. Sve čestice ostaju za preslušavanje.
