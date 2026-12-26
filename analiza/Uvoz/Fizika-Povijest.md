# Fizika i Povijest iz ZIP-a i GitHuba

| Predmet | Preporučena osnova | Prvi izbor iz ZIP-a |
|---|---|---|
| Fizika | `feat/fizika-skripta`. Šest modula i 36 poglavlja u postojećem prikazivaču. | F02 i F03 za ilustracije, riješene primjere i kratke dopune o gibanju. Gradivo već ima mjesto u modulima. |
| Povijest | `feat/povijest-skripta` iz PR-a 7. Pet modula i 31 poglavlje, s dokumentiranim izvorima i posebnim modulom ispitnih vještina. | H02 za vođenu analizu izvora, H03–H17 za odabrane usporedne prikaze, H21 i H23 za dopune nakon provjere prema katalogu i izvorima. |

Python pregledao je 20 HTML datoteka Fizike i 23 Povijesti u `1-Maturiraj_za_Claude_Code.zip`. Uspoređeni su naslovi, nastavne cjeline, primjeri i elementi sučelja s poglavljima u modulima GitHub grana. Tablice bilježe sadržaj za odabir, a formulacije i izračuni u pojedinačnim primjerima ostaju za nastavnički pregled. Izvori su ZIP i njegov `ZADATAK.md`, katalog 2026./2027. te snimke grana Fizike `36251d9` i Povijesti `fababc3`. [Fizika](https://github.com/Maturiraj/skripte/tree/36251d9059281a41c3b370c771cd8f1ec805fc94/app/skripte/data/fiz) · [Povijest](https://github.com/Maturiraj/skripte/pull/7) · [Katalog Fizike](https://www.ncvvo.hr/wp-content/uploads/2026/09/FIZ-2027.pdf) · [Katalog Povijesti](https://www.ncvvo.hr/wp-content/uploads/2026/09/POV-2027.pdf)

## Fizika po poglavljima

| ZIP | Gdje je na grani | Kandidat za prijenos |
|---|---|---|
| F01 Fizikalne veličine | Ispit i alati, veličine i mjerenja | Tablica SI prefiksa i jedan uvježbani postupak pretvorbe ili zbrajanja vektora. |
| F02 Jednoliko gibanje | Pravocrtno gibanje | Skica puta i pomaka te dopune o srednjoj brzini. |
| F03 Ubrzano gibanje i pad | Pravocrtno gibanje te slobodni pad i hitci | Skica kočenja i kratki računi uz graf brzine. Primjer slobodnog pada ide u poglavlje o hitcima. |
| F04 Hitci | Slobodni pad i hitci | Usporedna skica vodoravne i okomite komponente uz jedan riješeni primjer. |
| F05 Newtonovi zakoni | Newtonovi zakoni i sile | Dijagram rezultante i vježba o paru akcije i reakcije. |
| F06 Trenje i elastična sila | Newtonovi zakoni i sile | Odabrani primjer trenja ili Hookeova zakona u isto poglavlje. |
| F07 Rad, energija i snaga | Rad, energija i snaga | Vizualna bilanca energije ili zadatak korisnosti. |
| F08 Impuls i sudari | Impuls sile i količina gibanja | Vježba predznaka i smjera. Oznaku „Očuvanje energije” u odjeljku provjeriti prema vrsti sudara. |
| F09 Kružno gibanje i gravitacija | Kružno gibanje te gravitacija i sateliti | Skica smjera brzine i centripetalne sile. Račune gravitacije zadržati u modulu gravitacije. |
| F10 Fluidi | Statika fluida i dinamika fluida | Odabrati jednu skicu uzgona i jedan prikaz protoka, u pripadna poglavlja. |
| F11 Plinski zakoni | Idealni plin | Grafički primjer uz pretvorbu u kelvine. |
| F12 Termodinamika | Toplina i agregacijska stanja te termodinamički procesi | Odvojiti primjer latentne topline od primjera rada plina. |
| F13 Elektrostatika | Naboj, električno polje i kondenzatori | Prikaz polja ili primjer kapaciteta, po temi. |
| F14 Strujni krugovi | Električna struja i strujni krugovi | Skica serijskoga i paralelnoga spoja s pripadnim računom. |
| F15 Magnetizam i indukcija | Magnetsko polje, Lorentzova i Amperova sila te indukcija | Skica smjera sile ili promjene toka. Podijeliti prema ishodu. |
| F16 Izmjenična struja | Izmjenična struja i transformator | Prikaz efektivne vrijednosti i omjera transformatora. |
| F17 Titranje i valovi | Harmonijsko titranje, mehanički valovi i elektromagnetski valovi | Dijagrami amplitude, perioda i valne duljine. Zadržati zasebno poglavlje grane o zvuku i Dopplerovu efektu. |
| F18 Geometrijska optika | Geometrijska optika | Primjer loma uz normalu. Uvodne kartice iz ZIP-a ponavljaju valne pojmove iz F17 pa ih prije preuzimanja zamijeniti optičkim. |
| F19 Valna optika | Valna priroda svjetlosti | Skica putne razlike ili vježba redova maksimuma. |
| F20 Moderna fizika | Fotoefekt, atom, jezgra i radioaktivnost | Uzeti pojedinačne primjere po temi. Grana dodatno ima zasebna poglavlja o relativnosti i svemiru. |

F02 i F03 imaju po četiri SVG-a i po tri polja za dopunu. To su prioritetni materijali iz ZIP-a za obradu kao sadržaj postojećeg prikazivača. `figures.js` na grani već nudi 11 imenovanih figura. F02 i F03 dodati kao nove odvojene lekcije samo ako Daniel želi razdvojiti sadašnje Pravocrtno gibanje. [Moduli i figure](https://github.com/Maturiraj/skripte/tree/36251d9059281a41c3b370c771cd8f1ec805fc94/app/skripte/data/fiz)

## Povijest po poglavljima

| ZIP | Gdje je na grani | Kandidat za prijenos |
|---|---|---|
| H01 Kako učiti | Ispitne vještine | Metoda uzrok–događaj–posljedica i prilagodljiv plan učenja. |
| H02 Periodizacija i analiza izvora | Izvori, karte i karikature te Kronologija | Pet pitanja za svaki izvor i vođeni primjer s identificiranim izdanjem izvora. |
| H03 Stara Grčka | Stara Grčka i helenizam | Usporedba Atene i Sparte ili vremenska os perzijskih ratova. |
| H04 Stari Rim | Stari Rim | Os triju faza i vježba razlikovanja političkih ustanova. |
| H05 Prapovijest i antika | Prapovijest te Stari istok | Usporedba Mezopotamije i Egipta. Hrvatsku prapovijest i antički hrvatski prostor zadržati iz grane. |
| H06 Rani srednji vijek | Rani srednji vijek u Europi te Hrvatska do 1102. | Usporedna os Franačke, Bizanta i širenja islama. |
| H07 Kasni srednji vijek | Razvijeni i kasni srednji vijek te Hrvatska u zajednici s Ugarskom | Usmjeren prikaz posljedica kuge ili usporedba srednjovjekovnih gradova. |
| H08 Renesansa i otkrića | Humanizam, otkrića i reformacija | Usporedba talijanske i sjeverne renesanse ili karta otkrića uz provjeren izvor. |
| H09 Apsolutizam i prosvjetiteljstvo | Apsolutizam i parlamentarizam te Prosvijećeni apsolutizam | Usporedna tablica francuskog, engleskog i prosvijećenog modela. |
| H10 Francuska revolucija | Američka i Francuska revolucija, Napoleon | Vremenska os faza revolucije ili usporedba deklaracija s kontekstom izvora. |
| H11 Industrijska revolucija | Industrijsko i građansko društvo | Tablica tehnoloških faza i njihovih društvenih posljedica. |
| H12 Nacionalizmi | Nacionalne države i imperijalizam te Hrvatski preporod i 1848. | Paralelna kronologija talijanskoga i njemačkoga ujedinjenja. |
| H13 Imperijalizam | Nacionalne države i imperijalizam | Primjer Berlinske konferencije za razlikovanje uzroka, mehanizama i posljedica kolonijalizma. |
| H14 Prvi svjetski rat | Prvi svjetski rat i raspad Monarhije | Odvojiti dugoročne uzroke od povoda, uz kronološku vježbu o prekretnicama. |
| H15 Međuratni period | Međuratno razdoblje i totalitarizmi | Usporedna analiza Velike depresije i slabljenja demokratskih institucija. |
| H16 Drugi svjetski rat | Drugi svjetski rat i holokaust te Hrvatska u Drugome svjetskom ratu | Odabrana vremenska os i kontekst provjerenoga povijesnog izvora. |
| H17 Hladni rat | Hladni rat i dekolonizacija | Usporedba Korejskoga rata i Kubanske krize. Zadržati pokret nesvrstanih i dekolonizaciju iz grane. |
| H18 Suvremena povijest | Domovinski rat i neovisnost te Suvremeni svijet | Prvo odijeliti hrvatsku od svjetske cjeline. H21 i H22 detaljnije obrađuju većinu primjera. |
| H19 Hrvatska do 1945. | Hrvatske zemlje 1527.–1699., Predrevolucionarna Hrvatska i preporod, Austro-Ugarska, prva Jugoslavija, Drugi svjetski rat | Odabrani kronološki most između epoha. Grana već ima zasebna poglavlja po razdobljima. |
| H20 Hrvatska 1945.–1991. | Hrvatska u socijalističkoj Jugoslaviji | Usporedni pregled Informbiroa i Hrvatskoga proljeća uz izvor i razliku konteksta. |
| H21 Hrvatska danas | Domovinski rat i neovisna Hrvatska | Izbor kronologije međunarodnog priznanja, mirne reintegracije i ulaska u Schengen, uz provjeru izvora. |
| H22 Suvremeni svijet | Suvremeni svijet, znanost i kultura | Jedan ažuriran kontekstualni primjer, samo ako ima jasnu vezu s katalogom. |
| H23 Europa danas | Suvremeni svijet, znanost i kultura | Vremenska os integracije ili usporedba proširenja i Brexita uz službene datume i izvore. |

PR 7 uz kronologiju i rad s izvorima ima poglavlja o najčešćim zamjenama i zadatku 47. `IZVORI.md` bilježi katalog, kurikulum i pregled rokova. Hrvatski prostor u starome vijeku ima zasebno poglavlje na grani. To su prednosti koje treba sačuvati kad se dodaju vježbe iz ZIP-a. [Moduli Povijesti](https://github.com/Maturiraj/skripte/tree/fababc3bf2c287ee8639eb2928d9e5b03f120761/app/skripte/data/pov) · [Izvori](https://github.com/Maturiraj/skripte/blob/fababc3bf2c287ee8639eb2928d9e5b03f120761/app/skripte/data/pov/IZVORI.md)

## Uvjeti za odabir sadržaja

- H02 u HTML-u sadrži stare cijene i promotivne blokove. H21–H23 čitaju oznaku spremljenog poglavlja preko ključa `h14_bookmarked`, što pokazuje da su dijelovi predloška kopirani između lekcija. Oznake, obrasce i pristup zadržati u sustavu aplikacije.
- Za Fiziku uzeti datum 7. lipnja, a za Povijest 10. lipnja 2027. prema `ZADATAK.md`. Cijene se čitaju iz `pretplate/lib/billing/plans.js`, a pristup prema planu iz računa korisnika.
- Odabrane primjere provjeriti prema katalogu i navedenom izvoru. Posebno pregledati simulacije, tvrdnje o učestalosti zadataka i suvremene teme iz H18, H21–H23 prije aktivacije.
