# Od ispitnog pitanja do ispravka skripte

[Tablica napretka svih osam faza za 35 planova](../NAPREDAK.md) · [Katalozi i vremenici](../rokovi-obradeni/Katalozi/README.md)

[Pregled 35 planova i razina](Predmeti.csv) · [Prvi primjer — Hrvatski jezik](HRV/README.md)

Svaki red u pregledu predstavlja jedan plan. Razine A i B mogu imati odvojene planove. Stupac Faza razlikuje pripremljene izvore od obrade pitanja. Za [Hrvatski](HRV/Faze.md) postoji višegodišnja radna matrica. [Pilot za 12 planova](../pilot/README.md) proširen je na povijesne rokove svih 35 planova. Za izvore, ograničenja i naredbe za obnovu slijedi poveznice iz [tablice napretka](../NAPREDAK.md). Nakon obnove predmetnih datoteka pokreni `python alati/analiza.py` i `python alati/napredak.py`.

## Postupak za svaki plan

1. **Zaključaj izdanje.** Zabilježi godinu kataloga, verziju skripte i popis rokova. Usporedi `Ulazi.csv` s arhivom NCVVO-a. Za svaki rok, razinu i sastavnicu izaberi mjerodavnu knjižicu, priloge i ključ po SHA256 u `Izbor.csv`. Evidentiraj dvostruke objave, zamjene i nedostupne izvore.
2. **Razdvoji zadatke.** Jedan red predstavlja najnižu samostalno rješivu jedinicu. Sačuvaj broj, oznaku roka, izvor i stranicu. Zasebno vodi alternative, izuzete zadatke i zadatke bez ključa. Provjeri očekivane brojeve za svaku povijesnu inačicu. Za slušanje dodaj identifikator snimke i vrijeme, za grafiku oznaku priloga, za otvorene odgovore kriterije i korake.
3. **Predloži veze.** U `Katalog.csv` odvoji ispitne zahtjeve od dodataka. Usporedi radnju pitanja i traženi dokaz s tekstom ishoda. Razlikuj gradivo zadatka od pojmova u netočnim odgovorima. Odvojeno zapiši poglavlje plana i stvarnu lekciju u aplikaciji. Prazna oznaka traži pregled sadržaja.
4. **Provjeri u oba smjera.** Iz pitanja se mora doći do izvora i zahtjeva. Za svaki zahtjev bez primjera pregledaj `Bez-primjera.csv`. Ako povijesnog primjera nema, predvidi novu vježbu i označi je kao autorsku. Ne briši ishod zbog male učestalosti. Uspoređuj rokove istog formata preko `Po-godinama.csv`.
5. **Provjeri skriptu.** Uključi sadržaj, kvizove, upute, bodovanje, vrijeme, validaciju, objašnjenja i povratne informacije. U `Ispravci.csv` upiši dokaz, izvor, izmjenu i način provjere. P0 može učenika izravno navesti na pogrešnu odluku na ispitu. P1 označava ostale dopune ili provjere.
6. **Pregledaj i sačuvaj odluku.** Otvori izvor iz `Pitanja.csv`, provjeri cijeli zadatak s prilogom, ključem i katalogom. Prvih osam stupaca retka iz `Za-pregled.csv` kopiraj u `Revizije.csv`, ispravi oznake, dodaj obrazloženje i potpis. Za više oznaka koristi `|`. Čitaj brojeve kao tekst. Python odbija ponovljenu odluku ili drugi SHA256. Pri promjeni kataloga ponovno pregledaj i značenje postojećih oznaka.
7. **Zaključi izdanje** kad nema neobjašnjenih rupa u rokovima, veze su pregledane, svaki zahtjev ima provjerenu lekciju i primjer ili zabilježenu iznimku, a kritični ispravci imaju test. Prolaz tehničke provjere sam ne potvrđuje sadržaj. Objavu aplikacije vodi odvojeno.

## Pokretanje iz korijena repozitorija

```sh
python alati/analiza.py
python alati/provjeri_analizu.py
# Uz lokalnu arhivu, PyMuPDF i izvorni kod skripti
python alati/analiza.py HRV
python alati/provjeri_analizu.py
```

Prva naredba obnavlja zajedničke ulaze svih planova. Ne prepisuje Revizije.csv niti Izbor.csv. Druga provjerava javne tablice bez izvornih PDF-ova. Za ponovnu ekstrakciju vidi [obnovu](../Obnova.md). HRV čita Git objekt iz susjednog repozitorija `../skripte`. Pokretati bez optimizacije -O zbog kontrolnih uvjeta.

## Dodavanje predmeta

Jedino u `alati/predmet_<oznaka>.py` stavi pravila knjižice, prepoznavanje ostvarene radnje, očekivani broj jedinica, obradu ključa i pregled izvornog koda. Oznaka je mala, a crticu zamijeni podvlakom, npr. `mat_a`. Primjer je [predmet_hrv.py](../alati/predmet_hrv.py). Funkcija `run(k, data, pdftext, write, folder)` prima pakete, PDF indeks i zahtjeve u trojci data. Vraća redove po zaglavlju Pitanja.csv, rječnik oznaka i naslova lekcija te redove Ispravci.csv. ID ispita počinje godinom. Dodaj provjere formata u [test](../alati/provjeri_analizu.py).

Zajednička [obrada](../alati/analiza.py) primjenjuje odluke i izrađuje popise, obrnute veze i statistiku. Mijenjaj je na jednome mjestu. Pri svakoj izmjeni ponovi obradu zahvaćenih predmeta i pregledaj razlike prije spremanja. U javne tablice idu analitičke oznake i reference, a izvorne knjižice i zvuk ostaju u zasebnoj arhivi.
