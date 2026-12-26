"""Autorski materijali za provjeru zahtjeva. Bez simuliranja službenih zadataka."""

from hrv_citanje import VJEZBE
from analiza import read, write, root
from collections import Counter
import re

folder = root / "HRV"
texts = {
    "L": """Na kraju perona držala sam neotvoreno pismo. Sinoć ga je otac gurnuo pod vrata. Nisam ga otvorila jer sam se bojala još jedne zabrane. Jutros sam na kolodvoru vidjela kako otac podiže moj kovčeg. „Ideš sa mnom?” pitala sam. „Samo do vlaka.” On ga je odnio do vrata vagona. Kad je vlak krenuo, otvorila sam omotnicu. Iz nje je ispala karta za povratak. Pruga je zašila našu šutnju.""",
    "P": """Pišem ti o odlasku od kuće da te ohrabrim. Želim da znaš da odlazak ne prekida bliskost.""",
    "R": """U šest se pred tvornicom skupilo dvadeset krojačica. Za dvanaest sati rada svaka je primala jedva koliko je stajao kruh. Ana nije mogla odbiti još jednu smjenu. Dvije su stanarine već dospjele, a vlasnik je sobe svako jutro provjeravao sandučić.""",
    "N": """Urednica školskog lista predlaže da knjižnica utorkom ostane otvorena do 19 sati. Učenici druge smjene izlaze u 18 sati, upravo kad knjižnica zatvara vrata. U rujnu je zato njih 30 zatražilo dulje radno vrijeme. U listopadu je knjižnica probno radila sat dulje. Broj posjeta utorkom porastao je s 80 na 120. Oko trećine listopadskih posjeta bilo je nakon 18 sati. Učenici prve smjene i dalje dolaze češće od učenika druge smjene. Dok su učenici druge smjene ujutro na treningu, učenici prve smjene imaju stanku između sati. Njima odgovara jutarnji termin. U čitaonici su u listopadu promijenjeni zastori. „Zar bi raspored trebao odlučivati o tome tko može do knjige?” pita urednica. Smatra da je produljenje najpravednije rješenje. Predlaže još mjesec dana praćenja jer su u listopadu počele i pripreme za natjecanja. Prije glasovanja pošaljite vijeću svoje iskustvo.""",
    "T": """Probni rad knjižnice · posjeti utorkom
Mjesec | Prije 18 h | Od 18 h | Ukupno
Rujan | 80 | zatvoreno | 80
Listopad | 80 | 40 | 120""",
    "M": """Anonimna objava · SVI ŽELE DULJI RAD!\nZa dulji rad  ██████████  100 %\nKupite člansku iskaznicu već danas!\nSitnim slovima ispod oglasa piše da se svih deset dobrovoljnih sudionika ankete u grupi „Čitam navečer” izjasnilo za dulji rad knjižnice.\n\nŠkolski list donosi broj posjeta iz evidencije knjižnice i navodi datume mjerenja.""",
    "S": """Urednica školskog lista u članku „Još jedan sat” zagovara produljenje rada knjižnice. Slijedi tekst N za vježbanje pojedinih koraka sažimanja.""",
    "E": """Shakespeare, Hamlet. Kako Hamletova potreba za provjerom istine utječe na njegovo djelovanje? Osloni se na susret s Duhom i predstavu pred dvorom. Za citate se služi svojim izdanjem drame. Slijede vježbe pojedinih kriterija.""",
}
items = """L|Što je bilo u omotnici?|Karta za povratak. Potvrđuje je pretposljednja rečenica.
P|Izdvoji izrijekom navedenu temu, svrhu i ideju pisma. Za svaku navedi riječ ili izraz koji te usmjerio.|Izraz „o odlasku od kuće” imenuje temu. Namjerna rečenica „da te ohrabrim” otkriva svrhu. Tvrdnja da „odlazak ne prekida bliskost” izriče ideju. Sama riječ „odlazak” ne govori zašto je pismo napisano.
L|Zašto pripovjedačica isprva ne otvara pismo i što čini zbog toga?|Boji se nove zabrane pa odgađa otvaranje do polaska vlaka.
L|Odredi temu bez prepričavanja zapleta.|Odlazak od kuće i promjena odnosa kćeri i oca.
L|Koju misao povezuju očeva pomoć i karta?|Prihvaćanje odlaska može biti izraz bliskosti. Dopušteno je drugo tumačenje potkrijepljeno objema pojedinostima.
L|Što karta otkriva o očevu odnosu prema odlasku?|Računa s kćerinim povratkom umjesto da joj brani odlazak.
L|Što znači zabrana u kontekstu odlaska?|Očekivana očeva odluka da kći ne smije otputovati.
L|Protumači sliku pruge koja šiva šutnju.|Put koji fizički razdvaja oca i kćer ujedno obnavlja njihovu komunikaciju.
L|Parafraziraj očev odgovor o tome dokle ide.|Pratit će kćer do vlaka, a ona će nastaviti bez njega.
L|Na koga upućuje „on”, a na što „ga” u rečenici o nošenju?|On je otac, a ga se odnosi na kovčeg. Predmet radnje povezuje dvije rečenice.
L|Odredi vremenski obrazac i izdvoji znak vraćanja u prošlost.|Pripovijedanje počinje na peronu, vraća se na sinoćnji događaj pa se vraća jutru. Signal je „Sinoć”.
L|Kako izbor pripovjedačice ograničava znanje o ocu?|Prvo lice pruža izravan pristup kćerinu strahu. Očev stav zaključujemo iz postupaka.
R|Navedi dva obilježja realističke poetike i poveži ih s ulomkom.|Brojčani podatci o radu i cijeni kruha te utjecaj društvenih uvjeta na Aninu odluku. Ulomak je suvremena ilustracija.
L|Procijeni bi li priča imala isti učinak da počinje otkrivanjem karte.|Neizvjesnost oko zabrane bila bi manja. Sadašnji raspored omogućuje čitatelju da dijeli kćerinu zabludu do kraja.
N|Koliko je učenika u rujnu tražilo promjenu?|Trideset. Broj posjeta mjeri nešto drugo.
N|Koji podatak omogućuje vijeću da odabere sat produljenja?|Druga smjena završava u 18 sati kad se knjižnica zatvara.
N|Zašto su učenici prema tekstu podnijeli zahtjev?|Završetak nastave podudara se sa zatvaranjem knjižnice pa ne stignu do knjiga.
N|Koja skupina prema izravnoj usporedbi češće dolazi?|Učenici prve smjene dolaze češće od učenika druge.
N|Koja je namjena cijeloga članka i čemu služi završni poziv?|Urednica želi pridobiti čitatelje za dulji rad knjižnice i uključiti ih u donošenje odluke. Prijedlog obrazlaže rasporedom i podatcima o posjetima, a na kraju poziva učenike da vijeću prenesu svoja iskustva.
N|Odredi užu temu teksta.|Probno produljenje rada školske knjižnice utorkom.
N|Zašto bi se nakon završetka natjecanja broj posjeta mogao smanjiti i uz isto radno vrijeme?|Dio posjeta mogao je biti vezan uz pripreme. Riječ je o mogućem objašnjenju, a ne o dokazanom uzroku.
N|Koja misao povezuje raspored smjena s prijedlogom urednice?|Radno vrijeme treba omogućiti pristup knjigama neovisno o smjeni.
N|Preoblikuj rečenicu o trećini posjeta.|Približno svaki treći listopadski posjet utorkom zabilježen je nakon 18 sati.
N|Što znači „probno” u opisu rada?|Privremeno, radi procjene prije trajne odluke.
N|Na koju se skupinu odnosi „njima” i koji podatak to podupire?|Na učenike prve smjene. Upravo su oni subjekt glavne surečenice i mogu doći ujutro za vrijeme stanke, dok je druga skupina zauzeta treningom.
T|Koliki dio listopadskih posjeta otpada na novi termin? Znači li to da je došlo 40 novih osoba?|40 od 120, odnosno trećina. Tablica broji posjete, pa se ista osoba može pojaviti više puta.
N|Kakav stav urednica zauzima prema produljenju?|Podupire ga i traži dodatno praćenje prije trajne odluke.
N|Razdvoji provjerljiv podatak od vrijednosnog suda o pravednosti.|Rast s 80 na 120 provjerljiv je u evidenciji. Ocjena da je promjena najpravednija izražava stav.
N|Kojim dvama podatcima urednica podupire prijedlog?|Zahtjevom 30 učenika i porastom broja posjeta. Prihvatljiv je i broj posjeta u posljednjem satu.
N|Što urednica postiže retoričkim pitanjem?|Povezuje radno vrijeme s pravednošću i uključuje čitatelja u prosudbu.
N|Kako redoslijed od problema preko pokusa do poziva služi svrsi članka?|Najprije pokazuje potrebu, zatim nudi podatke i tek tada traži sudjelovanje učenika.
N|Kako uredničino pitanje o rasporedu podupire njezin prijedlog? Zamijeni ga rečenicom za službeni zapisnik i procijeni što se time mijenja.|Pitanje počinje riječju „zar” i navodi čitatelja da odbaci ograničavanje pristupa knjigama. Tako urednica pitanje radnoga vremena predstavlja kao pitanje pravednosti. U zapisnik bi moglo ući „Nastava druge smjene završava u vrijeme zatvaranja knjižnice.” Činjenica ostaje, a čitatelj sam prosuđuje je li raspored pravedan.
N|Zašto se nakon podatka o rastu posjeta spominju natjecanja, a tek potom poziv učenicima? Što bi se promijenilo izostavljanjem podatka o natjecanjima?|Rast posjeta ide u prilog prijedlogu. Podatak o pripremama uvodi drugo moguće objašnjenje rasta pa završni poziv na prikupljanje iskustava ima jasnu svrhu. Bez ograde bi zaključak zvučao odlučnije, ali bi se stvorio dojam da je produljenje jedini mogući uzrok.
M|Procijeni tvrdnju o svim učenicima. Objasni kako na vjerodostojnost utječu istaknuti postotak, raspored informacija, izbor ispitanika i poziv na kupnju. Što se može provjeriti u školskome izvoru?|Naslov „SVI” i puni stupac sugeriraju jednoglasnost cijele škole. Tek sitna napomena ispod oglasa otkriva da je sudjelovalo deset dobrovoljaca iz čitateljske grupe. Postotak može biti točan za tih deset odgovora, ali ne opravdava zaključak o svima. Prodajni interes traži dodatnu provjeru. Evidencija potvrđuje posjete, a za mišljenje učenika trebalo bi ispitati reprezentativan uzorak.
-|Tko je napisao Novelu od Stanca i kojoj vrsti pripada?|Marin Držić, renesansna farsa.
-|Objasni razliku između monologa i dijaloga.|U monologu govori jedan lik u duljoj cjelini, a dijalog čine izmjene replika među sugovornicima.
-|Koja poetika naglašava društvenu uvjetovanost lika i prikaz svakodnevice? Obrazloži.|Realizam. Lik se promatra u konkretnom društvenom okružju, često kroz njegove materijalne prilike.
R|Koju vrstu karakterizacije prepoznaješ u činjenici da Ana zbog stanarine prihvaća smjenu?|Socijalnu karakterizaciju. Materijalni položaj objašnjava odluku lika.
-|Prepoznaj djelo i pisca prema dvama ulomcima. Odredi kojemu prizoru pripada svaki i objasni što ih povezuje.|William Shakespeare, Hamlet. Na početku prvoga čina Bernardo i Francisco traže da se sugovornik otkrije. Na kraju drugoga čina Hamlet planira otkriti kraljevu krivnju pomoću predstave. U prvome prizoru sumnja se odnosi na identitet stražara, a u drugome na skriveni zločin.
-|Ispravi „Kada je stigao vlak putnici su ustali.”|Kada je stigao vlak, putnici su ustali. Zavisna surečenica prethodi glavnoj.
-|Kojoj vrsti riječi pripada „brzo” u rečenici „Brzo čita”?|Prilog. Izriče način čitanja.
-|Razvrstaj „sestri” u „Dajem sestri knjigu” i „Govorim o sestri” prema padežu. Osloni se na ustroj rečenice.|Prvi je dativ primatelja, drugi lokativ uz prijedlog o. Oblici se podudaraju.
-|Iz primjera „otpisati” prema „od + pisati” i „potpisati” prema „pod + pisati” izvedi pravilo.|Ispred bezvučnoga p zvučno d prelazi u t. Riječ je o jednačenju po zvučnosti u tim primjerima.
-|Izdvoji pogrešku u rečenici „Ja bi pročitala roman.”|U prvom licu jednine treba bih. Ispravno je „Ja bih pročitala roman.”
-|Upiši jedan od izraza „dok”, „jer” ili „zato što” tako da označiš uzrok. „Ostala sam kod kuće ___ je padala kiša.”|Jer ili zato što. Oba uvode uzrok. Prihvatiti i obrazloženje zašto vremensko „dok” mijenja smisao.
-|Što znači „digao je ruke od projekta”?|Odustao je od projekta. Značenje izraza nadilazi doslovnu kretnju.
-|Poveži Bašćansku ploču s pismom i približnim vremenom nastanka te objasni važnost.|Bašćanska ploča nastala je oko 1100. godine. Glagoljična slova pokazuju prijelaz od oblih prema uglatim oblicima. U crkvenoslavenskome tekstu prepoznaju se hrvatske jezične značajke. Ploča bilježi darovanje zemlje i spominje kralja Zvonimira.
S|Napiši rečenicu koja imenuje temu izvornika N.|Urednica razmatra učinke duljega rada knjižnice utorkom.
S|Kako u sažetku prenijeti namjenu članka N?|Autorica nastoji potaknuti raspravu o prilagodbi radnog vremena potrebama učenika.
S|Izrazi stav autorice bez svojega komentara.|Urednica podupire produljenje i predlaže dodatno praćenje.
S|Sažmi tri ključne misli teksta N.|Raspored ograničava pristup, pokus bilježi rast posjeta, a odluka traži dodatne podatke.
S|Koja brojčana pojedinost podupire misao o korištenju novoga termina?|U dodatnom je satu ostvarena otprilike trećina listopadskih posjeta utorkom.
S|Što bi izostavio između zamjene zastora i početka priprema za natjecanja? Zašto?|Zastore. Pripreme mogu objasniti dio porasta, pa su važne za tumačenje rezultata.
S|Parafraziraj završni poziv iz N bez izravnog obraćanja.|Urednica poziva učenike da prije glasovanja podijele svoja iskustva s vijećem.
S|Ispravi rečenicu sažetka „Učenici bi htijeli duži rad.”|„Učenici bi htjeli dulje radno vrijeme.” U množini glagolski pridjev radni glasi „htjeli”, a u jednini muškoga roda „htio”. Zamjenom izraza „duži rad” preciziramo da je riječ o radnome vremenu knjižnice.
S|Poveži rast posjeta i ograničenje zaključka jednom rečenicom.|Posjeta je bilo više, no na porast su mogle utjecati i pripreme za natjecanja.
E|Postavi tezu i dva argumenta za polazno pitanje.|Sumnja usporava osvetu i potiče Hamletovu samostalnu provjeru. Dvojba o Duhu odgađa djelovanje, dok predstava omogućuje opažanje kraljeve reakcije.
E|Usporedi Duhov zahtjev i Hamletovu odluku. Prvi navod parafraziraj, a dio drugoga citiraj i objasni kako podupire tvoj zaključak.|Duh traži da sin kazni njegova ubojicu. Hamlet, međutim, prije osvete želi ispitati kraljevu reakciju. Na kraju monologa zamišlja kako će „uhvatiti kraljevu savjest”. Metafora hvatanja otkriva da predstavu shvaća kao način razotkrivanja skrivene krivnje. Citat je uklopljen u vlastitu rečenicu i protumačen.
E|Izdvoji motiv, strukturni postupak i obilježje izraza u ulomku. Poveži ih s izvedbom pred dvorom.|Sumnja u Duha dovodi do odluke da se prikupi dokaz. U monologu Hamlet sam sebi oblikuje plan, a njegova završna metafora predočuje predstavu kao zamku. Na dvoru se ta najava ostvaruje postupkom predstave u predstavi. Kraljeva reakcija Hamletu postaje znak koji je tražio.
E|Poveži potragu za istinom sa strukturom, stilom i renesansnim kontekstom djela.|Predstava unutar drame provjerava iskaz autoriteta. Monolozi pokazuju samopropitivanje koje se može povezati s humanističkim interesom za pojedinca. Utemeljiti na prizoru.
E|Izradi nacrt uvoda, razrade i zaključka.|Uvod imenuje problem i tezu. Razrada povezuje sumnju u Duha s provjerom na dvoru. Zaključak odgovara kako potreba za dokazom odgađa i usmjerava postupke.
E|Razradi dva odlomka s jasnim prijelazom.|Prvi donosi tvrdnju o sumnji i dokaz iz susreta s Duhom. Drugi povezuje tu dvojbu s predstavom i tumači kraljevu reakciju. Svaki treba imati vlastiti zaključak.
E|Preoblikuj „Hamlet kuži da nešto ne štima i ide to skužiti.” Imenuj izvor dvojbe i odaberi dva različita glagola za sumnju i djelovanje.|„Hamlet sumnja u istinitost Duhova iskaza pa odlučuje provjeriti kraljevu krivnju.” Glagol „sumnja” imenuje stanje lika, a „provjeriti” svrhu postupka. Izraz „Duhova iskaza” otkriva što je upitno. Tako se uklanjaju razgovorni izrazi i neodređeno ponavljanje.
E|Kako Hamlet u monologu i predstavi u predstavi pristupa svojoj obvezi osvete? Oblikuj argument povezujući oba postupka s renesansnom tragedijom osvete.|U renesansnoj tragediji osvete očekuje se da sin kazni očeva ubojicu. Hamlet u monologu nakon susreta s glumcima preispituje vlastitu neodlučnost i pouzdanost Duhova iskaza. U predstavi u predstavi pred kraljem se prikazuje prizor nalik ubojstvu njegova brata. Tako privatna dvojba prelazi u javnu provjeru. Odgoda osvete postaje sredstvo traženja dokaza.
E|Lektoriraj „U Shakespearovoj tragediji Hamlet sumnja dali je duh pouzdan.”|U Shakespeareovoj tragediji Hamlet se pita je li Duh pouzdan. Provjeriti oblik posvojnog pridjeva i odvojeno pisanje čestice li.""".splitlines()
extra = """L|Pročitaj priču da bi rekonstruirao jutro i opiši peron koristeći samo dostupne podatke.|Odvojiti radnje od opisa mjesta. Ne izmišljati vrijeme polaska ni boje predmeta.
N|Pripremi bilješku o ishodu probnog rada za ravnatelja.|Izdvojiti razdoblje, broj posjeta prije i poslije promjene te ograničenje zaključka.
N|Odvoji uputu učenicima od dijela kojim se zagovara produljenje.|Poziv na slanje iskustava uputa je, a obrazloženje pravednosti argumentacija.
M|Procijeni je li dostupno dovoljno dokaza da se odobri produljenje.|Objava može biti razlog da se ispita interes, ali deset dobrovoljaca nije dovoljno za trajnu odluku. Provjerio bih koliko različitih učenika zaista dolazi poslije 18 sati i koliki bi bili troškovi dodatnoga rada.
L|Napiši opis perona za vodič i kratku priču o rastanku za školski list.|Opis organizirati prostorno, priču vremenski. Razlikovati neutralan i osoban stil.
T|Izloži rezultate vijeću u trima rečenicama.|Imenovati mjesece, navesti ukupne vrijednosti i objasniti što tablica ne mjeri.
N|Napiši uputu za slanje prijedloga i obrazloži zašto se prikupljaju.|Uputa mora imati korake, adresata i rok prije glasovanja. Obrazloženje daje razlog.
M|Napiši kratak odgovor autoru objave i razmotri protuargument.|„Svih deset sudionika podupire prijedlog, što vrijedi uzeti u obzir. Ipak, u grupi za večernje čitanje najlakše ćemo pronaći upravo učenike kojima taj termin odgovara. Prije zaključka o cijeloj školi pitajmo učenike obiju smjena, uključujući one koji rijetko posuđuju knjige.” Odgovor priznaje što anketa pokazuje i objašnjava zašto je potreban širi uzorak.
L|Odredi padež i službu riječi „kovčeg” u rečenici o ocu pa zamijeni imenicu zamjenicom.|Akuzativ, izravni objekt. Otac ga podiže.
L|Premjesti zavisnu surečenicu o polasku vlaka iza glavne.|Otvorila sam omotnicu kad je vlak krenuo. U neutralnom poretku izostavlja se zarez.
L|Odredi obilježja oblika „pismom” i upotrijebi ga u drugoj rečenici.|Imenica srednjega roda, instrumental jednine. Iznenadio me pismom.
-|Usporedi glasove p i b u paru piti i biti.|Oba su dvousneni zapornici. Razlikuju se po zvučnosti i mijenjaju značenje riječi.
-|U rječniku provjeri odnos riječi „hrabar”, „odvažan” i „plašljiv”.|Navesti rječnik i značenja. Prve su dvije bliskoznačne, treća je suprotna u kontekstu opisivanja osobe.
-|Razvrstaj „dar”, „poklon” i „kompjutor” prema podrijetlu i uporabi uz rječničku potvrdu.|Razlikovati domaće riječi i prilagođenu posuđenicu iz engleskog. Podrijetlo odvojiti od čestote uporabe.
-|Usporedi tvorbu riječi „prepisati” i „radnik”.|Prefiks pre- uz pisati, a sufiks -nik uz osnovu rad-. Navesti oba tvorbena načina.
-|Usporedi riječ „ča” u lokalnom razgovoru i standardnom službenom dopisu.|Objasniti područnu ograničenost. U dijalogu može ostati ča, u standardnom pitanju upotrijebiti što.
-|Objasni zašto govornik koji kod kuće govori kajkavski može pisati standardnim jezikom.|Razlikovati jezik s različitim govorima i normirani oblik za zajedničke komunikacijske potrebe.
-|Usporedi „Kaj delaš?” i „Što radiš?” prema riječima i prilici uporabe.|Opisati razliku u zamjenici i glagolu te primjerenost mjesnom razgovoru i standardnom izrazu.
N|Usporedi stil zadnje rečenice s tabličnim prikazom T.|Izravno obraćanje i poticaj razlikuju se od sažetoga brojčanog prikaza. Objasniti svrhu.
-|Smjesti Kašićevu gramatiku i Gajev pravopisni prijedlog u razvoj hrvatske norme.|Gramatika iz 1604. opisuje jezik, a prijedlog iz 1830. odnosi se na ujednačavanje latiničnog pisanja.
L|Koji osjećaj u tebi izaziva karta? Obrazloži.|Povezati osobnu reakciju s jednim postupkom oca.
R|Smatraš li da Ana može slobodno birati smjenu?|Potkrijepiti stav cijenom kruha i dugom za stanarinu.
L|Drugi čitatelj u karti vidi nadzor. Usporedi taj stav sa svojim.|Navesti dodirnu točku ili razliku i za svaki stav uporište u tekstu.
E|Izaziva li Hamletovo oklijevanje u tebi povjerenje ili nelagodu?|Povezati reakciju s prizorom provjere i obrazložiti vrijednosni sud.
L|Odredi temu, oblik i pripovjednu perspektivu.|Odlazak, kratki pripovjedni prozni tekst i prvo lice. Navesti jezični dokaz.
L|Usporedi prozne tekstove L i R po pritisku na likove i pripovjedaču.|Osobni strah nasuprot ekonomskom pritisku, prvo nasuprot trećemu licu.
-|Usporedi Antigonu i Hamleta kao tragedije dvaju razdoblja.|Usporediti sukobe i izraz. Povezati kor s antičkom tragedijom i Hamletove monologe s renesansnom dramom.
E|Usporedi tumačenje Hamletove odgode kao opreza i kao slabosti.|Razlikovati čitateljski sud i analizu dramske strukture. Oba tumačenja provjeriti na prizorima.
-|Po čemu se u Noveli od Stanca prepoznaje renesansni Dubrovnik?|Objasniti uloge gradske mladeži, došljaka i pokladne zabave.
-|Usporedi ulogu grada u Dubravki i Noveli od Stanca.|Razlikovati alegorijsku slobodu i svakodnevnu pokladnu šalu te barokni i renesansni kontekst.
-|Protumači Lucijinu sudbinu u Posljednjim Stipančićima u svjetlu obiteljske hijerarhije.|Povezati obrazovanje, položaj sina i kćeri te društvenu kritiku realizma.
-|Poredaj Držića, Gundulića i Novaka pa objasni promjene prikaza društva.|Renesansa, barok, realizam. Usporediti komički, alegorijski i društveno-analitički prikaz na djelima.
M|Kako objava može utjecati na odluku o kupnji iskaznice?|Poruka da svi podupiru produljenje može stvoriti pritisak da se kupnjom pridruži većini. Anketa se odnosi na radno vrijeme, a ne na kupnju iskaznice. Prije plaćanja valja provjeriti izdavatelja i što je u cijenu uključeno.
M|Kako bi ponavljanje poruke o večernjem čitanju moglo mijenjati navike?|Ponavljanje može učenika podsjetiti da odvoji vrijeme za knjigu. Ako se uz poruku stalno pojavljuje riječ „svi”, može steći pogrešan dojam da mora čitati navečer čak i kad mu bolje odgovara jutro.
M|Kako izraz „100 %” može utjecati na stav o učenicima koji se ne slažu?|Netko tko ne želi produljenje mogao bi pomisliti da je jedini i prešutjeti prigovor. Postotak opisuje samo odgovore ljudi iz grupe pa se iz njega ne može zaključiti koliko je učenika izvan grupe protiv prijedloga.
M|Kako bi zaključak ankete mogao oblikovati predodžbu o „pravom čitatelju”?|Ako se grupa „Čitam navečer” prikaže kao glas svih čitatelja, večernji termin može postati navodno mjerilo ozbiljnoga čitanja. Učenik koji svakoga jutra čita sat vremena pokazuje zašto termin nije mjera čitateljske navike.
E|Usporedi kratku popularnu preradbu Hamleta po izboru s izvornom dramom i svojim doživljajem.|Imenovati preradbu, prepoznati promjenu značenja i povezati je s vlastitim kulturnim navikama.
-|Objasni što ti danas znači motiv slobode u Dubravki.|Navesti prizor, obilježje dubrovačke baštine i osobni odnos prema njemu.
-|Usporedi Petrarkin ljubavni izraz s pjesmom hrvatskoga petrarkista po izboru.|Navesti oba teksta, zajedničku sliku i hrvatsku prilagodbu europske tradicije.
-|Procijeni kako hrvatsko i europsko nasljeđe oblikuju tvoj izbor čitanja.|Usporediti jedan hrvatski i jedan drugi europski tekst i obrazložiti vlastiti sud.""".splitlines()
works = """Kako nastaje obmana Stanca?|Usporediti Stancovu želju za mladošću i namjeru dubrovačkih mladića.
Što ugrožava slobodu Dubrave?|Objasniti Grdanov pokušaj kupovanja odluke i ishod vjenčanja.
Kako se glas pojedinca odnosi prema zajednici u odabranoj pjesmi?|Imenovati pjesmu i na slici ili obraćanju obrazložiti društvenu ili misaonu dimenziju.
Kako se u dijalogu Leonea i oca razotkriva obiteljski sukob?|Usporediti njihove tvrdnje i povezati ih s raspadom obiteljske slike.
Kako strah od mobilizacije određuje Melkiorove postupke?|Povezati odnos prema hrani, tijelu i ratnoj prijetnji.
Kako se u trima novelama mijenja odnos stvarnosti i zamišljenoga?|Usporediti ulogu papige u noveli „Camao”, susret s Izabelom u Cvijetu sa raskršća i simbolički prikaz domovine u Kipu domovine leta 188*.
Kako se mijenja prikaz moći Smail-age?|Usporediti Agovanje i Četu ili Harač te objasniti kontrast sile i otpora.
Kako pjesnička slika oblikuje doživljaj svijeta u pjesmi po izboru?|Imenovati pjesmu i povezati dvije slike s raspoloženjem i ritmom.
Kako se razlikuju mogućnosti Lucije i Jurja?|Objasniti neravnopravnost u obiteljskim očekivanjima i obrazovanju.
Kako podrijetlo utječe na Lovrine izglede?|Povezati obrazovanje, materijalne prepreke i društveni položaj.
Kako raspored stihova usmjerava čitanje odabrane pjesme?|Imenovati pjesmu te obrazložiti učinak dvaju prijeloma stiha ili grafičkih isticanja.
Kako se u pjesmi po izboru oblikuje odnos ja i drugih?|Navesti naslov, izdvojiti zamjenice ili obraćanje i protumačiti njihov učinak.
Kako se gradi napetost između ljepote i nelagode?|Navesti pjesmu, dvije suprotstavljene slike i njihovu ulogu u modernoj lirici.
Kako Sigismund reagira na dvojbu između sna i jave?|Povezati iskustvo u palači s kasnijom odlukom o odgovornom djelovanju.
Zašto je Meursaultovo ponašanje na majčinu pogrebu bitno za suđenje?|Razlikovati dokazivanje zločina od društvenog vrednovanja osjećaja.
Kako Raskoljnikov pokušava opravdati zločin?|Usporediti teoriju o iznimnom pojedincu s posljedicama ubojstva.
Kako pisma oblikuju čitateljevu sliku Lotte?|Objasniti Wertherovu perspektivu i ograničenja jednostranog izvještavanja.
Kako se promjenom Gregorove radne sposobnosti mijenja obitelj?|Povezati uzdržavanje obitelji, promjenu uloga i postupno odbacivanje Gregora.
Kako se oblikuje idealizacija voljene osobe?|Imenovati pjesmu, protumačiti pjesničku sliku i suprotne osjećaje lirskoga subjekta.
Zašto Hamlet priređuje predstavu?|Povezati Duhovu optužbu s kraljevom reakcijom i odlukama koje slijede.
Zašto Antigona krši zabranu pokopa?|Suprotstaviti obiteljsku i vjersku dužnost Kreontovoj naredbi.""".splitlines()
annual = [
    (
        "Je li Meursault osuđen samo zbog onoga što je učinio?",
        "Suprotstaviti čin ubojstva i govor tužitelja o pogrebu te objasniti učinak pripovijedanja u prvom licu.",
    ),
    (
        "Uspijeva li Raskoljnikov živjeti u skladu sa svojom teorijom?",
        "Razlikovati zamišljenu iznimnost od njegova ponašanja nakon zločina. Uključiti odnos prema Sonji.",
    ),
    (
        "Kako razlika u godinama i položaju omogućuje šalu na Stančev račun?",
        "Povezati Dživinu ulogu, Stančevu lakovjernost i preoblačenje mladića s učinkom farse.",
    ),
    (
        "Kako se čitateljeva očekivanja mijenjaju u završetcima triju Matoševih novela?",
        "Za svaku novelu navesti očekivanje i završni obrat ili promjenu perspektive. Razlikovati osobni doživljaj od alegorije domovine.",
    ),
    (
        "Kako se u Hamletu prepleću gluma i otkrivanje istine?",
        "Razlikovati glumljeno ludilo od predstave na dvoru i obrazložiti kako svaka utječe na spoznaje likova.",
    ),
    (
        "Kako Šimićev izraz mijenja čitateljev doživljaj čovjekove prolaznosti?",
        "Odabrati dvije pjesme, imenovati ih i usporediti učinak pjesničkih slika, slobodnoga stiha i prostornoga rasporeda.",
    ),
]


def generate():
    from hashlib import sha256

    cat = read(folder / "Katalog.csv")
    assert (
        sha256(repr(cat).encode()).hexdigest()
        == "5728224ca295cc4b6c583ef5fc4d8c71b39818e8b6543599530f9400f08726dd"
    ), "Promjena kataloga zahtijeva pregled zadataka."
    assert (len(items), len(extra), len(works), len(annual)) == (65, 40, 21, 6)
    rows = [r.split("|") for r in items + extra]
    for line in works:
        q, a = line.split("|")
        rows.append(["Djelo", q, a])
    for line in works:
        q, a = line.split("|")
        rows.append(
            [
                "Djelo",
                "Pripremi tezu i dva argumenta za esej. " + q,
                a + " Svaki argument mora imati uporište u djelu i tumačenje.",
            ]
        )
    for q, a in annual:
        rows.append(["Djelo", "Sastavi nacrt eseja za 2026./27. " + q, a])
    questions = read(folder / "Pitanja.csv")
    reviewed = {r[0] for r in questions if r[8] == "Pregledano"}
    links = read(folder / "Veze.csv")
    out = []
    matrix = []
    previous = {
        "HRV-" + x
        for x in "15-002 15-011 16-003 17-007 17-008 17-011 17-014 17-015 17-018 17-019 17-020 18-004 19-003 19-004 19-006".split()
    }
    book = [
        "# Hrvatski jezik 2026./27. — radna zbirka",
        "",
        "Autorske vježbe za skripte. Uz otvorena pitanja navedeni su kriteriji i mogući odgovori. Prihvatljiva su i druga tumačenja potkrijepljena tekstom. Za rad na književnim djelima koristi svoje izdanje. Kratki koraci za pisanje ne zamjenjuju cjelovit sažetak ili esej.",
        "",
        "## Polazni materijali",
        "",
    ]
    for code, value in texts.items():
        book.extend(
            [
                "### " + code,
                "",
                ("~~~\n" + value + "\n~~~" if code == "T" else value),
                "",
            ]
        )
    for idx, ((key, kind, name, ch, url), (src, q, a)) in enumerate(
        zip(cat, rows, strict=True)
    ):
        example = "V-" + key
        ids = [id for id, x, *rest in links if x == key]
        checked = [id for id in ids if id in reviewed]
        ref = next(iter(checked or ids), "")
        preferred = {
            "HRV-15-011": "2010-IIB-49",
            "HRV-16-003": "2022-IIA-2",
            "HRV-19-006": "2016-IIB-65",
            "HRV-18-004": "2013-IIB-17",
        }
        if preferred.get(key) in checked:
            ref = preferred[key]
        context = name if src == "Djelo" else texts.get(src, "")
        if key in VJEZBE:
            assert src=="Djelo"
            context,q,a=VJEZBE[key]
        if key == "HRV-18-005":
            context = "Dva ulomka iz iste drame · radni prijevod s engleskoga\n\nI.\nBERNARDO: Tko je ondje?\nFRANCISCO: Ne, ti meni odgovori. Stani i otkrij tko si!\n\nII.\n„Predstava je zamka u koju ću uhvatiti kraljevu savjest.”"
        if key == "HRV-21-002":
            context = "William Shakespeare, Hamlet · radni prijevod s engleskoga\n\nDuh u I. činu, 5. prizoru\n„Osveti moje gnusno i neprirodno umorstvo.”\n\nHamlet u II. činu, 2. prizoru\n„Predstava je zamka u koju ću uhvatiti kraljevu savjest.”"
        if key == "HRV-21-003":
            context += "\n\nWilliam Shakespeare, Hamlet, II. čin, 2. prizor · završetak monologa, radni prijevod s engleskoga, izostavljen dio označen zagradama.\n„Duh što sam ga vidio možda je đavao. […] Trebam pouzdaniji oslonac od toga. Predstava je zamka u koju ću uhvatiti kraljevu savjest.”"
        if src == "S":
            context += " " + texts["N"]
        if src == "L" and "L i R" in q:
            context += " " + texts["R"]
        if src == "N" and "T." in q:
            context += " " + texts["T"]
        assert src in set(texts) | {"-", "Djelo"} and q and a and ch
        out.append([example, key, kind, ch, src, context, q, a, "Autorska vježba", url])
        matrix.append(
            [
                key,
                kind,
                name,
                ch,
                len(ids),
                len(checked),
                ref,
                example,
                "Da" if key in previous else "",
                (
                    "Dodatak"
                    if idx >= 65
                    else (
                        "Okvir pisanja i vježba"
                        if idx >= 47
                        else "Ispitna veza i vježba" if ids else "Autorska vježba"
                    )
                ),
                url,
            ]
        )
        if idx in [0, 11, 14, 34, 39, 47, 56, 65, 105, 126, 147]:
            book.extend(
                [
                    "## "
                    + {
                        0: "Književni tekst",
                        11: "Tumačenje teksta",
                        14: "Neknjiževni tekst",
                        34: "Književnost",
                        39: "Jezik",
                        47: "Sažetak",
                        56: "Školski esej",
                        65: "Kurikulumski ishodi",
                        105: "Književna djela",
                        126: "Širi izbor za esej",
                        147: "Izbor za esej 2026./27.",
                    }[idx],
                    "",
                ]
            )
        book.extend(
            [
                f"### [{key}]({url}) · {ch}",
                "",
                context.replace("\n","<br>\n") if key in VJEZBE or key in {"HRV-18-005","HRV-21-002","HRV-21-003"} else name,
                "",
                ("**Polazište " + src + "** · " if src in texts else "") + q,
                "",
                "<details><summary>Rješenje ili kriterij</summary>",
                "",
                a,
                "",
                "</details>",
                "",
            ]
        )
    write(
        folder / "Vjezbe.csv",
        [
            "Vježba",
            "ID",
            "Vrsta",
            "Plan",
            "Oznaka polazišta",
            "Polazište",
            "Zadatak",
            "Odgovor ili kriterij",
            "Podrijetlo",
            "NCVVO",
        ],
        out,
    )
    head = [
        "ID",
        "Vrsta",
        "Zahtjev",
        "Plan",
        "Ispitne veze",
        "Pregledane veze",
        "Primjer ID",
        "Vježba ID",
        "Prvotnih 15",
        "Vrsta pokrića",
        "NCVVO",
    ]
    write(folder / "Pokrivenost.csv", head, matrix)
    write(folder / "Provjera-15.csv", head, [r for r in matrix if r[8]])
    (folder / "Zbirka.md").write_text("\n".join(book), encoding="utf-8")
    print(
        "Ispitni zahtjevi s vezom:",
        sum(bool(r[4]) for r in matrix[:65]),
        "s pregledom:",
        sum(bool(r[5]) for r in matrix[:65]),
        "od prvotnih 15:",
        sum(bool(r[5]) for r in matrix if r[8]),
    )


if __name__ == "__main__":
    generate()
