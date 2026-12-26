# Kako su provjerene oznake izvora u Matematici

U osnovnoj razini četiri vježbe u svakom od poglavlja P01–P18 predstavljene su kao zadatci s točnog roka državne mature, s brojem čestice i bodovima. [Usporedba](Podrijetlo.csv) čuva raniju oznaku, poveznicu na knjižicu, fizičke stranice, prosudbu i poveznice na obje verzije koda. Oznake se ponavljaju pa 72 vježbe upućuju na 66 različitih čestica.

- Za 65 vježbi ranija oznaka vodi do čestice čija provjerena poglavlja ne uključuju poglavlje vježbe. To upozorava na nepouzdan izvor. Sama razlika poglavlja ne dokazuje da se dva teksta razlikuju.
- Za sedam preostalih vježbi uspoređen je i sadržaj. Primjerice, u P17 traži se zbroj dvadeset članova. Na prvome roku 2023. u zadatku 20 iz službene knjižice traži se zbroj pet članova uz drukčije početne podatke. U P01 ista tema o realnim brojevima skriva dvije različite radnje, određivanje pripadnosti skupu i usporedbu vrijednosti.

[PR 16](https://github.com/Maturiraj/skripte/pull/16) uklanja nepouzdane oznake roka, broja i bodovanja. Zadržava primjere kao vježbe za samoprovjeru. Potrebna je još pojedinačna provjera njihovih rješenja. Ne prenositi ih kao izvorne zadatke u simulator.

Ponovna provjera naredbom `python alati/mat_podrijetlo.py` koristi određene revizije u susjednom repozitoriju skripte. Skripta provjerava i je li promjena unesena u sva 72 retka.

## Druge izmjene

- [Katalog, stranice 9–13](https://www.ncvvo.hr/wp-content/uploads/2026/09/MAT-2027.pdf#page=9) određuje ishode i ispitna područja. Uklonjena su obećanja o prolazu nakon pet tema i fiksnim bodovima po poglavlju. Na osnovnoj razini svih 18 uvoda sada ima primjer iz odgovarajuće teme.
- Na višoj razini P18 označen je kao dodatak. P19 i P20 upozoravaju na dodatne primjere s integralima. Pri izradi simulatora treba ih isključiti iz bodovanja. U P19 navode se pretpostavke derivabilnosti i unutarnje točke za nužan uvjet lokalnog ekstrema.
- U P18–P20 zapis derivacije razbijao je niz znakova i onemogućivao rad kviza. Pri usklađivanju s PR-om 19 zadržan je njegov popravak zapisa derivacije. Dodan je test sintakse skripti u sva 44 poglavlja. Provjeru stvarnog klika vode [testovi u pregledniku](../../alati/upute_preglednik.cjs).
- Razriješiti pogrešan prikaz napretka pri prebacivanju kartica na višoj razini. U P19 se postoci 94, 96 i 99 postavljaju prema kartici bez provjere riješenih zadataka. Provjeriti da se spremanje između razina ne preklapa.
