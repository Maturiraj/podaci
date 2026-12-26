# Hrvatski jezik 2026./27. — analiza za doradu skripti

**Aktualno** · [Nova matrica, revizija i dopune](Faze.md). Ostatak ove stranice opisuje raniju snimku. Posebno su se promijenile veze H18, H23 i H24 te statusi pregleda.

[Ispravci s retcima koda](Ispravci.csv) · [Pitanja](Pitanja.csv) · [Ishodi](Ishodi.csv) · [Poglavlja](Poglavlja.csv) · [Red za pregled](Za-pregled.csv) · [Postupak](../README.md)

## Što prvo promijeniti

1. **Esej u 27. poglavlju.** Učeniku s 451 riječi provjera pogrešno prijavljuje izlazak iz raspona. Onaj s 350 dobiva prolaznu oznaku za duljinu. Cilj je najmanje 440 riječi. Tolerancija od 10 % pri vrednovanju dopušta donju granicu 396, ali 396 nije preporučena duljina. Uskladiti tekst, kviz, pojmovnik, pokazivač, provjeru, upute za AI i trajanje od 160 minuta. Bodovanje iznosi najviše 30 od ukupno 110 bodova. [Katalog, str. 25–28](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=25).
2. **Godišnji izbor.** Svih 28 datoteka ima oznake za 2026. U 181 pojavljivanje ulaze i ponovljene navigacije. Uvesti zajednički popis djela s [22. stranice kataloga](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=22). Provjeriti stvarne lekcije za Matoša i Šimića u poglavljima 12 i 13. U [dokazima](Dokazi-skripti.csv) pretraga brojeva može uključiti nepovezan kod.
3. **Sažetak u 28. poglavlju.** Zadržati 200–250 riječi. Vježbati 80 minuta, tri kriterija i najviše 18 bodova. Razlikovati savjete o parafraziranju od službenih pravila.
4. **Čitanje.** U svih osam novijih ispita zadatci 21–30 daju 80 pitanja za H31. Za početnu vježbu usporediti namjenu teksta (2026-I-21), podatak (22), stil (24) i autorov stav (28). Tražiti dokaz u tekstu za svaki odgovor. Za H32 odvojiti značenje iskaza od imenovanja figure. H32 je privremeno odredište i za nerazvrstana književna pitanja pa ukupni broj nije pouzdana mjera zastupljenosti.
5. **Plan i aplikacija.** [Plan](Plan.csv) ima 32, a [aplikacija](Skripte.csv) 28 poglavlja. H18 označava versifikaciju, dok 18 u aplikaciji obrađuje figure. Pregledati i H23 i H24 prije odluke o novim lekcijama. Više oznaka aplikacije predstavlja moguća mjesta za pregled.

## Kako čitati rezultate

Iz [odabranih dokumenata](Izbor.csv) za 37 rokova od 2010. do 2026. obrađeno je 58 testova A/B i osam jedinstvenih testova. [Ulazi](Ulazi.csv) sadrže i pomoćne pakete. Brojevi vrijede za objavljene knjižice iz te evidencije.

| Jedinice | Broj |
|---|---:|
| Testne čestice s dostupnim sadržajem | 5.120 |
| Esejske teme, uključujući alternative 2010. i 2011. | 78 |
| Sažetci | 8 |
| Izuzete čestice bez sadržaja u drugome roku 2020. | 16 |
| Ukupno zapisa | 5.222 |

Povezivanje i zadatak 58 broje se po pojedinačnim odgovorima. Kod eseja je naveden prvi tekst ili tema. Jedinice nisu bodovi. Od 2023. svaka knjižica ima 57 pojedinačnih zadataka i pet čestica 58. zadatka. U [pregledu godina](Po-godinama.csv) starija razdoblja imaju više rokova i razina.

## Rezultat pregleda

[Radna zbirka s rješenjima](Zbirka.md) · [Pokrivenost po zahtjevu](Pokrivenost.csv) · [Prvotnih 15 zahtjeva](Provjera-15.csv) · [Pregled 1.841 čestice](Provjera-1841.csv) · [Vježbe za uvoz](Vjezbe.csv)

Svih 65 ispitnih zahtjeva ima autorsku vježbu, odgovor ili kriterij i vezu na poglavlje plana. To je 100 % pokrivenosti **vježbama u ovom repozitoriju**. Nije potvrda da su sve lekcije u aplikaciji potpune, da je NCVVO potvrdio dodjele ili da se svaki zahtjev već pojavio na ispitu.

| Vrsta dokaza | Zahtjevi |
|---|---:|
| Testna čestica s pregledanom traženom radnjom | 42 |
| Zadaci pisanja povezani s današnjim kriterijima za sažetak i esej | 18 |
| Samo autorska vježba | 5 |
| Ukupno | 65 |

Za sažetak i esej kriteriji su skupne veze. Primjerice, 2026-I-S1 traži temu, namjenu, stav, osnovne misli i pojedinosti te pisanje svojim riječima (str. 8–9 PDF-a). Za 2026-I-E1 smjernice na str. 2 traže tezu, argumentaciju, vezu ulomka s djelom, kontekst i povezane odlomke. Iz jednog rada ne treba zaključiti da je u svakome povijesnom roku svaki današnji kriterij bio zasebno vrednovan.

### Kako su pregledane čestice

Polazište je svih 1.841 redaka sa statusom „Provjeriti” iz [verzije 293bf9b](https://github.com/Maturiraj/podaci/tree/293bf9b/analiza/HRV). Oznaka „Pregledano” znači da je Codex pregledao zahtjev pitanja za svrhu razvrstavanja. Korišteni su izdvojeni i skraćeni upiti, uputa i pojedini član povezivanja, parovi zapisa te kod nejasnih slučajeva odgovori i dijelovi polaznih tekstova. Puna čestica ponovno je izdvojena Python postupkom i provjerena prema sažetku SHA256. To potvrđuje istovjetnost zapisa. Nije provedena neovisna ljudska recenzija ni ponovno rješavanje svakog pitanja sa svim prilozima.

U odnosu na početno stanje 1.056 čestica promijenilo je ishod, a 356 poglavlje plana. Skupine se preklapaju. Usporedi stupce Ishod i Plan s posljednjim dvama stupcima u Provjera-1841.csv. Dodatno su pregledani 2022-IA-22, 2022-IB-22, 2022-IIB-24 i 2025-II-26. Nema preostalih zapisa s oznakom „Provjeriti”. [Red za daljnji pregled](Za-pregled.csv) obuhvaća zasebne skupine od 3.036 prijedloga, 239 tematskih pregleda i 86 okvira pisanja. Oni nisu bili u prioritetnoj skupini.

U 2.569 redaka programski je izdvojeno slovo odgovora, a u 32 crtice u ključu za 2020. Prazno polje znači da odgovor nije izdvojen. Za bodovanje treba provjeriti izvorni ključ. Oznake HRV su interne reference na stranice i retke kataloga. [Veze](Veze.csv) sadrže 5.894 veze među pitanjima i zahtjevima. Autorski zadatci ne ulaze u te brojke.

### Što je s prvotnih 15 zahtjeva?

Za 11 zahtjeva pronađen je primjer iz ispita. Primjerice, zadatak 2022-IIB-24 izričito traži da se razlikuje podatak od stava, a 2022-IIB-22 traži da se iz ograničenja putovanja zaključi što bi se dogodilo u drukčijim okolnostima. Za preostala četiri zahtjeva potreban je autorski primjer. Pronađena je još jedna pogrešna veza izvan te skupine. U 2022-IA-22 autor opisuje fotografiju, a pitanje traži podatak iz njegova teksta. Zbog toga je maknuta veza s grafičkim prikazima.

| Zahtjev bez sigurnog ispitnog primjera | Vježba u zbirci |
|---|---|
| HRV-15-002 | Izdvojiti izrečenu temu, svrhu i ideju pisma P. |
| HRV-17-012 | Iz tablice T izračunati udio posjeta i razlikovati posjete od broja osoba. |
| HRV-17-018 | Procijeniti primjerenost retoričkog pitanja u službenom zapisniku. |
| HRV-17-019 | Obrazložiti učinak izostavljanja podatka o natjecanjima na uvjerljivost prijedloga. |
| HRV-17-020 | Provjeriti tvrdnju o svim učenicima prema uzorku, interesu autora i drugome izvoru. |

[Bez-primjera.csv](Bez-primjera.csv) prati samo povijesne veze. Tu je i 88 dodatnih zapisa kojima su dodijeljene zasebne autorske aktivnosti. To su 40 kurikulumskih ishoda, 21 zapis za čitanje, 21 zapis šireg izbora za esej i šest zapisa godišnjeg izbora. Ista se djela ponavljaju u različitim ulogama. Riječ je o vježbama i nacrtima za skripte, a ne o cjelovitim poglavljima.

### Obnova

Iz korijena repozitorija pokreni sljedeće naredbe uz lokalnu arhivu i susjedni repozitorij skripti. Za provjeru već objavljenih tablica dovoljna je zadnja naredba.

~~~sh
python alati/hrv_revizija.py
python alati/analiza.py HRV
python alati/provjeri_analizu.py
~~~

[Odluke.csv](Odluke.csv) čuva oznaku za svaku od 1.841 čestice i prvotne veze. [Python postupak](../../alati/hrv_revizija.py) primjenjuje te oznake i čuva revizije s drugim potpisom. [Generator vježbi](../../alati/hrv_vjezbe.py) odbija promijenjen katalog dok se sadržaj ne pregleda. Tablice za uvoz, zbirka i matrica obnavljaju se zajedno. Aplikacija nije promijenjena.
