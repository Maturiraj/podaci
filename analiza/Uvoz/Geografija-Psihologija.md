# Usporedba uvoza Geografije i Psihologije

Za Danielov izbor predlažem **PR10 kao osnovu Geografije i PR11 kao osnovu Psihologije**. U Geografiji prototip ima vizuale i zasebne vježbe za čitanje karata, grafikona i presjeka. U Psihologiji jedina stranica iz arhive dopunjuje jedno poglavlje iz PR11 tablicom četiriju posljedica i dodatnim primjerima. Za svaki predmet predlažem jedan preglednik skripte. [PR10](https://github.com/Maturiraj/skripte/pull/10) · [PR11](https://github.com/Maturiraj/skripte/pull/11)

## Geografija

PR10 na `c5ffa9c70c98d29e8c637398c6294b38508beda8` raspoređuje 13 kataloških potpodručja u 16 poglavlja. Arhiva ima 13 HTML stranica, od toga je 11 označeno G01–G11 i dvije GX1–GX2. Vidljivi sadržaj `G01_FINAL.html` obrađuje globalizaciju. HTML naslov pogrešno ga označava kao G02, a sažeci svih četiriju nizova vježbi razlikuju se od onih u G02.

| Arhiva | Poglavlja PR10 | Što vrijedi preuzeti iz arhive |
| --- | --- | --- |
| G01 Globalizacija | g01 | Dijagram pet razina gospodarskih integracija i zadatke čitanja prikaza HDI-ja. Uz rangove i pokazatelje navesti godinu i izvor. |
| G02 Demografska održivost Hrvatske | g02 i g08 | Usporedbu dobno-spolnih piramida, niz popisa i prikaz demografske tranzicije. Uz indeks starenja definirati dobne skupine jer se u izvorima koriste različiti omjeri. |
| G03 Reljef | g03 | Vježbe prepoznavanja reljefa iz fotografije, kartu geološke građe i presjeke krša. U g03 ostaviti obradu radiometrijskog datiranja. |
| G04 Klima | g04 i g05 | Dijagrame cirkulacijskih ćelija i fronti, lokalne vjetrove i vježbe čitanja klimatskog dijagrama. Ostaviti zasebno poglavlje o klimatskim promjenama, uz izvor za podatkovni niz CO₂. |
| G05 Vode | g06 i g15 | Prikaz morskih struja, odnos saliniteta i geografske širine, presjek Jadrana te zadatke o sljevovima i režimima rijeka. |
| G06 Granice | g07 | Zadatke o graničnim praksama i primjerima hrvatskih granica. Naslov o 27 članica Schengena zastario je. Uz broj susjeda naznačiti govori li se o kopnenim granicama. |
| G07 Demografski procesi | g08 i g02 | Usporedne piramide, klasifikaciju migracija i rad s projekcijama. Naznačiti koje su vrijednosti projekcije. |
| G08 Održivi gradovi | g09 i g16 | Kartu urbane mreže, modele grada i usporedbu urbanizacije. Uz rang megagradova navesti godinu i definiciju prostorne jedinice. |
| G09 Gospodarske djelatnosti | g10 i g11, povezano s g01 | Grafikone sektora, energetike i turizma te kartu prometnih pravaca. Zadržati odvojene lekcije o svijetu i Hrvatskoj. Uz brojčane nizove navesti izvor. |
| G10 Zemlja u svemiru | g12 | Prikaz Zemljina gibanja i godišnjih doba te vizuale o satelitima. |
| G11 Održivost | g13–g16 | Dijagram hijerarhije otpada i pročišćavanja otpadne vode, parkove i prikaze obalnih ekosustava. PR10 raspoređuje tlo, hranu, ribarstvo i tehnološke rizike u zasebne lekcije. |
| GX1 Kartografska pismenost | Dopunski zadatci kroz više poglavlja | Legendu, mjerilo, izohipse, profil reljefa i čitanje klimatskog dijagrama. Vježbe koordinata, azimuta, projekcija i vremenskih zona označiti kao dopunske gdje nemaju izravan par u ishodu. |
| GX2 Geografija Hrvatske | g02–g09, g11, g13 i g14 | Sumarnu kartu regija, presjek reljefa i zadatke koji povezuju više područja. Postaviti kao ponavljanje uz postojeće lekcije. |

## Psihologija

PR11 na `727e8feafb9a837ea4d924624edec2ab2523187f` ima deset modula i 28 poglavlja. Arhivska stranica Ps11 o operantnom uvjetovanju najizravnije odgovara poglavlju `operantno-i-socijalno-ucenje` u modulu `03-pamcenje-i-ucenje.js`. Materijal o Pavlovu može dopuniti lekciju `klasicno-uvjetovanje` ako služi razlikovanju dviju vrsta učenja. Za ostala poglavlja arhiva nema zasebne izvore za usporedbu.

| Arhiva | Postojeće gradivo | Prijedlog |
| --- | --- | --- |
| Ps11 | Operantno i socijalno učenje | Ugraditi matricu 2 × 2 koja uspoređuje dodavanje i uklanjanje podražaja te povećanje i smanjenje učestalosti ponašanja. Iz 25 pitanja kviza, 12 brzih zadataka, 24 kartice i 12 dopunjavanja preuzeti primjere koji učeniku mijenjaju samo jednu od tih dviju dimenzija. |
| Ps11 | Klasično uvjetovanje | Preuzeti primjer koji jasno razlikuje odnos dvaju podražaja od odnosa ponašanja i posljedice. Arhivsku kronologiju istraživača uzeti tek nakon provjere formulacija. |

U PR11 opće objašnjenje riječi *negativno* opisuje uklanjanje neugodnog podražaja. To vrijedi za negativno potkrepljenje. Za cijelu matricu upotrijebiti *uklanja se podražaj*, pa kod negativne kazne navesti uklanjanje ugodnog podražaja. Primjer negativne kazne u istoj lekciji već slijedi to razlikovanje.

## Način provjere

Python je iz ZIP-a izdvojio naslove, oznake prikaza i broj elemenata deklariranih nizova te pročitao raspored datoteka iz oba Git refa. Uz inventar sam pregledao odabrane vizuale, zadatke i tekst lekcija. Brojevi označavaju elemente u pojedinom nizu i ne služe kao procjena broja jedinstvenih zadataka. Ova usporedba obuhvaća sadržaj i strukturu. Pregled u aplikaciji na širinama 375 i 1280 px slijedi nakon moguće integracije. Ako Daniel odobri uvoz, vizuale i vježbe treba ugraditi u postojeće preglednike uz provjeru pristupa iz plana pretplate. [Python skripta](/workspace/podaci/analiza/Uvoz/usporedi-geografiju-psihologiju.py)
