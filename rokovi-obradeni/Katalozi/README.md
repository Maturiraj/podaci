# Provjera službenih kataloga i vremenika 2026./2027.

**Stanje 26. prosinca 2026. u 04:39 UTC.** Potvrđeno je svih **45 poveznica** iz `podaci/Katalozi.csv`. One upućuju na **44 različita dokumenta**. Svih **40 tekstualnih PDF-ova i ZIP priloga** imaju isti SHA-256 i broj bajtova kao lokalna evidencija. To uključuje svih **28 predmetnih kataloga za 35 planova** i oba vremenika. Četiri poveznice na glazbene primjere vratile su HTTP 200 na HEAD zahtjev. Za njih evidencija prati poveznicu i HTTP metapodatke. [Službeni katalog](https://www.ncvvo.hr/ispitni-katalozi-za-drzavnu-maturu-2026-2027/)

| Nalaz | Značenje za radni popis |
|---|---|
| **Izmjena prvog roka objavljena 24. studenoga 2026.** | Izmjena i zajednička objava povezuju na isti aktualni studenjski PDF označen `NOVO`. Pojavljuje se u dva retka lokalne evidencije jer ima dvije stranice izvora. SHA-256 odgovara na oba mjesta. [Objava izmjene](https://www.ncvvo.hr/izmijenjen-kalendar-i-vremenik-provedbe-ispita-drzavne-mature-u-sk-god-2026-2027-prvi-rok/) · [Aktualni prvi rok](https://www.ncvvo.hr/wp-content/uploads/2026/11/Kalendar-i-vremenik-provedbe-ispita-prvi-rok-2026_2027_-NOVO.pdf) |
| **Drugi rok** | Zajednička objava i dalje upućuje na travanjski PDF. SHA-256 i veličina podudaraju se. [Zajednička objava](https://www.ncvvo.hr/kalendar-i-vremenik-provedbe-ispita-drzavne-mature-prvi-i-drugi-rok-2026-2027/) |
| **Kasnije datirani materijali već su evidentirani** | Na kataloškoj stranici su Informatika i paket prilagodbâ u mapama iz studenoga, brajična Matematika iz listopada, brajični Hrvatski iz studenoga i brajični Engleski iz prosinca. Svi imaju identičan SHA-256 u tablici. Kataloška HTML stranica navodi izmjenu 8. prosinca 2026. Datum mape i datum HTML izmjene sami ne pokazuju je li pojedini PDF sadržajno revidiran. [Službeni katalog](https://www.ncvvo.hr/ispitni-katalozi-za-drzavnu-maturu-2026-2027/) |

## Dokazi i postupak

- [Predmeti.csv](Predmeti.csv) rekonstruira izvor svakoga plana iz postojećeg `analiza/<plan>/Katalog.csv`, provjerava je li poveznica i dalje navedena na kataloškoj stranici i daje status otiska.
- [Poveznice.csv](Poveznice.csv) uspoređuje parove stranica–prilog. [Datoteke.csv](Datoteke.csv) ima jedan red po URL-u dokumenta s lokalnim i živim SHA-256, HTTP statusom, veličinom i dostupnim HTTP metapodacima.
- [Stranice.csv](Stranice.csv) bilježi devet pregledanih stranica s konačnim URL-om, HTTP statusom i javno objavljenim datumima te SHA-256 dohvaćenoga HTML-a. [Objave.csv](Objave.csv) izdvaja relevantne objave pronađene u aktualnoj kategoriji ili službenoj pretrazi. U pregledanim izvorima nema nove ni uklonjene poveznice prema polaznoj tablici. [Kategorija vremenika](https://www.ncvvo.hr/kategorija/drzavna-matura/kalendar-polaganja/)

Pokretanje iz korijena `podaci`: `python alati/provjera_kataloga.py`. Alat radi nad službenim HTTPS poveznicama, dohvaća dokumente u dijelovima radi hashanja i sprema samo metapodatke. Ponovljena provjera može zabilježiti nove datume, preusmjeravanja ili drugačiji HTML otisak zbog promjena na webu.

Provjera pokriva privitke istaknute na službenom katalogu i kalendarima, novosti državne mature i prvu stranicu rezultata četiriju ciljanih pretraga NCVVO-a. Podudaranje otiska potvrđuje byte‑za‑byte istovjetnost evidentirane datoteke. Opseg ne uključuje tumačenje pojedinačnih datuma i vremena iz kalendarskih tablica, usporedbu s ranijim inačicama kojih nema u evidenciji ni povijest promjena svakog PDF-a.
