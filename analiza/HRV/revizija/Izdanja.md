# Hrvatski jezik · provjera matrice i izdanja

## Koja verzija otvara koju vježbu

| Verzija | Skripte | Vježbe | S uputom ili primjerom | Provjera |
|---|---|---:|---:|---|
| [Objava app #54](https://github.com/Maturiraj/app/commit/8872ca32851832953863bf200b3b1e1c427adc0a) | 00288b0 | 206 | 65 | [Zabilježena provjera izdanja](../../../provjera/Skripte-2027.md) |
| [Prijedlog app #57](https://github.com/Maturiraj/app/commit/d618c162d62e524820da7928f828ad3cd3c04cc5) | f4535a4 | 206 | 153 | [21 nalaz u kodu](Nalazi-App57.csv) i usporedba sadržaja s izvozom |
| [Ispravak skripte #32](https://github.com/Maturiraj/skripte/pull/32) | 417ad69 | 206 | 153 | Lokalna provjera odabira zadatka u pregledniku |
| [Upute #39](https://github.com/Maturiraj/skripte/pull/39) | 63ae43f | 206 | 206 | 53 nove upute uz postojeće zadatke |

[Prvih 65 primjera](Provjera-PR15.csv) zadržava isti uvod, pitanje, uputu, polazište, odgovor i rutu u oba zaključana izdanja. [Dodatnih 88](Kurikulum.csv) proširuje postojeće vježbe. To nije 88 novih zahtjeva NCVVO-a. Za usporedbu su korištene zaključane verzije modula, bez zaključivanja o trenutačnoj produkciji na temelju stanja grane. Prijedlog #57 ne uključuje kasnije ispravke skripti #27 i #32.

## Radna matrica i kasnije odluke

Za svaki ID iz [radne matrice](../Radna-matrica.csv) provjereni su stari par ishoda i plana u [pojedinačnoj prosudbi](../../../rokovi-obradeni/HRV/Provjerene-veze.csv), konačni par u [aktivnim vezama](../../../rokovi-obradeni/HRV/Aktivne-veze.csv) i ruta do vježbe s odgovarajućim identifikatorom.

| Razlika prema početnom prijedlogu | Zapisi |
|---|---:|
| Isti ishod i poglavlje | 2 943 |
| Promijenjen samo ishod | 1 214 |
| Promijenjeno samo poglavlje | 554 |
| Promijenjeno oboje | 495 |
| Ukupno | 5 206 |

Primjer je 2010-IA-1. Prijedlog HRV-18-003 zamijenjen je s HRV-16-002 zbog razlikovanja pravaca prema obilježjima pjesama. Poglavlje pitanja ostaje H32. Učenik otvara srodnu vježbu na `/skripte/hrv/h32#HRV-16-002`. Vježba nije preslika povijesnog pitanja.

Brojevi mjere promjene oznaka, uključujući djelomične veze i povijesne razlike. Nisu broj pogrešno bodovanih zadataka. Redci s nepotvrđenim ključem ostaju otvoreni. Za 16 izuzetih čestica nema aktivne veze. Provjera izvornog koda čuva ranije nalaze, uključujući djelomičnu provjeru vrsta eseja. [Šest oglednih radova](../pisanje/README.md) ne pokriva svaku moguću temu.

## Ponovljiva provjera

U susjednim repozitorijima app i skripte moraju biti dostupni navedeni Git objekti. Za #57 po potrebi dohvatiti granu PR-a. Iz korijena podaci pokrenuti `python alati/hrv_izdanja.py` i `python alati/hrv_regresija.py`.

Prije zakrpe prijelaz s HRV-15-001 na HRV-15-002 na istoj stranici H32 ostavljao je prvi zadatak. Osvježavanje je prikazivalo drugi. Nakon zakrpe lokalni Chromium na 375 i 1280 px otvorio je svih 206 poveznica po širini. Provjereni su pitanje, unos, prikaz oglednog odgovora i skrivanje odgovora pri prijelazu. U poglavljima s više zadataka provjeren je povratak na prethodni nacrt i ponovni prijelaz na posljednji. Prošlo je 345 testova skripti i sigurnosti. Provjera ne uključuje stvarni plaćeni račun.

Za ponovno pokretanje u lokalnom sastavu sa skripte 417ad69 i Playwrightom pokrenuti `PORT=3340 node alati/hrv_poveznice.cjs ../skripte/app/skripte/data/hrv-components/vjezbe2027.json` uz putanju do istog modula koji koristi poslužitelj.

## Šest zahtjeva bez izravne povijesne veze u uputi ili testu

Na dan ove provjere, među 65 kataloških stavki šest nema punu vezu preko testnog pitanja ili upute za pisanje s potvrđenom ljestvicom. Za tri od njih postoji zaseban dokaz u [kriterijima pisanja](../../../rokovi-obradeni/HRV/Kriteriji-pisanja.csv). Usporedba kataloga 2023.–2027. daje 24 veze s 16 povijesnih zadataka i tri referentna retka za 2027. Provjerena je prisutnost kriterija u ljestvici primjenjivoj na pojedinu vrstu rada. To ne znači da je svaka uputa izrijekom zahtijevala taj postupak. Redci 2027. nemaju povijesni zadatak.

| Stavka | Učenikov rad i način provjere | Ograničenje |
|---|---|---|
| HRV-20-006 | H28 traži izbor između zamjene zastora i priprema za natjecanje. Objašnjenje povezuje pripreme s mogućim porastom posjeta. | [Tablica 10](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=24) vrednuje izbor pojedinosti u cijelom sažetku. |
| HRV-21-007 | H27 zamjenjuje razgovorne izraze o Hamletu dvama preciznim glagolima. | Formulacija na str. 21 završava riječima „i rasponu”. [Opisivač na str. 27](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=27) razjašnjava raspon i stil. Širinu rječnika treba procijeniti u cjelovitom eseju. |
| HRV-21-008 | H27 povezuje monolog i predstavu u predstavi s tragedijom osvete. Ogledni odgovor objašnjava funkciju postupaka. | Ista ljestvica traži dosljednu i točnu uporabu pojmova kroz rad. |
| HRV-17-018 | H31 traži zamjenu retoričkog pitanja rečenicom za zapisnik i procjenu promjene učinka na publiku. | Za punu povijesnu vezu treba pronaći procjenu učinka, a ne samo prepoznavanje postupka. |
| HRV-17-019 | H31 ispituje posljedice uklanjanja alternativnog objašnjenja rasta posjeta na uvjerljivost prijedloga. | Ostaje otvorena povijesna veza s procjenom odnosa strukture i namjene. |
| HRV-17-020 | H31 traži procjenu tvrdnje o svim učenicima, uz veličinu i sastav uzorka, grafičko isticanje postotka i interes oglašivača. | Povijesno pitanje o čitanju postotka samo po sebi ne dokazuje procjenu vjerodostojnosti. |

Ponovljiva provjera kataloga i otisaka koristi `python alati/hrv_kriteriji.py` s lokalnim izvornicima. [Obje provjere PR-a 32](https://github.com/Maturiraj/skripte/actions/runs/51918797857) prošle su na 417ad69.

## Primjena na novim primjerima · skripte #33

U [34 ponovno razmotrene čestice](../../../rokovi-obradeni/HRV/Procjena-teksta.csv) nije potvrđena puna veza s preostala tri zahtjeva za procjenu. Na primjer, 2024-I-30 traži prepoznavanje obilježja koje pridonosi objektivnosti izlaganja. To nije provjera istinitosti iznesene tvrdnje. Pitanje 2025-II-26 traži ulogu uvoda, bez procjene koliko je odabrani ustroj uspješan. Uzorak obuhvaća srodne oznake iz postojećeg pregleda, bez tvrdnje da takvih pitanja drugdje nema. `python alati/hrv_procjena.py` provjerava otiske izvornika i stranice. Razlozi za zadržavanje ranije oznake zapisani su zasebno.

[PR 33](https://github.com/Maturiraj/skripte/pull/33) na 7409a3e uvodi dodatnu vježbu nakon otvaranja oglednog odgovora za svih šest stavki. Učenik na novom primjeru provjerava može li odabrati bolje obrazloženje. Ostaje 206 osnovnih zadataka. Uspjeh u dopunskoj vježbi ne mijenja oznaku „Svladano”.

| Vježba | Što se dodatno procjenjuje |
|---|---|
| HRV-17-018 | Kako upit na plakatu može djelovati na nove sudionike akcije čišćenja |
| HRV-17-019 | Koja informacija mora doći prva u hitnoj obavijesti o polasku |
| HRV-17-020 | Može li anketa o udobnosti potvrditi tvrdnju iz oglasa o utjecaju na zdravlje |
| HRV-20-006 | Koje pojedinosti ne smiju nestati iz sažetka o uštedi vode |
| HRV-21-007 | Kako obrazložiti Antigonin izbor preciznim glagolom i primjerenim stilom |
| HRV-21-008 | Kako se dramska ironija povezuje s učinkom prizora u Noveli od Stanca |

Lokalno je na zasebnoj grani prošlo 350 testova skripti i sigurnosti. Privremeni zajednički sastav s #32 imao je stablo 52286bc652fa0ce5a65727e775ab7b14b649e435 i prošao 351 test. Na oba sastava [Chromium](../../../alati/hrv_primjena.cjs) na širinama 375 i 1280 px prošao je po 18 izbora na svakoj širini te provjerio obnovu odabira, nacrta i samoprocjene nakon osvježavanja. Za zajednički sastav postaviti `S_POVEZNICAMA=1` da prijelazi unutar poglavlja idu izravno na novi fragment adrese. Ova provjera ne potvrđuje objavu.

[GitHub provjere za PR 33](https://github.com/Maturiraj/skripte/actions/runs/51919666707) prošle su na 7409a3e.

## Dodatna primjena za jedinstvenu razinu 2023.–2026.

[PR 36](https://github.com/Maturiraj/skripte/pull/36) na [a935140](https://github.com/Maturiraj/skripte/blob/a935140ceaa0c3e604e6b6544e613b78d4a6d40d/app/skripte/hrv/Dokaz.jsx) dopunjava sedam ishoda s deset vlastitih primjera. [Veze na povijesne zadatke](Dodatna-primjena.csv) pokrivaju svih 18 djelomičnih dodjela iz razdoblja jedinstvene razine (2023. nema takvih zapisa). Primjer služi za uvježbavanje onoga što povijesno pitanje nije izravno ispitalo. Stupac ograničenja zadržava izvornu prosudbu. Nema pretvaranja djelomičnih veza u pune.

U H31 učenik povezuje izabrani stilski postupak s učinkom na čitatelja, uspoređuje strukture, odvaja vrednovanje od provjerljivoga podatka te obrazlaže svrhu teksta. U H03 vježba književnopovijesne podatke na Juditi i Osmanu iz napomene uz tablicu 6 kataloga, bez proširivanja obveznog popisa na sve naslove iz starijih ispita. Primjeri imaju zasebne lokalne unose i ogledne odgovore. Učenik sam uspoređuje tekst, bez automatskih bodova.

Na zasebnoj grani prošlo je 347 testova. [Preglednička provjera](../../../alati/hrv_dokaz.cjs) na širinama 375 i 1280 px otvorila je svih deset primjera, provjerila objašnjenje, izmjenu, glavni odgovor, zadržavanje teksta nakon osvježavanja i nepromijenjen pokazatelj napretka. Ponoviti uz `PORT=3340 node alati/hrv_dokaz.cjs` i odgovarajući lokalni sastav aplikacije. Tablicu veza generira `python alati/hrv_dodatna_primjena.py ../hrvdok27`.

Zajednički lokalni sastav aplikacije 996ac36 uključio je prijedloge skripti #27, #32–36 (stablo 8792c2d28d0c2db63aa6570664b03646f28df456) i ispiti #8 d3d7c6f. Prošao je 361 test skripti i sigurnosti. Na obje širine prošla je provjera deset novih vježbi i šest iz #33, uključujući odabir svih 18 mogućnosti i povratne informacije. To je privremeni sastav, bez spajanja ili produkcijske objave.

[Obje GitHub provjere za #36](https://github.com/Maturiraj/skripte/actions/runs/51924623014) prošle su na a935140.

## H16 · Gospoda Glembajevi

[PR 37](https://github.com/Maturiraj/skripte/pull/37) na [dab3138](https://github.com/Maturiraj/skripte/blob/dab3138faf1b40aa591b55b2b0d56e14af80b769/app/skripte/data/hrv-components/poglavlje16.jsx) ispravlja sadržaj u H16. Ishod HRV-18-001 i ranije prosudbe u [matrici](../../../rokovi-obradeni/HRV/Provjerene-veze.csv) ostaju isti. Zajednička vježba H03 provjerava autora, djelo i razdoblje. Poseban kviz u H16 provjerava rodbinske veze u drami.

| Izvor | Nalaz i primjena |
|---|---|
| [2012-IIB-39](https://www.ncvvo.hr/wp-content/uploads/2011/03/HRVB12jesen.zip), PDF 18–19, ključ 1 i [2015-IIB-35](https://www.ncvvo.hr/wp-content/uploads/2014/03/HRVB15jesen.zip), PDF 16–17, ključ 1 | U početnom sadržaju f4535a4 i analizatoru ime Beatrice povezivalo se s maćehom. U drami je to Leoneovo obraćanje Angeliki, udovici njegova brata Ivana. Barunica Charlotte Castelli druga je supruga Ignjata. Uklonjena je i nepotkrijepljena tvrdnja o zanimanju. |
| [Drama, izdanje 1999.](https://archive.org/details/krleza-miroslav-gospoda-glembajevi-1999), PDF 7, 22–23, 30–31, 39–40 i 72–75 | Usporediti Fabriczyjevo i Leoneovo tumačenje Ivanova pada, prikaz smrti Alis u novinama s Leoneovom sumnjom i izvještaj o majčinoj smrti s optužbom. U slučaju Rupert-Canjeg razlikovati Pubinu obranu od Leoneova pokušaja pomoći. |
| [Prijelaz II. u III. čin](https://archive.org/details/krleza-miroslav-gospoda-glembajevi-1999/page/n92/mode/1up) i [završetak](https://archive.org/details/krleza-miroslav-gospoda-glembajevi-1999/page/n119/mode/1up) | Odvojiti Ignjatov pad, vijest o smrti i liječničko objašnjenje. Razgovor Leonea i Angelike o borbi s obiteljskim nasljeđem pripada trećem činu. Publika čuje slugu, a završni zvuk iz vrta dio je didaskalije. |
| [Krležijana, Drame](https://krlezijana.lzmk.hr/clanak/drame), [natuknica o drami](https://krlezijana.lzmk.hr/clanak/gospoda-glembajevi-drama-u-tri-cina-iz-zivota-jedne-agramerske-patricijske-obitelji) i [HNK Zagreb](https://www.hnk.hr/hr/drama/predstave/gospoda-glembajevi/) | Citatnik razdvaja 13 kratkih navoda od 27 prepričavanja i podataka. Osam izvoda istaknuto je i iznad popisa. |

Lokalno je prošlo 355 testova skripti i sigurnosti te provjera zaštite ključeva. [Regresijski testovi](https://github.com/Maturiraj/skripte/blob/dab3138faf1b40aa591b55b2b0d56e14af80b769/__tests__/skripte/hrv-glembajevi.test.js) provjeravaju prepoznavanje likova, filtre po činu, obje vrste kopiranja, pretragu i favorite. [Chromium](../../../alati/hrv_glembajevi.cjs) na 375 i 1280 px provjerava i spremanje nakon ponovnog učitavanja. Za provjeru uz pokrenut lokalni sastav pozvati `PORT=3352 node alati/hrv_glembajevi.cjs`. Provjera se odnosi na prijedlog izmjena. Nakon odobrenja ponoviti je u sastavljenoj aplikaciji i na odobrenom izdanju.

[Obje GitHub provjere za H16](https://github.com/Maturiraj/skripte/actions/runs/51930198027) prošle su.

## H12–H15 · provjera prema izvornicima

[PR skripti #38](https://github.com/Maturiraj/skripte/pull/38) · `281405d6eb6246954853ee7e974956ee8ca36418` · [testovi](https://github.com/Maturiraj/skripte/blob/281405d6eb6246954853ee7e974956ee8ca36418/__tests__/skripte/hrv-lektire.test.js)

| Poglavlje | Provjerena mjesta |
| --- | --- |
| [H12 · Judita](H12.md) | Posveta, dvostruki i prijenosni srok, šest pjevanja, 40 ulomaka s brojevima stranica. |
| [H13 · Dubravka](H13.md) | Raspored skazanja, govor o mitu, izvještaj o čudu, završna himna i stih. |
| [H14 · Smrt Smail-age Čengića](H14.md) | Govornici, raspored događaja i granice zaključivanja o aginoj smrti. |
| [H15 · Prijan Lovro](H15.md) | Okvir pripovijedanja, slijed događaja, likovi i razlika između navoda i tumačenja. |

Na samom PR-u prošla su 352 lokalna testa i zaštita ispitnih ključeva. U pregledniku se na 375 px na osnovi f4535a4 pojavio povremeno prazan prikaz H15. U lokalnom sastavu s promjenom ChapterWrapper iz [#34](https://github.com/Maturiraj/skripte/pull/34) svih osam kombinacija poglavlja i širina 375 i 1280 px prošlo je [provjeru Chromiumom](../../../alati/hrv_lektire.cjs). Provjeravaju se otvaranje kartica, sadržaj pregleda radnje, 40 zapisa u dinamičkom citatniku, kopiranje u međuspremnik, pojmovnik, otvaranje kviza i horizontalno prelijevanje stranice. U H12 dodatno pretraga i filtar. Pokrenuti `PORT=3352 node alati/hrv_lektire.cjs` uz lokalni sastav. Provjera ne potvrđuje svaki pojedinačni navod izvan opisanih mjesta. Prije izdanja ponoviti s odobrenim verzijama modula.

[Obje provjere za H12–H15 na GitHubu](https://github.com/Maturiraj/skripte/actions/runs/51932029438) prošle su.

## Upute za 53 dodatne vježbe · skripte #39

[Prijedlog 63ae43f](https://github.com/Maturiraj/skripte/commit/63ae43f80daa6c38bf1f18028ce3e667fa2cc0b4) zadržava svih 206 oznaka i redoslijed iz izdanja f4535a4. Svih 153 zadatka s ranijim uputama ostala su nepromijenjena. Dodatne [upute](../upute-primjena.txt) odnose se na 32 uvodne vježbe, osam prepričanih prizora i 13 zadataka uz tekstove i podatke. Broj 206 označava vježbe. Njime se ne mjeri broj ishoda ni njihovo ostvarenje u nastavi.

[Devet dorada oglednih odgovora](../dorade-primjena.txt) obuhvaća sljedeća mjesta.

- H01-E1 razlikuje srdžbu prema Agamemnonu na početku [Ilijade](https://www.gutenberg.org/ebooks/2199) od postupanja prema Hektoru i susreta s Prijamom u XXIV. pjevanju. H04-E8 razlikuje pobunu od Daut-pašine naredbe u [Osmanu](https://archive.org/details/ivan-gundulic-osman-1999), XX., stihovi 349–368.
- H06 i H21 razlučuju službu zamjenice i način zamjene objektne surečenice. H08 razlikuje Gregorovo prvo pitanje od kasnijih briga oko posla. H12 objašnjava što se može zaključiti iz dvaju datuma. H16 odvaja događaj od zaključka o krivnji.
- H28 zadržava trajanje pokusa i razlog za oprez. H32-B6 povezuje ključ iz omotnice s povratnom kartom prema radnjama koje tekst izrijekom navodi. Pitanje imenuje oba ulomka. U H31-B3 pitanje sada traži provjeru prosjeka ulazaka po polasku.

[Izvoz](../../../alati/hrv_upute.py) nadograđuje nepromijenjeni izvoz PR-a 22. Za usporedbu s kodom pozvati `python alati/hrv_upute.py PUT_DO_VJEZBE2027_JSON --provjeri`. Za pokrenutu lokalnu aplikaciju pozvati `PORT=3352 node alati/hrv_upute.cjs PUT_DO_VJEZBE2027_JSON`. [Chromium](../../../alati/hrv_upute.cjs) na širinama 375 i 1280 px provjerio je 53 zadatka, otvaranje pomoći prije prikaza rješenja, očuvanje unosa, prikaz rješenja i širinu stranice. U H12 i H32 provjeren je i nacrt nakon osvježavanja. Nakon zadnje dorade odgovora H01 i H04 ponovljena je provjera svih sedam dodatnih zadataka tih dvaju poglavlja na objema širinama.

Lokalna provjera modula za #39 obuhvatila je 346 testova i provjeru zaštite ključeva. [GitHub provjere](https://github.com/Maturiraj/skripte/actions/runs/51933377118) prošle su.

## Povijesne iznimke uz H12–H16

Brojevi se odnose na čestice prema konačnom poglavlju pitanja. [Katalog 2026./2027., tablica 4](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=15) na tiskanoj stranici 13 navodi Dubravku, Smrt Smail-age Čengića, Prijana Lovru i Gospodu Glembajeve. [Napomena o epovima](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=18) na tiskanoj stranici 16 uključuje Juditu i Osmana. [Godišnji izbor za školski esej](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=22) nalazi se na tiskanoj stranici 20. U #38 [c67185d](https://github.com/Maturiraj/skripte/commit/c67185dd38855f458307ccf90005fd0033dba9ca) ažurirana je uputnica u H12. Pregled u Chromiumu odnosi se na prethodni commit, bez te promjene jedne rečenice.

| Poglavlje | Puna veza iz ranije prosudbe | Djelomična veza | Bez ključa | Bod svima |
|---|---:|---:|---:|---:|
| H12 | 20 | 0 | 2 | 0 |
| H13 | 23 | 1 | 0 | 0 |
| H14 | 18 | 0 | 0 | 0 |
| H15 | 13 | 13 | 0 | 0 |
| H16 | 51 | 20 | 11 | 1 |
| Ukupno | 125 | 34 | 13 | 1 |

[Pregled 48 iznimaka](Iznimke-H12-H16.csv) izdvaja 34 zadatka u kojima se veza s autorom ili područjem može održati, ali pitanje traži dodatno djelo ili biografski podatak. Razvrstani su prema potrebnom predznanju i predloženoj uporabi. Primjerice, poznavanje drugih drama glembajevskog ciklusa ne treba učiniti preduvjetom za čitanje Gospode Glembajevih. Za 13 otvorenih čestica vrijedi [provjera zimskog roka](../pregled/Provjera-2010.md). Posebno je označen slučaj 2012-IA-39 s više opravdanih čitanja. [Alat za obnovu](../../../alati/hrv_lektire_iznimke.py) provjerava da sve oznake odgovaraju aktivnim vezama. Ne mijenja izvorne odluke ni zbroj potvrđenih veza.

[Obje GitHub provjere za H12–H15 na c67185d](https://github.com/Maturiraj/skripte/actions/runs/51933748675) prošle su nakon ispravka broja stranice.

## Zajednička lokalna provjera do #39 i ispravak H31

Osnova je app 8872ca3 sa zasebno sastavljenim modulima ispiti #8 d3d7c6f i skripte na f4535a4. U lokalni indeks skripti ušli su #27 1e45c91, #32 417ad69, #33 7409a3e, #34 6ed22a2, #35 2daa9a2, #36 a935140, #37 dab3138, #38 c67185d i #39 63ae43f. [Provjera sastava](../../../alati/provjeri_sastav_39.py) uspoređuje stablo i svih 69 izmijenjenih datoteka. Za Vjezbe.jsx i njegov test uspoređuje i zbroj dodanih i uklonjenih redaka kroz više PR-ova. Argument je put do radne kopije s tim indeksom. Riječ je o lokalnom pokusu bez promjene zaključanih modula u aplikaciji.

Prošlo je 2865 testova iz 173 datoteke uz šest odgođenih testova. Prošla je provjera izolacije i odsutnosti ključeva u javnim paketima ispita. U Chromiumu na 375 i 1280 px prošle su sljedeće provjere.

- [206 poveznica](../../../alati/hrv_poveznice.cjs) otvara odgovarajuće pitanje i ogledni odgovor. Povratak kroz povijest vraća nacrt pojedinog zadatka.
- [53 upute](../../../alati/hrv_upute.cjs) uz provjeru osvježavanja u H12 i H32, [šest primjena](../../../alati/hrv_primjena.cjs) i [deset vježbi obrazlaganja](../../../alati/hrv_dokaz.cjs).
- [H12–H15](../../../alati/hrv_lektire.cjs) i [H16](../../../alati/hrv_glembajevi.cjs), uključujući analizator i citatnik.
- [Razine Matematike](../../../alati/mat_razine.cjs) i [12 poglavlja Sociologije](../../../alati/soc_preglednik.cjs), uključujući provjeru obaju fontova, kartica, napretka i povratka na pojmovnik.

Pregledom konzole pronađena je pogreška u HRV-D13-019 koju sam odabir zadatka ne otkriva. Polazište članka već je sadržavalo podatke tablice pa su uz zasebnu tablicu ponovljena oba mjeseca i zaglavlje. [PR #40](https://github.com/Maturiraj/skripte/pull/40) a411602 uklanja drugu kopiju bez promjene ID-a i teksta zadatka. [Izvoz](../../../alati/hrv_tablica.py) može se provjeriti zastavicom `--provjeri` uz put do JSON-a iz #40 ili dodatno `--upute` za sastav s #39. Povijesni izvozi ostaju ponovljivi.

Nakon ispravka [provjera tablice](../../../alati/hrv_tablica.cjs) na obje širine potvrđuje sva tri retka, svaku ćeliju i izostanak upozorenja o jednakim ključevima. U kombiniranom testu vježbi prošlo je svih 13 provjera. Ukupni rezultat od 2865 odnosi se na sastav prije tog ispravka.

## Revizija nakon #40

| Prijedlog | Nalaz i izmjena | Provjera |
|---|---|---|
| [#41](https://github.com/Maturiraj/skripte/pull/41) 880d4aa | H29 i H27 povezuju tri cjelovite novele. Učenik prati kako se mijenja Forestova sumnja. | [Čitanje i poveznice](../../../alati/hrv_matos.cjs) |
| [#42](https://github.com/Maturiraj/skripte/pull/42) 670c8a4 | H27 ima šest godišnjih tema s uputom gdje pronaći tekst. Dok nema ulomka u zahtjevu, ostaju opisni komentari. Nema brojčane procjene. | Simulirani AI odgovor s najvišim ocjenama prethodno je prikazivao 30/30. Regresije obuhvaćaju oba puta prikaza i očuvanje nacrta. Nije korišten živi AI servis. |
| [#43](https://github.com/Maturiraj/skripte/pull/43) 82b9c07 | [19 uputa](Citanje.txt) umjesto samih bibliografskih oznaka, uključujući nacrte D22-001, 002, 003 i 005 i razliku između indicija i priznanja u H16. | [42 vježbe](../../../alati/hrv_prizori.cjs) na obje širine, prikaz polazišta i oglednog odgovora. |
| [#44](https://github.com/Maturiraj/skripte/pull/44) bf60944 | H18 ispravlja primjere stiha, strofe i rime te skener. | [Primarni izvori i ograničenja](H18.md) i [provjera skenera](../../../alati/hrv_stih.cjs). |

### Prizori i izvori

- [Camao](https://www.knjizevnost.hr/camao-antun-gustav-matos/) · Petrov telegram upozorava Foresta. Petar poslije povlači iskaz. Papiga donosi kravatu i ponavlja ljubavne riječi. Poslije tragedije nastavlja oponašati govor. Zato su važne i njezina uloga u razotkrivanju i groteska završetka. U digitalnom tekstu u opisu očiju stoji „naperio”, a u knjižici NCVVO-a 2015-IA na PDF stranici 8 „uperio”. Provjerena je knjižica SHA256 `4476b8a461939f89ae86eca83ff1088b1361250b9f156710533fb3c7952c706b`. Navod iz ispitne knjižice zadržava tu varijantu.
- [Cvijet sa raskršća](https://www.knjizevnost.hr/cvijet-sa-raskrsca-antun-gustav-matos/) · usporedba sa sokolom i završna personifikacija Avantire omogućuju tumačenje slobode i gubitka. [Kip domovine leta 188*](https://www.knjizevnost.hr/kip-domovine-leta-188-antun-gustav-matos/) · usporediti Pepičin pogled prema Banu i ponavljanje riječi „krišom”.
- [Gospoda Glembajevi, II. čin](https://archive.org/details/krleza-miroslav-gospoda-glembajevi-1999/page/n87/mode/1up) · u HRV-D15-004 i HRV-D21-004 razlikovati Leoneovu tvrdnju o Silberbrandtu i njegovo priznanje o vlastitom odnosu s barunicom. Priznanje nije dokaz prve tvrdnje.

[Izvoz uputa](../../../alati/hrv_prizori.py) povezuje 14 zahtjeva D15, pet D16, 19 D21 i četiri D22 s konkretnim mjestima za čitanje. Isti se prizor koristi za više pitanja. Uputa upućuje na vlastito izdanje, a cjelovit tekst nije ugrađen u svaku vježbu.

[Izvori uz 19 uputa](Provjera-citanja.md) objašnjavaju pet preciziranja u #43. Glasnik prepričava događaj u hramu, Melkior pomišlja na vagu, a Valpurga upozorava na Lucijinu poduku. U Strancu su odvojeni iskaz vratara i govor tužitelja. U Antigoni je uklonjena pretpostavka o više stražara.

### Zajednička provjera

[Alat za sastavljanje vježbi](../../../alati/hrv_sastavi_vjezbe.py) uzima put do repozitorija skripti s navedenim commitima i put do izlaznog JSON-a. S opcijom `--provjeri` uspoređuje datoteku bez pisanja. U H29-uvod čuva uputu iz #39 i ispravljeni odgovor iz #41. Zasebno uključuje #40 i #43, odbija neočekivane izmjene i provjerava 206 identifikatora s uputama. Izmjene u H29 još treba uskladiti pri odobrenom spajanju.

U lokalnom sastavu Hrvatskog s tim izmjenama, H18, ispravcima H27 i vježbama #32–34 i #36 prošlo je 147 testova u 12 datoteka modula skripti. Prvi pokušaj sadržavao je staru provjeru za 153 upute. Nakon uključivanja odgovarajuće verzije testa iz #39 provjereno je svih 206. U Chromiumu na širinama 375 i 1280 px ponovljene su provjere skenera, otvaranja tumačenja za tri novele, pripadnih poveznica u H27 i tablice u H31. Na samostalnom #41 otvaranje kartice tijekom učitavanja nije uvijek opstalo. U sastavu s #34 ponovljena provjera prolazi. Rezultati se odnose na lokalne prijedloge.

## Jezične vježbe nakon #44

| Prijedlog | Nalaz | Provjera u lokalnoj aplikaciji |
|---|---|---|
| [#45](https://github.com/Maturiraj/skripte/pull/45) 4631ad9 | H24 je tražio narječja, a nudio tri pisma. Nijedan od 25 odgovora nije se mogao priznati. | [Svih 25 primjera](../../../alati/hrv_narjecja.cjs) na 375 i 1280 px, 25/25 i ponovno pokretanje. Test modula zasebno daje jedan pogrešan odgovor i provjerava 24/25 i zaštitu od dvostrukog bodovanja. |
| [#46](https://github.com/Maturiraj/skripte/pull/46) 098d7a5 | H21 je bodovao zarez ispred zavisne surečenice u redovitom poretku kao obvezan i preporučivao zarez ispred svakoga „koji”. | [Prikaz razlike u značenju](../../../alati/hrv_zarez.cjs) i pristup karticama 3–7 na 375 i 1280 px. Tri testa obuhvaćaju i ključeve kviza, dijagnostiku i primjere. |
| [#47](https://github.com/Maturiraj/skripte/pull/47) 10901d4 | H23 razlikuje predložak prvog dijela [Povaljske listine](https://www.enciklopedija.hr/clanak/povaljska-listina) iz 1184. i prijepis iz 1250. Ispravljene su i datacije [Vinodolskog zakona](https://www.enciklopedija.hr/clanak/vinodolski-zakon), [Bašćanske ploče](https://www.enciklopedija.hr/clanak/bascanska-ploca) i [Vrančićeva rječnika](https://www.enciklopedija.hr/clanak/vrancic-faust). | [Prikaz obaju datuma u lekciji i prijepisa u kronološkoj tablici](../../../alati/hrv_listina.cjs) na 375 i 1280 px. Prošlo je 120 testova modula. |
| [#48](https://github.com/Maturiraj/skripte/pull/48) 5327cae | U H25–28 prvi odgovor donosio je bod u 349 od 375 pitanja, uključujući svih 80 u H27–28. Pri svakom pokušaju odgovori se sada miješaju i prati se novi položaj točnog odgovora. | Četiri testa provjeravaju svih 375 veza odgovora i objašnjenja. [U pregledniku](../../../alati/hrv_opcije.cjs) na svakoj širini provjereno je 22 kruga i 310 odabira, uključujući ponavljanja. Sadržajnu provjeru pitanja vodimo zasebno. |

U H24 su nepotvrđeni književni navodi zamijenjeni izvornim nastavnim primjerima. Za prepoznavanje se uspoređuje više obilježja. [Štokavsko narječje](https://www.enciklopedija.hr/clanak/stokavsko-narjecje) dijeli zamjeničku riječ što ili šta s dijelom drugih govora. [Čakavsko narječje](https://www.enciklopedija.hr/clanak/cakavsko-narjecje) ima posebne oblike pomoćnoga glagola u kondicionalu, a u [kajkavskome](https://www.enciklopedija.hr/clanak/kajkavsko-narjecje) buduća radnja može se izraziti oblikom bum i glagolskim pridjevom radnim. Navedeni su primjeri za učenje, bez određivanja mjesta podrijetla pojedinoga govornika.

U H21 usporediti redoviti poredak i inverziju te ograničavajuću i dopunsku ulogu atributne surečenice prema [Hrvatskom pravopisu](https://pravopis.hr/pravilo/zarez/60/). Pravopis je naveden u [katalogu, str. 6 PDF-a](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=6).

## Sadržaj vježbi pisanja

- [#49 · H27](https://github.com/Maturiraj/skripte/pull/49) na `09c8fe7` obrađuje [40 pitanja o eseju](H27-kviz.md). Nema obveznog rasporeda razrade u četiri odlomka ni brojčanoga praga za ponavljanje iste riječi. Obrazloženja razdvajaju kvalitetu argumentacije, organizaciju i rječnik.
- [#50 · H28](https://github.com/Maturiraj/skripte/pull/50) na `bccc91c` obrađuje [40 pitanja o sažetku](H28-kviz.md). Od 80 minuta za sažetak lekcija predlaže 10 za čitanje. To je prijedlog raspodjele vremena. Učenik prenosi autorov stav i pazi na logički slijed, bez dodavanja vlastita komentara.
- Samostalno je za svaki prijedlog prošlo 120 testova i provjera ispitnih ključeva. U lokalnom sastavu s #42 i #48 provjereno je po 50 odgovora za H27 i H28 na svakoj širini (375 i 1280 px). U svaki je broj uključeno deset pitanja iz mješovitoga kviza. U oba je poglavlja za promjenu položaja točnog odgovora potreban i #48.

## Zbirke pitanja i sastav modula

| PR | Što provjeriti | Dokaz |
|---|---|---|
| [#51](https://github.com/Maturiraj/skripte/pull/51) a58f80b | Preporučeni zapis, značenje, glasovi, pravopisni znakovi i kratice | [H25, pet skupina i izvori](H25-kviz.md) |
| [#52](https://github.com/Maturiraj/skripte/pull/52) fc9647c | 95 pitanja, upravni govor, približna vrijednost, rasponi i lektorska vježba | [Nalazi H26](H26-kviz.md). Nakon spajanja u probnoj kopiji s #48 stari test izdvajao je samo tekst jedne varijable te nije vidio uvezenu funkciju. Sada učitava poglavlje i provjerava i primjere u lekciji. |
| [#53](https://github.com/Maturiraj/skripte/pull/53) f0f9bed | Prije promjene prva opcija davala je 10/10 u dijagnostici H11 i 20/20 u kvizu. Zajednički je prikaz unaprijed odbacivao pitanja 21–30. Sada se uzorak ograničava nakon miješanja i čuva se izvorni poredak za kartice. | [Kontrolirana promjena mjesta odgovora](../../../alati/hrv_odabir.cjs) u H11, H27 i H28 na 375 i 1280 px. Ograničenja pristupa i sigurnosni popis ostali su isti. |
| [#54](https://github.com/Maturiraj/skripte/pull/54) 225ed81 | [Deset sadržajnih nalaza u 125 pitanja](H01-H05-kviz.md) | 134 testa modula s novim provjerama odgovora i obrazloženja. |

[Alat za sastavljanje](../../../alati/hrv_sastav.py) učitava pojedinačne revizije iz lokalnog repozitorija skripti. Drugi argument je nova mapa za izlaz koja sadržava samo izmijenjene datoteke. Uz opciju `--provjeri` uspoređuje svaku od tih datoteka s postojećom kopijom sastavljene aplikacije. U ranijoj užoj provjeri H12–H16 bili su na osnovnoj verziji. Nakon uključivanja #37 i #38 te #45–54, u sastavu 22 prijedloga prošla su 203 testa u 24 datoteke. Izolirano okružje Happy DOM prijavilo je upozorenja o asinkronim zahtjevima nakon zatvaranja prozora. Provjere u Chromiumu vode se zasebno.

[Statički pregled](../../../alati/hrv_kvizovi.cjs) prima put do sastavljene aplikacije. U [56 nizova](Kvizovi.csv) u H01–H28 utvrđena su 1143 zapisa, uključujući dijagnostiku. Svi imaju valjan indeks odgovora. Broj prvih opcija odnosi se na izvorni zapis prije miješanja. U 90 zapisa nema zasebnoga objašnjenja u poljima `exp` ili `e`. Treba provjeriti što učenik vidi nakon odgovora i dopuniti obrazloženja. Oznaka interpunkcije može se odnositi na oznaku rednoga broja ili godinu ispred upitnika. To je poziv na pregled, bez automatskog ispravljanja. Ovaj pregled ne potvrđuje točnost sadržaja svih pitanja niti pokriće svih ishoda.

[Kontrola H12–H16](H12-H16-kviz.md) uspoređuje stari kviz sa stvarnim granama #37 i #38. U svih 14 redaka obuhvaćenih prvotnim nalazima već su uneseni ispravci. U sastavljenoj kopiji ponovljene su provjere kartica H12–H15, čitanja i kopiranja zapisa, 48 kartica u H16 te analizatora ulomka na objema širinama. Na isti se način ponovno provjerila promjena redoslijeda u H11, H27 i H28.
