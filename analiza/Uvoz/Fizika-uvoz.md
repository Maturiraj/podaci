# Dopune Fizike iz ZIP-a

[PR 30](https://github.com/Maturiraj/skripte/pull/30) proširuje izvornu granu na reviziji 36251d9. Svih 36 poglavlja zadržava identifikatore u postojećem prikazivaču. Dopune su ugrađene u četiri datoteke postojećih modula i figura.

| ZIP | Poglavlja na grani | Pokriće i dopuna |
|---|---|---|
| F01 Fizikalne veličine | Veličine, jedinice i vektori te Mjerenja, pogreške i grafovi | Postojeće cjeline pokrivaju SI, pretvorbe, vektore, obradu mjerenja i čitanje grafova. |
| F02 Jednoliko gibanje | Pravocrtno gibanje | Dodan graf brzine pri promjeni smjera s odvojenim računom puta i pomaka te riješeni primjer srednje putne brzine za jednake udaljenosti i različita trajanja. |
| F03 Ubrzano gibanje i pad | Pravocrtno gibanje te Slobodni pad i hitci | Dodani graf kočenja s predznakom nagiba i površinom zaustavnog puta te riješeni primjer pada iz mirovanja. Usklađeni su položaj, pomak i brzina te uvjet simetrije vertikalnog hica. |
| F04 Hitci | Slobodni pad i hitci | Dodana skica vodoravnog hica i okomitog pada iz iste visine sa zajedničkim razinama u istim trenutcima. |
| F05 Newtonovi zakoni | Newtonovi zakoni i sile | Dodana skica ravnoteže dviju sila na istom tijelu uz postojeće objašnjenje para akcije i reakcije. |
| F06 Trenje i elastična sila | Newtonovi zakoni i sile | Dodan graf sile opruge s negativnim nagibom. Postojeća kosina i primjeri pokrivaju trenje. |
| F07 Rad, energija i snaga | Rad, energija i snaga | Dodana geometrijska skica projekcije sile i usklađen izraz trenutačne snage za kut između sile i brzine. |
| F08 Impuls i sudari | Impuls sile i količina gibanja | Dodan graf dviju sila koje ostvaruju isti impuls u različitu vremenu. Ostaje postojeća podjela sudara prema očuvanju kinetičke energije. |
| F09 Kružno gibanje i gravitacija | Kružno gibanje te Gravitacija i sateliti | Dodana skica tangencijalne brzine i radijalne akceleracije. Gravitacija i orbitalno gibanje obrađeni su u zasebnom poglavlju. |
| F10 Fluidi | Statika fluida te Dinamika fluida | Dodana skica razlike tlakova iznad i ispod uronjenog tijela. Jednadžba kontinuiteta i Bernoullijeva jednadžba već su obrađene uz primjere. |
| F11 Plinski zakoni | Idealni plin | Postojeći prikazi i primjeri pokrivaju karakteristične procese i pretvorbu temperature u kelvine. |
| F12 Termodinamika | Toplina i agregacijska stanja te Termodinamički procesi | Postojeća poglavlja odvojeno obrađuju fazne prijelaze, izmjenu topline, rad plina i prvi zakon. |
| F13 Elektrostatika | Naboj, električno polje i kondenzatori | Dodana usporedba smjera radijalnog polja oko pozitivnog i negativnog naboja uz postojeće prikaze homogenog polja i kondenzatora. |
| F14 Strujni krugovi | Električna struja i strujni krugovi | Dodana usporedna skica serijskog i paralelnog spoja prije postojećeg mješovitog kruga. |
| F15 Magnetizam i indukcija | Magnetsko polje, Lorentzova i Amperova sila te Elektromagnetska indukcija | Postojeće cjeline razdvajaju magnetsko polje, sile i inducirani napon te sadrže primjere smjera i računanja. |
| F16 Izmjenična struja | Izmjenična struja i transformator | Dodan sinusni graf s efektivnom i vršnom vrijednošću napona te smisao efektivne vrijednosti preko srednje snage. Omjer transformatora već je obrađen. |
| F17 Titranje i valovi | Harmonijsko titranje, Mehanički valovi i Elektromagnetski valovi | Dodana usporedba prostornih i vremenskih grafova te precizirana najveća brzina titranja čestice. Zvuk i Dopplerov efekt imaju zasebnu obradu. |
| F18 Geometrijska optika | Geometrijska optika | Dodana zajednička skica upadne, odbijene i lomljene zrake s normalom. Valne pojmove iz uvodnih kartica ZIP-a već pokriva poglavlje o valovima. |
| F19 Valna optika | Valna priroda svjetlosti | Dopunjena ovisnost širine središnje pruge o širini jedne pukotine. Postojeća slika i vježbe pokrivaju Youngov pokus i optičku rešetku. |
| F20 Moderna fizika | Fotoefekt, atom, jezgra i radioaktivnost te Relativnost i svemir | Postojeće cjeline pokrivaju fotoefekt, Bohrov model, nuklearne procese i raspad. Relativnost i svemir obrađeni su zasebno. |

Programski je potvrđeno da se svaki od 14 novih SVG prikaza pojavljuje točno jednom. Rendere od 340 i 440 px provjerio sam u galeriji skica. Prošlo je svih 40 postojećih testova Fizike u lokalnom Vitestu, uz alias za zajednički modul kategorija. Na 375 i 1280 px provjereni su četiri zadatka i četiri pitanja iz [pravocrtnog gibanja](../../alati/fiz_preglednik.cjs). Provjera skripti ima 157 prolaznih testova. Potpuna provjera traži zasebno rješavanje ograničenja sigurnosnog popisa i nastavnički pregled. [Usporedba svih poglavlja](Fizika-Povijest.md)
