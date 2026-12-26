# Hrvatski jezik 2026./2027. · faze 3–6

[Počni učiti](skripta/README.md) · [Čitanje s dokazima](usporedi.md) · [Matrica zahtjeva](skripta/Matrica.csv) · [Pitanja po ID-u](Radna-matrica.csv) · [Pilot deset predmeta](../../pilot/README.md)

## 3. Analiza pitanja

U [izvornoj evidenciji](Pitanja.csv) ostaju 5.222 retka iz 37 rokova od 2010. do 2026. U radnoj matrici je 5.206 sadržajnih jedinica. Izostavljeno je 16 izuzetih čestica iz 2020. Složeni zadatak može zauzimati više redaka. Ne izvoditi ukupan broj bodova iz broja jedinica.

Od 1.845 prethodno pregledanih dodjela, novi je postupak dao usporediv ishod za 175. Za [21 neslaganje](pregled/Prosudba-razlika.csv) ponovno je pregledana radnja i sačuvana zasebna odluka. Primjerice, 2025-II-26 pita za funkciju uvoda, što se razlikuje od pitanja o namjeni čitavoga teksta. Omjer 154/175 pokazuje slaganje na tom podskupu. Nije procjena točnosti svih veza.

Za svih [3.361 stavku](Za-pregled.csv) otvorenih u prvom prolazu izveden je [ponovni pregled](pregled/Veze-pregleda.csv). Usporedba se radi po ID-u, stranici i otisku dokumenta.

| Rezultat | Broj | Kako ga čitati |
|---|---:|---|
| Isti ishod i poglavlje prema pravilu | 740 | Suglasnost s prethodnim prijedlogom |
| Drugi ishod ili poglavlje prema pravilu | 511 | Strojni prijedlog za provjeru |
| Dodatna procjena prema sadržaju upita | 2.024 | Četiri skupine ispod, uključujući 55 s prepoznatom domenom |
| Esej ili sažetak | 86 | Potvrđena vrsta pisanja, bez pripisivanja svih današnjih kriterija staroj temi |

U drugom prolazu obrađeni su [jezik](pregled/Jezik.csv), [književnost](pregled/Knjizevnost.csv), [čitanje](pregled/Citanje.csv) i [tumačenje](pregled/Tumacenje.csv). Naziv datoteke odnosi se na polaznu skupinu. Odluke se temelje na traženoj radnji i grupiranju srodnih upita, uz otvaranje izvornih čestica u odabranim slučajevima. Nije za svaku česticu neovisno provjeren cijeli ulomak, tipografija, svaki ponuđeni odgovor i službeni ključ. Posebno provjeriti razlikovanje izričitih uzroka od zaključivanja te književnoga od neknjiževnoga konteksta. Ovo je radni prijedlog za pripremu nastave.

## 4. Veze s ishodima i poglavljima

[Radna matrica](Radna-matrica.csv) čuva početnu dodjelu i novu procjenu. [Razlike](pregled/Promjene.csv) obuhvaćaju **1.413** zapisa, od kojih se 1.263 razlikuju po ishodu i 455 po poglavlju. Skupine se preklapaju. Po ID-u se može otvoriti [izvorna evidencija](Pitanja.csv) za službeni paket, datoteku i stranicu. Kodovi ishoda interne su oznake.

Za 5.120 testnih čestica predložen je pojedinačan ishod. Zastupljena su 42 različita zahtjeva. Za 78 eseja i osam sažetaka primjenjuje se okvir vježbe H27 ili H28. Njihovih 18 današnjih kriterija prati se u zbirci. Pet zahtjeva bez sigurnoga starog primjera ima autorsku vježbu. Srodna vježba u matrici uvježbava istu radnju na drugom sadržaju. Može pripadati drugom poglavlju. H32 je i dalje široko odredište za rad na književnom predlošku.

## 5. Revizija

U [28 aktivnih poglavlja](revizija/Aktivna-poglavlja.csv) pregledana su mjesta relevantna za [65 zahtjeva](revizija/Ishodi-u-skriptama.csv). Za 29 je nađen izravan primjer ili objašnjenje, za 29 djelomična obrada, a sedam nije potvrđeno u pregledanim mjestima. Svih sedam dobilo je vježbe u [H31](skripta/H31.md). Od [21 starog nalaza](revizija/Provjera-ispravaka.csv) 12 je usklađeno, četiri su djelomična, tri ranije pretpostavke opovrgnute, a dvije dodatne cjeline čitanja još nemaju zasebne rute u aplikaciji. Pregled je usmjeren na katalog i prijavljene nalaze. Ne predstavlja lekturu svake rečenice i svih kvizova.

## 6. Dopune i ispravci

[32 cjeline](skripta/README.md) donose po jedan novi primjer s postupkom i rješenjem. U njih je raspoređeno 153 postojećih autorskih vježbi s odgovorima ili kriterijima, 65 za ispitne zahtjeve te 88 za dodatne zapise. Tu su i [dva nova zadatkovna sklopa](usporedi.md) s 13 pitanja. U planu su H29 i H30 Matoš i Šimić, a H31 i H32 vježbe čitanja. Brojevi iz prethodne karte aplikacije nisu pouzdani za te cjeline.

[Pripremljena zakrpa](revizija/Ispravci.patch) odnosi se na [verziju skripti c57b9b5](https://github.com/Maturiraj/skripte/tree/c57b9b5e8c55e7b7fd7ae2f0e386009012e20824). Obuhvaća nazive, popis djela, Juditu, versifikaciju, parafrazu te prijelaz sa staroga zadanog mjerača od 60 minuta na 80 minuta uz očuvanje izbora od 30 i 40 minuta. Na izdvojenoj kopiji nakon primjene prošlo je 47 testova modula. Zakrpa ne dodaje nove rute. Dopune i zakrpa pohranjene su ovdje za uredničku provjeru i naknadnu integraciju. Produkcijska aplikacija nije mijenjana.

## Ponovljiva provjera

Iz korijena repozitorija, bez izvornih PDF-ova, pokreni sljedeće naredbe.

~~~sh
python alati/hrv_spoji.py
python alati/provjeri_faze.py
python alati/provjeri_analizu.py
~~~

Za ponavljanje izvornoga prolaza prije toga pokreni [provjeru arhive i obrazaca](pregled/README.md), [pregled koda](revizija/README.md), zatim `python alati/hrv_zakrpa.py`. Za njih trebaju susjedne mape izvori-skripti i skripte. Urednički ulazi su [lekcije](lekcije.txt), izvorni Vjezbe.csv, četiri tablice drugog prolaza, Prosudba-razlika.csv te Prosudbe.txt i Nalazi.txt iz mape revizija. Promjena kataloga ili tekstova traži novu prosudbu.
