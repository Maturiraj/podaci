# Hrvatski jezik — provjera uzorka i otvorene iznimke

Provjera od 26. prosinca 2026. [Popis uzorka](Uzorak-rokova.csv) · [Pojedinačne prosudbe](../../../rokovi-obradeni/HRV/Provjerene-veze.csv)

## Što je provjereno

- **Izvornik.** Iz službenih paketa ponovno su preuzete knjižice za svih 5.222 zapisa. Otisci SHA-256 jednaki su onima u evidenciji.
- **Uzorak.** Iz svake od 64 inačice s potvrđenim ključem nasumično su odabrana dva testna zadatka, ukupno 128 (Python `random`, sjeme 20261226). Zimski rok 2010. nije u uzorku jer za njega nema ključa.
- **Ishod i poglavlje.** Za svaki zadatak pročitani su prosudba i upit. Gdje se upit nije mogao izdvojiti, pregledani su prosudba i polazni tekst na navedenoj stranici.
- **Ključ.** 53 zadatka riješena su neovisno, a zatim uspoređena sa službenim listom. Podudaraju se svih 53. Za ostalih 75 ključ nije ponovno rješavan.

Uzorak ne dokazuje da su sve ostale veze točne.

## Ispravci

Napomena uz tablicu 6 (PDF str. 18) uz djela iz tablice 4 uključuje i Bibliju, *Ilijadu*, *Odiseju*, odabrane srednjovjekovne epove, *Eneidu*, *Juditu* i *Osmana*. Uzorak je pokazao da neka pitanja o djelima izvan toga popisa nose oznaku pune veze. Zatim su pregledane sve pune veze sa zahtjevom HRV-18-001.

| Zapisi | Promjena |
|---|---|
| 2011-IA-66.5, 2011-IB-39, 2011-IIA-15, 2012-IA-10, 2012-IA-42, 2013-IA-39, 2014-IIB-34, 2016-IA-19, 2016-IIB-25, 2017-IA-37, 2021-IA-36 | Puna veza postala je djelomična. Potrebno je znanje izvan popisa za 2027. |
| 2012-IA-64, 2014-IB-59 | Poglavlje H21 zamijenjeno je s H20, gdje se obrađuje prijelaznost glagola. |

Novo stanje testnih zadataka: 4.274 pune veze, 658 djelomičnih, 161 bez potvrđenoga ključa, 11 s bodom za sve i 16 s crticama u ključu.

## Iznimka: 161 zadatak bez potvrđenoga ključa

| Skupina | Broj | Nalaz |
|---|---:|---|
| 2010-zimskiA i 2010-zimskiB | 160 | U službenim paketima `hrv-vis10zima.zip` i `hrv-osn10zima.zip` list za odgovore je prazan. Drugi dokument s ključem nije u paketima, a pretraga weba nije ga pronašla. |
| 2010-IA-45 | 1 | Na službenom listu označena su dva odgovora, bez objavljene odluke. |

Ovi zadatci mogu poslužiti za prepoznavanje gradiva. Ne ulaze u bodovane vježbe ni u simulator dok se ne nađe službeni ključ. Vlastito rješenje ne upisuje se kao službeno.

## Iznimka: 42 upute za pisanje bez cjelovite ljestvice

| Rokovi | Broj | Što je potvrđeno | Što nedostaje |
|---|---:|---|---|
| 2010. i 2011. | 24 | Raspodjela 20 + 6 + 14 bodova na [obrascima za ocjenjivače](../../../rokovi-obradeni/HRV/Obrasci-eseja.csv), za inačice koje ih imaju | Opisi pojedinih bodova |
| 2012. – 2015. | 18 | Isto | Opisi pojedinih bodova |

Katalozi za te godine nalaze se na poslužitelju `dokumenti.ncvvo.hr`, koji ne odgovara (503). Pretraga je našla [školsku kopiju kataloga 2013./2014.](https://web-arhiva.skole.hr/ss-tehnicka-ntesla-vu/upload/ss-tehnicka-ntesla-vu/newsattach/378/IK-hrv.pdf). Ni taj poslužitelj 26. prosinca nije bio dostupan, pa sadržaj nije provjeren. Kad proradi, prvo provjeriti njega: obuhvaća četiri upute iz 2014.

Stare se teme do tada vježbaju prema ljestvici za 2027., uz napomenu da to nije izvorno bodovanje.
