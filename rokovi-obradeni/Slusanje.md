# Provjera snimki stranih jezika

[Raspored](Raspored-snimki.csv) veže 1.986 datoteka uz knjižice za 293 razinska roka i 6.685 čestica slušanja. Broj čestica naveden je uz svaki prilog iste knjižice i ne zbraja se po datotekama. [Snimke](Snimke.csv) ostaju cjelovit popis sadržaja paketa, uključujući pogrešne priloge. Status pripadnosti čita se iz rasporeda.

- **Njemački B, drugi rok 2014.** [Paket](https://www.ncvvo.hr/wp-content/uploads/2013/09/NJEB14jesen.zip) sadrži samo datoteke 05–09. U arhivskom popisu sadržaja nema dijelova 01–04 ni samostalne cjelovite snimke. Dok se ne pribavi preostali zvuk ne nuditi cjelovitu simulaciju ovih 20 čestica.
- **Španjolski A, drugi rok 2025.** Izostaviti dodatnu datoteku ENG A D-S068. Oznaka odgovara engleskom ispitu istoga roka. Za svaki od devet uspoređenih dijelova ENG-A-2025-II korelacija je 1,000 nakon zaokruživanja na tri decimale. Za španjolski ostaje niz od devet dijelova i zasebna snimka s oznakom SPA A D-S061.
- **Više inačica.** U 16 paketa uz numerirane dijelove postoji i zasebna duga snimka istoga predmeta. Ne reproducirati obje inačice uzastopce. Provjeriti stvarne upute i pauze prije odabira jedne od njih.
- **Prijepisi.** [Deset PDF-ova](Prijepisi.csv) provjereno je prema nazivu, paketu i prvoj stranici. Dva prijepisa za engleski jezik iz zimskoga roka 2011. prva je klasifikacija pogrešno prepoznala kao listove za odgovore. Za druge rokove izostanak retka ne dokazuje da ne postoji prijepis pod drugim nazivom.

## Ponovna provjera

Iz korijena repozitorija pokrenuti `python alati/provjeri_snimke.py`, zatim `python alati/raspored_snimki.py` i `python alati/obnovi_pregled.py`. Potrebni su lokalna arhiva, FFmpeg i ovisnosti iz requirements.txt. Zadržavaju se otisci i rezultati mjerenja. [Prijepisi](Prijepisi.csv) ne sadržavaju tekstove snimki.

Usporedba za svaki numerirani dio traži pripadni isječak duge datoteke blizu očekivanog početka, uz pomak do 40 sekundi zbog različitih pauza. Iz sredine govornog dijela uzima do 40 sekundi i uspoređuje promjene glasnoće u intervalima od 50 ms. Visoka korelacija upućuje na isti zvučni uzorak. Niska vrijednost zahtijeva pregled pomaka, stanki i mogućih razlika u sadržaju. Mjerenje samo po sebi ne utvrđuje jezik, granice pojedinih pitanja ni točnost odgovora.
