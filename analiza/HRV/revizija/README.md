# Hrvatski jezik 2026./2027. — provjera skripti

[Aktivne rute](Aktivna-poglavlja.csv) · [65 zahtjeva u skriptama](Ishodi-u-skriptama.csv) · [21 raniji nalaz](Provjera-ispravaka.csv) · [Snimka izvornog koda](Izvori-koda.csv)

## Što učenik danas može otvoriti

Dinamička ruta registrira 28 poglavlja, od h01 do h28. Stvarne naslove preuzeli smo iz sadržaja koji se učitava na tim rutama. Popis predmeta i raniji [popis skripti](../Skripte.csv) ponegdje upućuju na drugačije teme. Najvažnije razlike za doradu su **h18 Versifikacija**, **h21 Sintaksa**, **h22 Leksikologija**, **h23 Povijest hrvatskoga jezika** i **h24 Hrvatska narječja**. H18 već povezuje stih, strofu i rimu. H23 ima vremensku crtu i pisma, a H24 razvrstavanje ulomaka prema narječju. Prvo treba uskladiti nazive i veze. H31 i H32 ostaju oznake plana za čitanje.

Godišnji popis u `hrvKatalog.js` ima svih šest propisanih stavki. Uz esejska pitanja u H27, početna stranica hrvatskoga prikazuje i autorske argumente za godišnji izbor. Karte plana H29 i H30 treba ispraviti. H12 obrađuje Marulića i *Juditu*, a H13 Gundulića i *Dubravku*. U H27 učenik za nekoliko novih vježbi sam pronalazi polazni ulomak. Posebno bi vrijedilo dodati izravne upute za pristup primarnom tekstu svake od triju propisanih Matoševih novela te vježbe povezivanja ulomka s cjelinom. Opise u `chapters.js` treba ujednačiti kako se širi izbor za čitanje ne bi zamijenio godišnjim izborom za esej. [NCVVO, PDF str. 22](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=22)

## Provjera 65 kataloških zahtjeva

| Nalaz | Broj |
|---|---:|
| Pronađen izravan sadržaj ili vježba | 29 |
| Djelomičan primjer ili primjer u drugom kontekstu | 29 |
| Dokaz nije potvrđen u pregledanim mjestima | 7 |
| Ukupno | 65 |

Redak s izravnim primjerom potvrđuje postoji li barem jedan nastavni prikaz odgovarajuće radnje. Djelomičan primjer može pokazati pojedinu sastavnicu, sličnu radnju u pisanju ili primjer na već obrađenom djelu. Sedam nepotvrđenih u ovoj provjeri pripada neknjiževnom čitanju. Riječ je o pronalasku informacije o odluci ili postupku, izravnoj usporedbi, podatku u grafičkom prikazu, činjenici nasuprot stavu, procjeni stilskog postupka, procjeni strukture i vjerodostojnosti. H32 ima povezan sadržaj u H17, H18 i H27. Za samostalno čitanje nepoznatoga ulomka treba zadati novi ulomak, tražiti označen dokaz i objasniti zašto druge mogućnosti otpadaju. [NCVVO, PDF str. 15–21](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=15)

## Provjera 21 ranijeg nalaza

- **12 usklađenih u kodu.** U ovoj skupini su duljina, cilj, kviz, pojmovnik, pokazivač i kontrola eseja, AI uputa i prikaz, vrijeme, bodovanje, aktualni katalog te bodovanje sažetka.
- **4 djelomično riješena.** Esej ima nova pitanja i smjernice, uz zadatke u kojima učenik sam pronalazi ulomak. Godišnji izbor čuva se na jednom mjestu, uz preostale nejasne tvrdnje u pojedinim metapodatcima. H28 prikazuje točno vrijeme i raspon, ali obnavlja raniji pohranjeni mjerač od 60 minuta. U objašnjenju parafraze uvjeti su ispravljeni, a primjer i tipfeler ostaju navedeni u tablici.
- **3 ranije pretpostavke opovrgnute.** H18, H23 i H24 već postoje kao zasebne rute. Razlika potječe iz neusklađene karte. Pojedine lekcije mogu se poboljšati na postojećim mjestima.
- **2 otvorena.** H31 i H32 još nemaju zasebne rute ni potvrđenu sustavnu vježbu svih traženih radnji. [NCVVO, PDF str. 23–28](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=23)

H27 je u izravnoj provjeri izvorne funkcije razlikovao 395, 396, 439, 440 i 451 riječ. H28 je razlikovao 179, 180, 199, 200, 250, 251, 275 i 276 riječi. Provjereni su učitavanje poglavlja po rutama, nastavni ulomci i odabrane funkcije. Pregled nije uključio pregled svakog kviznog pitanja, izvođenje cijele aplikacije, vanjski AI poziv ni neovisnu stručnu recenziju svih lekcija. Brojevi u ovoj reviziji opisuju nalaze pregleda koda. Matrica povijesnih ispitnih primjera i autorskih vježbi ostaje u [Pokrivenost.csv](../Pokrivenost.csv).

## Obnova uz istu snimku

Iz korijena repozitorija pokreni naredbu uz Python, Node i susjedni repozitorij skripti. `--skripte` prihvaća i drugi lokalni put do iste snimke.

~~~sh
python alati/hrv_dokazi.py
~~~

Ulazne procjene su u [Prosudbe.txt](Prosudbe.txt) i [Nalazi.txt](Nalazi.txt). Lokacije i kratki ulomci nastaju iz učitanih datoteka. Sažeci datoteka služe za provjeru istovjetnosti snimke. Ako se kod promijeni, ponovno pregledaj citirana mjesta prije osvježavanja snimke i tablica.
