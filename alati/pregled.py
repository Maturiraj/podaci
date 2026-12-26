from pathlib import Path
import csv,os,collections
os.chdir(Path(__file__).resolve().parents[1])
def read(name):return list(csv.reader(open('podaci/'+name+'.csv',encoding='utf-8-sig')))[1:]
a=read('Predmeti')
refs=read('Izvori')
hits=read('Tragovi-kataloga')
src=sum(r[3] in ['HTML','PDF'] for r in refs)
text=f"""# Matura 2027 · podaci za skripte

**28 predmeta · 35 planova · 809 predloženih poglavlja** za školsku godinu 2026./2027. Razdvojene su razine matematike, engleskog, francuskog, njemačkog, španjolskog, talijanskog i latinskog jezika. Manjinski programi obuhvaćaju češki, srpski, mađarski te talijanski jezik i književnost. Talijanski kao strani jezik ima zaseban katalog.

[Analiza pitanja i skripti](analiza/README.md) · [Pokrivenost kataloga po predmetima](pokrice/README.md) · [Početna provjera i vanjske skripte](provjera/README.md) · [Plan poglavlja](podaci/Poglavlja-2027.csv) · [Katalozi i kalendari](podaci/Katalozi.csv) · [Usporedba priprema](Usporedba.md) · [Vanjski izvori](podaci/Izvori.csv) · [Obnova i Python](Obnova.md)

Polazište su [službeni katalozi](https://www.ncvvo.hr/ispitni-katalozi-za-drzavnu-maturu-2026-2027/), [izmijenjeni prvi rok](https://www.ncvvo.hr/izmijenjen-kalendar-i-vremenik-provedbe-ispita-drzavne-mature-u-sk-god-2026-2027-prvi-rok/) i [drugi rok](https://www.ncvvo.hr/kalendar-i-vremenik-provedbe-ispita-drzavne-mature-prvi-i-drugi-rok-2026-2027/). Datumi su dan i mjesec u 2027. Dva datuma u jednom roku označavaju dva dana ispita. Broj poglavlja procijenjen je prema sadržaju i uključuje predložene dopune. NCVVO ne propisuje broj poglavlja.

## Planovi

| Predmet i razina | Poglavlja | Prvi rok | Drugi rok | Izvori |
|---|---:|---|---|---|
"""
for k,t,n,d1,d2,cat,op,st,num in a:
 text+=f'| [{t}](predmeti/{k}.md) | {n} | {d1} | {d2} | [Katalog]({cat}) · [Rokovi](rokovi/{k}.csv) |\n'
text+=f"""
## Što je provjereno

- Svaki plan ima poveznicu na službeni PDF, početnu stranicu ishoda i strukture, redoslijed poglavlja, način obrade i dodatnu literaturu. [Strojno pronađene stranice](podaci/Tragovi-kataloga.csv) pokrivaju {len(set((r[0],r[1]) for r in hits))} od 809 naslova. To su podudarnosti riječi. Predmetni recenzent tek treba potvrditi redak i pokrivenost ishoda u radnoj tablici. Za ostale naslove treba ručno provjeriti katalog, osobito prijevode i jezične vještine.
- [Registar vanjskih izvora](podaci/Izvori.csv) sadrži {len(refs)} zapisa po predmetu i namjeni. Za {src} je dohvaćena stranica ili PDF. Registar uključuje stručne izvore, udžbenike i nastavne materijale. Sedam izravnih online skripti pokriva pet predmeta. Ne pretpostavljamo da je svaka stranica potpuna priprema za našu maturu.
- [Arhiva NCVVO-a](https://www.ncvvo.hr/kategorija/drzavna-matura/provedeni-ispiti/) obuhvaća 37 rokova od 2009./2010. do 2025./2026. i jednu objavu probnih ispita. Python je zabilježio 2.546 poveznica i 2.479 različitih adresa. Lokalno je obrađeno 2.194 adresa, s 12.310 zapisa o prilozima i 11.793 datoteke nakon uklanjanja duplikata prema SHA-256. Brojevi uključuju prijevode, audio za slušanje, obrasce i pomoćne materijale.
- [Nepotpuni dohvat](podaci/Nedostupno.csv) ima 285 različitih adresa. Od toga 207 su pragovi, 56 poveznice bez naslova, 14 analize, četiri probni paketi, tri poveznice povezane s Glazbenom umjetnosti i jedna oštećena arhiva rezultata. Prazne oznake na starim stranicama često stoje uz naslovljene poveznice. Bez usporedbe sadržaja ne tretiraju se kao potvrđeni duplikati. Samostalni glazbeni primjeri ostaju poveznice.
- [Indeks PDF-ova](podaci/PDF.csv) sadrži broj stranica i procjenu vrste dokumenta. Uspješno je otvoreno 9.762 različitih PDF-ova. Oznaka nula zahtijeva provjeru i obuhvaća i datoteke s metapodatcima sustava macOS. Broj stranica nije mjera kvalitete sadržaja.
- Pravila aktualne mature imaju prednost pred starim ispitima. [NCVVO u objavi za prvi rok 2026.](https://www.ncvvo.hr/drzavna-matura-2025-2026-prvi-rok/) navodi da se materijali mogu koristiti isključivo besplatno za kvalitetniju pripremu učenika. Ne preuzimati tekstove tuđih skripti ili snimke u komercijalni proizvod bez odgovarajućih prava.

## Kako pronaći podatak

Za S15 otvori [sociologiju](predmeti/SOC.md), provjeri [katalog na stranici 10](https://www.ncvvo.hr/wp-content/uploads/2026/09/SOC-2027.pdf#page=10) i potraži „pokretljivosti”. Iz [rokova](rokovi/SOC.csv) odaberi prvi rok 2024. Prema ID-u paketa u [PDF indeksu](podaci/PDF.csv) pronađi knjižicu te provjeri polazni tekst uz zadatak 30. Broj zadatka tek nakon provjere poveži s poglavljem.

| Datoteka | Svrha |
|---|---|
| [Rokovi](podaci/Rokovi.csv) i [pokrivenost](podaci/Pokrivenost.csv) | Sve službene objave i status po roku. |
| [Paketi](podaci/Paketi.csv) i [datoteke](podaci/Datoteke.csv) | ID je izveden iz URL-a. SHA-256 identificira sadržaj. |
| [Podjela po predmetu](podaci/Po-predmetu.csv) | Uparivanje prema izvornoj oznaci predmeta i razine. Neoznačene poveznice ostaju u cjelovitom registru. |
| [Urednički plan](podaci/plan.json) | Podloga za generiranje pojedinačnih planova. |
| [Obnova i lokalna pretraga](Obnova.md) | Šifrirani dijelovi na [GitHub Releases](https://github.com/Maturiraj/podaci/releases/tag/matura-2027-v1), provjera, izdvajanje i izrada SQLite baze. |
"""
Path('README.md').write_text(text)

if Path('podaci/Tragovi-ispita.csv').exists():
 group=read('Tragovi-ispita')
 text+='''

## Od poglavlja do ispitne knjižice

[Radni list sa svih 809 poglavlja](podaci/Recenzija.csv) spaja do tri stranice kataloga i tri različita roka po poglavlju. Svaki pojedini plan ima svoj manji list u [mapi za recenziju](recenzija). Uz ishod upiši točnu stranicu, oznaku zadatka i ime recenzenta tek nakon provjere izvornika.

U [indeksu hrvatskog, matematike i engleskog za 2026.](podaci/Zadaci-2026.csv) naći ćeš 514 orijentira za dva roka. Stranica može označavati početak skupine pitanja. Za druge predmete ne postoji potpuna ručna veza pojedinačnih zadataka s lekcijama.

'''
 text+=f'Python je pronašao [moguće stranice ispita](podaci/Tragovi-ispita.csv) za {len(set((r[0],r[1]) for r in group))} poglavlja. Riječ iz naslova može se pojaviti u nepovezanom kontekstu ili u prijevodu. Za skenove, slike i snimke nužan je dodatni pregled.\n'
if Path('podaci/Kopija.csv').exists() and len(set(r[0] for r in read('Kopija')))==18:
 text+='\n[Provjereni dijelovi sigurnosne kopije](podaci/Kopija.csv) · [Dohvat s GitHuba po izvoru](podaci/Dohvat-GitHub.csv)\n'
Path('README.md').write_text(text)
