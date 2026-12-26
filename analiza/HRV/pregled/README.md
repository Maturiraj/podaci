# Hrvatski jezik — pregled preostalih zapisa

**Nakon prvog prolaza** · Svih 2.024 retka iz Za-rucni-pregled.csv imaju dodatni prijedlog u [radnoj matrici](../Radna-matrica.csv). [Objašnjenje metoda i statusa](../Faze.md) · [Usporedna provjera](Kontrola.csv) · [Odluke o razlikama](Prosudba-razlika.csv). Brojevi ispod opisuju automatski korak prije dodatne procjene.

Uspoređeno je svih **3.361 zapisa** s lokalnom arhivom od **140 PDF dokumenata**. Upareno je svih 3.275 čestica testa prema roku, broju, vrsti i stranici. Iz svake od 86 stavki pisanja izdvojen je trag o vrsti zadatka na pripadajućim stranicama. Strojna dodjela ishoda temelji se na traženoj radnji i sadržaju pitanja te na ispitnom području kad je poznato. U slučajevima bez dovoljno jasnog dokaza zadržana je prvotna oznaka samo radi usporedbe. [Red za pregled](../Za-pregled.csv) · [Rezultati](Veze-pregleda.csv)

| Ishod ovog prolaza | Zapisi | Primjena |
| --- | ---: | --- |
| Potvrđen obrazac | 740 | Pravilo nad izdvojenim sadržajem daje isti ishod i poglavlje kao početna tablica. |
| Ispravak prema obrascu | 511 | Pravilo daje drugi ishod ili poglavlje. Promijenjeno je 142 odredišta u planu. To su prijedlozi za predmetnu provjeru. |
| Potvrđena samo domena | 55 | Pitanje upućuje na polazni tekst, a dio suvremene knjižice potvrđuje vrstu čitanja. Predloženo je samo poglavlje H31 ili H32. |
| Okvir vježbe | 86 | Potvrđena je vrsta pisanja, 78 eseja i osam sažetaka. Predložen je H27 ili H28. Zasebni aktualni ishodi ostavljeni su prazni. |
| Potrebna recenzija | 1.969 | Čestica je povezana s dokumentom, ali tražena radnja ili kontekst još ne daju dovoljno siguran ishod. |

## Kako provjeriti vezu

- Čestica **2026-I-5** upitom traži na što se izraz odnosi. Predlaže se HRV-15-010, upućivački odnos, umjesto HRV-16-001, učinak književne sastavnice. H32 ostaje.
- Čestica **2026-II-40** traži odluku o stihu, strofi ili rimi na primjeru. Pravilo predlaže H18 i HRV-18-004. Recenzent treba provjeriti razlikuje li se tražena radnja od određivanja značenja pojma, koje bi pripadalo HRV-18-002.
- Ako pitanje samo spominje stilsku figuru, a zapravo traži tumačenje, riječ koja označava figuru nije dovoljna za prijenos u H17. Sličan oprez vrijedi za uzrok i posljedicu kad se bez polaznog teksta ne može utvrditi je li veza izričito navedena.

Posebna provjera primijenila je iste obrasce na 1.845 ranije pregledanih zapisa. U 175 je pronađen dovoljno određen strojni signal. **154 od 175** slagalo se s prethodnom oznakom ishoda. Najbolje slaganje imalo je razvrstavanje po razdoblju, 93 od 94. To mjerenje opisuje slaganje na podskupu koji su obuhvatila oba pregleda. Oznake „Potvrđen obrazac” i „Ispravak prema obrascu” opisuju rezultat pravila. Nijedna oznaka ne znači neovisnu predmetnu recenziju.

## Datoteke

- [Veze-pregleda.csv](Veze-pregleda.csv) sadrži jedan red po predmetnoj stavci. Čuva izvorni i predloženi ishod i plan, status, kratko obrazloženje, službeni URL, fizičku stranicu PDF-a i SHA-256. Paketi ZIP mogu sadržavati više knjižica. Polje SHA256 povezuje točan dokument s indeksom. Kod čestica testa drugi SHA-256 potpisuje izdvojenu česticu. Kod pisanja provjerava se vrsta zadatka, pa je polje potpisa čestice prazno.
- [Skupine.csv](Skupine.csv) okuplja retke s istom predloženom vezom i istom vrstom dokaza. Za svaku skupinu daje broj i najviše tri ID-a za ručni pregled.
- [Za-rucni-pregled.csv](Za-rucni-pregled.csv) izdvaja 2.024 retka bez dovoljno pouzdane dodjele ishoda. Među njima je 55 potvrđenih po domeni. Za njih prvo treba pročitati traženu radnju uz polazni tekst, ponuđene odgovore ili vizualni prilog.

Pravila ne rješavaju test, ne provjeravaju ključeve i ne utvrđuju pokrivenost lekcija aplikacije. Tablice ne sadrže izvorni tekst zadataka ili odgovora. Izvorne tablice ostale su polazište za usporedbu. [Katalog HRV 2026./2027.](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf)

## Obnova

Iz korijena repozitorija pokreni postupak s lokalnim direktorijem objekata. Svaki je objekt u poddirektoriju s prvim dvama znakovima SHA-256. Sadržaj se provjerava prije izdvajanja. Koristi se postojeći parser koji povezuje broj čestice sa stranicom knjižice. Polje izvora nikad se ne koristi za mrežno preuzimanje.

```sh
python alati/hrv_pregled.py --objekti /workspace/izvori-skripti/objekti
python alati/hrv_pregled_provjera.py
```
