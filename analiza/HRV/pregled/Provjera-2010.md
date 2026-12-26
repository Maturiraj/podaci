# Hrvatski jezik 2010. — provjera dostupnosti ključeva

U pregledanim službenim izvorima nema popunjenoga ključa za 160 čestica zimskoga roka. Za česticu `2010-IA-45` objavljen je skenirani ključ s dvije oznake u istom retku. Nisam pronašao službeni ispravak ni napomenu o bodovanju te čestice.

## Zimski rok A i B

| Razina | Paket NCVVO-a | Javno objavljeni list | Otvoreno |
| --- | --- | --- | --- |
| A | [hrv-vis10zima.zip](https://www.ncvvo.hr/wp-content/uploads/2009/03/hrv-vis10zima.zip) | `HRV A LO-2 D-S004.pdf`, str. 1–2 | 80 čestica |
| B | [hrv-osn10zima.zip](https://www.ncvvo.hr/wp-content/uploads/2009/03/hrv-osn10zima.zip) | `HRV B LO-2 D-S004.pdf`, str. 1–2 | 80 čestica |

- Službena stranica zimskoga roka ima po jednu poveznicu za svaku razinu. Oba su ZIP-a ponovno preuzeta s poslužitelja NCVVO-a. U svakom je po pet PDF-ova, a svi se SHA-256 sažetci sadržaja podudaraju s lokalnim indeksom `a064cd3ed4cb7acae4ae` za A i `2f40e2ff5c780ebb2590` za B. Svaki paket ima ispitnu knjižicu sa zadacima, odvojenu knjižicu s polaznim tekstovima, esejsku knjižicu, pripadajući list E-1 i list LO-2. [Službena objava zimskoga roka](https://www.ncvvo.hr/dm-2009-2010-zimski-rok/)
- LO-2 je optički čitljiv **list za odgovore** s otisnutim poljima za pristupnika. Na obje stranice obaju listova vizualno su provjerena polja uz čestice. Ona su prazna. Otisnuti registracijski i identifikacijski elementi obrasca služe obradi lista. **Ključ** bi sadržavao popunjena polja ili zasebnu tablicu dopuštenih odgovora. Takvoga dokumenta nema u dvama objavljenim paketima.
- Zimski listovi nose oznaku inačice D-S004, a pregledani ljetni ključ A nosi D-S001. Usporedba zimskih i ljetnih knjižica iste razine dodatno potvrđuje da su to različiti sadržaji. Ljetni ključ stoga ne može potvrditi zimske čestice. [Službena objava ljetnoga roka](https://www.ncvvo.hr/dm-2009-2010-ljetni-rok/)
- SHA-256 obrazaca LO-2 radi ponovljivosti provjere
  - A `49354fbec3945a17579423e735dc4882beb6cc83174108214ffadf4dbca26ecd`
  - B `1b0e5024ad27b16b41fc6b21332082f1e43b645706`

## Ljetni rok A — čestica 45

- Zadatak je u `Ispitna knjižica 2.pdf` na fizičkoj PDF stranici 15. Polazni je tekst u `Ispitna knjižica 1.pdf` na fizičkoj PDF stranici 7. Službeni ZIP sadrži zasebne datoteke `List za odgovore.pdf` i `Ključ za odgovore.pdf`. Preuzeti ZIP i lokalni indeks `139ed8bc164c53accc46` imaju iste SHA-256 sažetke za sva četiri PDF-a. [Službeni ljetni ZIP više razine](https://www.ncvvo.hr/wp-content/uploads/2009/03/hrv-vis-210ljeto.zip)
- Na fizičkoj PDF stranici 2 skeniranoga ključa u retku 45 vidljive su **dvije označene mogućnosti**. Na istoj stranici zasebnoga lista za odgovore redak je prazan. Razlika je provjerena i usporedbom zatamnjenja središta četiriju polja u istom retku. Sam sken ne objašnjava jesu li obje oznake namjerne ili je riječ o pogrešci. SHA-256 ključa je `e73e811f17988325302ea42bbfc1b934a84c346bb98a29a76cef709a08bec5b9`.
- Drugi ljetni paket više razine `hrv-vis10ljeto.zip` sadrži esejsku knjižicu i list za ocjenjivače. U njemu nema drugoga ključa za česticu 45. Jesenski paket ima vlastitu knjižicu i zaseban ključ za taj rok. [Ljetni esej i list za ocjenjivače](https://www.ncvvo.hr/wp-content/uploads/2009/03/hrv-vis10ljeto.zip) · [Službena objava jesenskoga roka](https://www.ncvvo.hr/dm-2009-2010-jesenski-rok/)

## Opseg javne provjere i otvorene stavke

Pregledane su stranice triju rokova, objave za školsku godinu 2009./2010. i stranica s dokumentima. Pretrage objava uključile su naziv predmeta, godinu, ključ, ispravak i broj čestice. Pretraga javnog kataloga medijskih priloga NCVVO-a po oznakama `hrv-vis` i `hrv-osn` vratila je poznate ZIP-ove bez dopunskoga ključa. Stara poveznica na pregled svih ispita vratila je HTTP 404. Povezani PDF metrijske analize Hrvatskoga jezika na staroj poddomeni vratio je HTTP 503 pa njegov sadržaj nije mogao biti provjeren. Nalaz je ograničen na dostupne javne izvore. [Objave 2009./2010.](https://www.ncvvo.hr/skolska-godina/2009-2010/) · [Dokumenti](https://www.ncvvo.hr/drzavna-matura-2009-2010-dokumenti/) · [Stara objava o provedenim ispitima](https://www.ncvvo.hr/svi-provedeni-ispiti-drzavne-mature-nalaze-se-pod-linkom-drzavna-matura-2009-2010/) · [Metrijska analiza, stara poveznica](https://dokumenti.ncvvo.hr/Dokumenti_centra/DM2010/Metrijska/hrv-vis.pdf)

| Otvorena stavka | Što nedostaje za potvrdu |
| --- | --- |
| `2010-zimskiA` i `2010-zimskiB`, po 80 čestica | Službeni popunjeni ključ ili tablica dopuštenih odgovora za inačicu D-S004, zasebno za svaku razinu. |
| `2010-IA-45` | Službena napomena o bodovanju retka 45 ili pouzdano identificirana ispravljena inačica ljetnoga ključa A. |

Aktivni statusi nisu mijenjani. Popisi vizualnih provjera ostaju u [zimskom A](Kljucevi-2010-zimskiA.csv), [zimskom B](Kljucevi-2010-zimskiB.csv) i [ljetnom A](Kljucevi-2010-IA.csv).
