# Engleski · orijentacijska vremena slušanja

[Vremena](Vremena.csv) za prvi rok 2024. obuhvaćaju 25 čestica na višoj i 20 na osnovnoj razini. Sve su prijedlozi za preslušavanje. **Nijedna nije pribrojena potvrđenim vezama.** Za te knjižice nisu pronađeni službeni prijepisi. [Službeni prijepisi](../pregled/Slusanje.md) vode se zasebno.

Sekunde se mjere unutar pojedine numerirane datoteke. Prvi prolaz i ponavljanje približni su početci konteksta za slušanje, a ne granice za rezanje audiozapisa. Na drugom zadatku svaka se situacija odmah ponavlja. U ostalima se vraća cijeli niz ili razgovor. Prijepis može netočno prepoznati negaciju, ime, brojku ili granicu govornika. Prijedlog ishoda temelji se na radnom prijepisu, knjižici i usporedbi s ključem. Neovisno treba provjeriti zvuk, redoslijed i jasnoću.

## Posebne dvojbe

- A21 razlikuje povijesnu predodžbu o sportu od izvorne namjere.
- B6 zahtijeva izravnu provjeru izgovorenih slova. Automatski ispravak imena može sakriti razliku.
- B9 spominje više postotaka. Potrebno je provjeriti skupinu i svojstvo uz svaku brojku.
- B16 razlikuje savjete prije učenja od sadržaja prve lekcije.
- B20 traži usporedbu opisa pamćenja i ponavljanja riječi s formulacijom ponuđene mogućnosti.

## Obnova

Iz korijena podaci pokrenuti `python alati/eng_vremena.py`. Skripta provjerava otiske osam snimki i dviju knjižica s ključevima, trajanje, oznake u PDF-u, sastavnice i valjanost oznaka ishoda. Ulaz [2024-I.txt](2024-I.txt) sadrži razinu, broj datoteke, dva vremena, završni broj ishoda i razlog za provjeru. Upitnik označuje dvojbu. Vrijedi za ovdje pregledani format knjižica i ključeva.

Za lokalnu pripremu radnog prijepisa upotrijebljeni su FFmpeg, faster-whisper 1.2.1, CTranslate2 4.9.5 i Systran/faster-whisper-base.en s provjerom otiska težina. Primjer naredbe je `python alati/eng_lokalni_govor.py /put/do/modela ENG-A-2024-I ENG-B-2024-I --dijelovi 2 4 6 8`. Predmemorija je u lokalnoj arhivi izvornika. Ne učitavati snimke, ključeve ili prijepise u javni repozitorij.
