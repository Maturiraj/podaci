# Engleski · orijentacijska vremena slušanja

[Vremena](Vremena.csv) pokrivaju 74 knjižice od 2010. do 2026., po 37 na svakoj razini. Svih 1665 čestica ima početak prvoga prolaza i ponavljanja, 925 na višoj i 740 na osnovnoj razini. [Pregled po rokovima](Po-rokovima.csv) odvaja mjerenje zvuka od sadržajne prosudbe. Od 90 čestica sa [službenim prijepisom](../pregled/Slusanje.md) potvrđeno je 87, a tri su otvorene. Ostalih 1575 vremenskih parova još nema konačnu prosudbu. **Vremenska oznaka sama ne potvrđuje vezu s ishodom.**

Sekunde se mjere unutar pojedine datoteke. Oznaka 0 u stupcu Dio označava vrijeme od početka cjelovite snimke. Prvi prolaz i ponavljanje približni su početci konteksta za slušanje, a ne granice za rezanje audiozapisa. Na drugom zadatku svaka se situacija odmah ponavlja. U ostalima se vraća cijeli niz ili razgovor. Prijepis može netočno prepoznati negaciju, ime, brojku ili granicu govornika. Prijedlog ishoda temelji se na radnom prijepisu, knjižici i usporedbi s ključem. Neovisno treba provjeriti zvuk, redoslijed i jasnoću.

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

Iz korijena podaci pokrenuti `python alati/eng_vremena.py`. Skripta provjerava otiske 236 snimki, 74 knjižice i 74 ključa, trajanje, oznake u PDF-u, sastavnice i valjanost oznaka ishoda. Svaki ulaz, uključujući [2024-I.txt](2024-I.txt) i [2024-II.txt](2024-II.txt), sadrži razinu, broj datoteke, dva vremena, završni broj ishoda i razlog za provjeru. Upitnik označuje dvojbu. Vrijedi za ovdje pregledani format knjižica i ključeva.

Za lokalnu pripremu radnog prijepisa upotrijebljeni su FFmpeg, faster-whisper 1.2.1, CTranslate2 4.9.5 i Systran/faster-whisper-base.en s provjerom otiska težina. Primjer naredbe je `python alati/eng_lokalni_govor.py /put/do/modela ENG-A-2024-I ENG-B-2024-I --dijelovi 2 4 6 8`. Predmemorija je u lokalnoj arhivi izvornika. Ne učitavati snimke, ključeve ili prijepise u javni repozitorij.

## Neovisna provjera vremenskih oznaka

Nakon stvaranja tablice vremena pokrenuti `OPENBLAS_NUM_THREADS=1 python alati/eng_ponavljanje.py` uz SciPy, NumPy i FFmpeg. [Mjerenja](Ponavljanja.csv) uspoređuju do 12 sekundi izvornoga zvuka na 4 kHz s okolinom predloženog ponavljanja (±8 sekundi). Traži se najveća normalizirana korelacija. Radni kriterij je najmanje 0,65 uz odstupanje najviše četiri sekunde. To je provjera ponavljanja istog zvuka. Ne dokazuje da je odabran pravi dio pitanja niti da je ishod ispravan.

Za 2023. prošlo je 89 od 90 parova. Ostaje viša razina prvog roka, čestica 22. Za 2024. prošlo je 87 od 90 parova. Za višu razinu prvog roka (9 i 13) te osnovnu razinu drugog roka (13) ostaviti ručnu provjeru zbog slabije korelacije. Iznimke u zvuku i sadržajne dvojbe iz tablice vremena vode se odvojeno.


Za 2025. prošlo je 89 od 90 parova, za 2026. svih 90. Na prvom roku 2025. za A16 korelacija je 0,588 u standardnom prozoru od 12 sekundi. Kraći prozor daje bolji rezultat, ali za usporedivost zadržana je prva mjera. Za 2014.–2020. prošlo je 629 od 630 parova. A7 na drugom roku 2015. ima korelaciju 0,632 i zahtijeva izravnu provjeru. Za prvi rok 2012. prošlo je svih 45 parova. Za 2013. prošlo je 89 od 90 parova. Na drugom i zimskom roku 2012. prošlo je svih 90 parova. U 2010. i 2011. prošlo je svih 270 parova. Ukupno je 1658 od 1665 podudaranja zvuka i 79 posebno označenih sadržajnih dvojbi. Sve čestice ostaju za preslušavanje.

## Stariji ključevi i preslušavanje

Za 2014.–2020. identitet ključa provjerava se otiskom iz istoga paketa i serijom na knjižici. Za 2014. ključevi navode inačicu 1 ili 2, a 2015. oznake serija imaju različite oblike. Za 2014.–2016. viša razina ima oznaku IK-3, osnovna IK-2. Za 2017.–2020. obje imaju IK-2. Jednostranični ključevi uključuju skenirane tablice i tekst s neujednačenim razmacima. Program provjerava identitet dokumenta i položaj čestice. Nije pouzdano određivati odgovore samo prema ugrađenom OCR-u.

| Godina | Prvi rok s dvojbama | Drugi rok s dvojbama |
|---|---|---|
| 2014. | [B7](2014-I.txt) | [A17, B6, B17](2014-II.txt) |
| 2015. | [B6](2015-I.txt) | [A11, B6](2015-II.txt) |
| 2016. | [B10, B12](2016-I.txt) | [B10, B16](2016-II.txt) |
| 2017. | [B6](2017-I.txt) | [B6, B7, B10](2017-II.txt) |
| 2018. | [B8, B15](2018-I.txt) | [A17, A19, B6, B9](2018-II.txt) |
| 2019. | [Bez posebne oznake](2019-I.txt) | [B6](2019-II.txt) |
| 2020. | [B7, B16](2020-I.txt) | [B7](2020-II.txt) |

Za B16 prvog roka 2020. treba razlikovati trajanje cijeloga izleta od vremena provedenog u samom parku. Za B10 drugog roka 2017. provjeriti uključuje li krajnji rok i granični trenutak. Vremena uz povezivanje u trećem zadatku mogu biti izvan redoslijeda jer se na isti dio razgovora odnosi više tvrdnji.

## Rani rokovi 2010.–2013.

Od 495 čestica [službeni prijepisi](../pregled/Slusanje.md) pokrivaju 90. Od njih je 87 potvrđeno, a tri su otvorene. Ostalih 405 još nema prosudbu. [Raspored](../../../rokovi-obradeni/Raspored-snimki.csv) za prvi rok 2012. dopušta obradu numeriranih dijelova na obje razine. Za [45 prijedloga iz prvog roka 2012.](2012-I.txt) očitan je drugi list za odgovore na obje razine. A23 traži provjeru odnosa između oporavka nakon bolesti i onoga što sugovornica ističe kao posljedicu svoje karijere. Tih 45 još je uključeno u 405 bez završne prosudbe. Za 20 knjižica s cjelovitim snimkama uvedeno je mjerenje od početka datoteke. Za osam knjižica iz 2012. i 2013. uneseno je 180 vremenskih parova. Za 12 knjižica iz 2010. i 2011. uneseno je 270 parova. Devedeset se odnosi na iste čestice za koje postoje prosudbe prema prijepisu.

- Za prvi rok 2011. uz slušanje upotrijebiti svibanjske listove. U travanjskom paketu su čitanje i pisanje.
- Za drugi i zimski rok 2012. provjeriti drugu stranicu popunjenog lista. Za drugi rok 2013. provjeriti prvu stranicu na višoj i drugu na osnovnoj razini. Položaj lista nije potvrda odgovora.
- Za ENG-A-2013-I-L25 primijeniti [odluku NCVVO-a o priznavanju boda svima](../../../rokovi-obradeni/Odluke-bodovanje.csv) zbog tiskarske pogreške.

[Lokacije ključeva](Lokacije.csv) za 20 cjelovitih snimki označuju samo sigurnost položaja odjeljka slušanja. Deset potvrđenih lokacija temelji se na prijepisu s prosudbama ili naslovu i numeraciji u ključu. Od deset lokacija prvotno potvrđenih samo na razini stranice, na svih deset naknadno su očitane pojedinačne oznake. Naredba `python alati/eng_lokacije.py` provjerava pripadnost paketu, otiske knjižica, ključeva i snimki te postojanje stranica.

Za cjelovite snimke koristi se `python alati/eng_lokalni_govor.py /put/do/modela ENG-A-2013-I --cijela`. Vrijeme se mjeri od početka jedne datoteke. Prije uvrštavanja u tablicu vremena treba naći granice uputa, oba prolaza i položaj pitanja u knjižici. Za iste snimke ne treba zadavati `--dijelovi`.

## Cjelovite snimke 2013.

Za prvi rok pregledani su tekstualni ključevi. Za drugi su oznake na popunjenim listovima pregledane pojedinačno, na prvoj stranici za višu i drugoj za osnovnu razinu. Ranija oznaka „Orijentacijski” u popisu lokacija opisuje kako je pronađena stranica. Pitanja koja se odnose na jedan razgovor ne slijede nužno vremenski redoslijed iskaza.

- [Prvi rok A](2013-I-A.txt) · A3 ima dodatno ponavljanje dijela iskaza. Usporedba prvih osam sekundi daje korelaciju 0,880, ali standardna provjera od 12 sekundi daje 0,495 pa ostaje označen. A23 traži provjeru koliko određeno razgovor opisuje internetski uzorak. Za A25 službena odluka o priznavanju boda svima ima prednost pred ključem. Predloženi ishod za tu česticu smije se koristiti samo za opis sadržaja.
- [Prvi rok B](2013-I-B.txt) · B7 ne određuje naplaćuje li se cijeli započeti sat parkiranja.
- [Drugi rok A](2013-II-A.txt) · za svih 25 pitanja nađena su podudarna ponavljanja.
- [Drugi rok B](2013-II-B.txt) · za B6 treba preslušati slovkanje, a za B16 razlikovati vrijeme dolaska od otvaranja muzeja i početka obilaska.

## Cjelovite snimke 2012.

Sve četiri skupine u svakoj knjižici povezane su s drugom stranicom odgovarajućega popunjenog lista. Za [drugi rok A](2012-II-A.txt) na pitanju 17 presudno je ime škole u ponovljenom razgovoru. Za [drugi rok B](2012-II-B.txt) na pitanju 10 razlikuju se zahtjev za obućom i mogućnost najma na licu mjesta. U [zimskom roku A](2012-zimski-A.txt) za 23. pitanje ostaje dvojba između doslovnog opisa teškoće i završne procjene kako se s njom nositi. U [zimskom roku B](2012-zimski-B.txt) pitanje 13 traži razlikovanje mjesta boravka i mjesta odakle je obrok naručen.

## Kako dopuniti pojedini rok

[Pregled po rokovima i razinama](Po-rokovima.csv) obuhvaća svih 1665 zadataka slušanja u 74 knjižice. Stupac „Bez vremena i prosudbe” pokazuje koji još nemaju ni vremensku oznaku ni odluku u glavnoj evidenciji. Mjerenje ponavljanja i sadržajna dvojba mogu se odnositi na istu česticu.

Za dopunu uz nepromijenjen postupak mjerenja pokrenuti `OPENBLAS_NUM_THREADS=1 python alati/eng_dopuni.py` prije zasebne obnove tablica. Alat očekuje uparene stare tablice, provjerava identifikatore i vremena te ponovno mjeri samo nove ili izmijenjene kombinacije čestice, otiska snimke i vremena obaju prolaza. Kad se promijeni način usporedbe ili tablice nisu uparene, pokrenuti punu obnovu alatima `eng_vremena.py` i `eng_ponavljanje.py`. Pregled po rokovima obnavlja se s `python alati/eng_sazetak_slusanja.py` ili unutar `python alati/obnovi_pregled.py`.

## Cjelovite snimke 2011.

[Viša razina, prvi rok](2011-I-A.txt) povezana je sa svibanjskim listom D-S005. U čestici 18 treba razlikovati mogući susret u prirodnom staništu od planiranog odlaska u utočište. Za [višu razinu drugoga roka](2011-II-A.txt) skenirani list D-S007 podudara se s knjižicom. U pitanju 8 treba razlikovati nesigurnost oko pojedinih odgovora od procjene ukupnoga uspjeha. Za oba roka pregledane su pojedinačne oznake na prvoj stranici.


Na osnovnoj razini pregledano je 40 oznaka. Na [prvom roku](2011-I-B.txt) B6 traži izravnu provjeru slovkanja prezimena. Na [drugom roku](2011-II-B.txt) kod B8 radni prijepis i knjižica različito bilježe ime. To ne mijenja podatak o mjestu. Kod B9 treba razlikovati što se posuđuje od onoga što se nudi na dar.

## Sedam slabijih podudaranja

[Mjerenje po četiri sekunde](../../../alati/eng_odsjeci.py) dodatno ispituje [21 odsječak](Odsjecci.csv) iz sedam slabije usklađenih parova. U šest parova sva tri odsječka imaju korelaciju iznad 0,65 i odstupanje manje od 1,13 s. Na prvom roku 2013. kod A3 prva dva odsječka odstupaju −0,46 s, a treći +7,17 s. Promjena od 7,63 s odgovara ranije uočenom ponavljanju dijela iskaza. Pomicanjem početka pogoršala bi se prva dva podudaranja. Zadržane su izvorne oznake i svih sedam upozorenja do preslušavanja.

## Cjelovite snimke 2010.

- Na drugom roku [više razine](2010-II-A.txt) svih 25 čestica uspoređeno je s tekstualnim ključem, a na [osnovnoj razini](2010-II-B.txt) svih 20. Kod B6 posebno treba poslušati slovkanje, a kod B7 razlučiti iznos od trajanja parkiranja.
- Na zimskom roku [osnovne razine](2010-zimski-B.txt) svih 20 prijedloga podudara se s oznakama u ključu. Na [višoj razini](2010-zimski-A.txt) otvoreni su A17–19. Knjižica D-S003, str. 7 PDF-a, i ključ, str. 1, provjereni su i vizualno. Na [popisu izvora](Lokacije.csv) nalaze se otisci tih dokumenata.
- Kod A17 usporediti radno vrijeme između obroka (1080 i 1207 s), kod A18 širinu ponude (1097 i 1224 s), a kod A19 cijene drugih dvaju restorana (1108 i 1235 s). Redoslijed iz legende ostaje isti u oba bloka pitanja. Zamjena oznaka poremetila bi i uspješna podudaranja u A14–16. Konačan izbor mjesta razlikuje se od razloga navedenih tijekom dogovora. Oba radna prijepisa odstupaju od očekivanja prema ključu. Prije bodovanja treba izravno preslušati zvuk i provjeriti postoji li službeni ispravak. Službeni ključ ostaje neizmijenjen.

## Usklađivanje s prijepisima

Prvi rok 2010. ([A](2010-I-A.txt), [B](2010-I-B.txt)) i zimski rok 2011. ([A](2011-zimski-A.txt), [B](2011-zimski-B.txt)) zadržavaju ranije prosudbe. Otvoreni su 2010. A12 i B2 te 2011. B18. Kod posljednje čestice pitanje se odnosi na prvi posjet, a uputa na uporabu opreme. [Provjera vremena](../../../alati/eng_vremena.py) uspoređuje ishode, otiske knjižica i ključeva, stranicu ključa, obrazloženja i oznaku dvojbe s prosudbama te preuzima provjereno poglavlje. Trajanje čita iz [provjere dekodiranja](../../../alati/provjeri_snimke.py) uz ponovnu provjeru otiska snimke.
