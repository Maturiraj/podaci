# Logika · što se može zaključiti?

Ovo su izvorne dopunske vježbe za skriptu. [Šest arhivskih provjera](Protuprimjeri.csv) povezuje ih s konkretnim dvojbama iz ispita. [Python](../../alati/log_protuprimjeri.py) provjerava formalne odnose pod navedenim pretpostavkama. Učenik prije računanja mora odrediti što predstavljaju slova i na koji se dio rečenice odnosi nijek.

## LOG-15 · kako opovrgnuti obećanje

Redar najavljuje da će svatko tko pokaže ulaznicu dobiti program. Za jednoga posjetitelja neka A znači da je pokazao ulaznicu, a B da je dobio program.

**Zadatak.** Jesu li „pokazao je ulaznicu, ali nije dobio program” i „nije dobio program premda je pokazao ulaznicu” različiti protuprimjeri?

<details><summary>Usporedi s obrazloženjem</summary>

Nisu. Oba opisa tvrde da je A istinit, a B neistinit. Samo taj slučaj opovrgava pogodbu A → B. Promjena redoslijeda sastavnica konjunkcije mijenja naglasak, ali zadržava iste istinitosne uvjete.

| A | B | A → B | ¬(A → B) | ¬B ∧ A |
|---|---|---|---|---|
| 0 | 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 0 | 0 |
| 1 | 0 | 0 | 1 | 1 |
| 1 | 1 | 1 | 0 | 0 |

</details>

## LOG-18 · što znamo nakon neuspjeha

Ako su i ključ i šifra ispravni, vrata se otvaraju. Vrata se nisu otvorila.

**Zadatak.** Možemo li zaključiti da su i ključ i šifra neispravni? Pronađi slučaj koji provjerava tvoj odgovor.

<details><summary>Provjeri protuprimjer</summary>

Ključ može biti ispravan, a šifra pogrešna. Tada su obje polazne tvrdnje istinite, a zaključak da je oboje pogrešno neistinit. Sigurno je samo da barem jedan uvjet nije ispunjen. Prema De Morganovu zakonu vrijedi ¬(K ∧ Š) ≡ ¬K ∨ ¬Š.

</details>

## LOG-17 · je li cijela mogućnost ostvarena

Ekipa je izvela točno jedan od dvaju programa. U prvome je snimila i montirala film, u drugome je uvježbala nastup i poslala pozivnice. Znamo da je film snimljen i da je gost prihvatio pozivnicu. Pretpostavimo da je prihvaćena pozivnica sigurno bila poslana.

**Zadatak.** Je li time dokazano da film nije montiran?

<details><summary>Prikaži jedan dopušteni raspored</summary>

Film je snimljen i montiran. Pozivnice su poslane, ali nastup nije uvježban. Ostvaren je samo prvi cjelovit program i gost je mogao prihvatiti pozivnicu. Zaključak o nemontiranom filmu zato ne slijedi. Drukčije bi bilo kad bismo znali da je ekipa i uvježbala nastup.

</details>

## LOG-06 · tko su svi ostali

U razredu je nekoliko učenika. Predikat P(x,y) znači da učenik x poznaje učenika y.

**Zadatak.** Zašto formula ∃x ∀y (y ≠ x ∧ P(x,y)) ne izražava da netko poznaje sve ostale učenike? Ispravi je.

<details><summary>Provjeri uvrštavanjem</summary>

Za svakog odabranog učenika x među mogućim vrijednostima y nalazi se i x. Tada je y ≠ x neistina pa pada cijela konjunkcija. Uvjet treba ograničiti zahtjev za poznavanjem na druge učenike. Odgovara ∃x ∀y (y ≠ x → P(x,y)). Formula ne kaže poznaje li učenik samoga sebe.

</details>

## LOG-08 · je li preostala treća mogućnost

Na stolu je po jedna crvena, zelena i plava jednobojna kartica. Promatraj pojmove „crvena kartica” i „zelena kartica”.

**Zadatak.** Jesu li pojmovi protuslovni samo zato što ista kartica ne može pripadati obama?

<details><summary>Provjeri opseg pojmova</summary>

Nisu. Plava kartica ne pripada ni jednom od tih dvaju opsega. Za protuslovlje bi morali obuhvatiti cijelu zadanu domenu i ne imati zajedničkih elemenata. To postižu „crvena kartica” i „kartica koja nije crvena”.

</details>

## Napomene za urednika

Na [stranici drugog roka 2018.](https://www.ncvvo.hr/drzavna-matura-2017-2018-jesenski-rok/) nalazi se [paket za Logiku](https://www.ncvvo.hr/wp-content/uploads/2018/08/LOG18jesen.zip). Ponovnim dohvatom nađena su četiri ista PDF-a kao u arhivi. U listu s odgovorima prva stranica sadrži oznake za zatvorene čestice. Druga stranica ima neispunjena polja ocjenjivača. Drugi obrazac u paketu također ne donosi rješenja. Od 51 čestice, 26 iz zadataka 9–20 stoga ostaje bez potvrđenog ključa. Raspored bodova nije dokaz o točnosti odgovora.

Formalizacije u tablici provjera služe za raspravu o mogućim tumačenjima. Za 2024-I P5.4 simboli A i B označavaju dvije radnje prvog sudionika, C hrabrost drugog sudionika, D sam poziv, a E pristanak. Kod 2024-I P6.1 A i B su dva polazna uvjeta, a C neželjena posljedica. Kod 2024-I P6.2 i 2024-II P3.3 A je uvjet, B posljedica izvorne pogodbe. Prije bodovanja treba odvojeno prosuditi opravdanost prijevoda rečenice u formulu.
