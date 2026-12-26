"""Objedini provjerene zapise u lokalni SQLite. Izvornici ostaju u CSV-u."""
from pathlib import Path
import csv,sqlite3,json,os
root=Path(__file__).resolve().parents[1]
os.chdir(root)
out=Path('Matura-2027.sqlite')
tmp=Path('Matura-2027.sqlite.tmp')
tmp.unlink(missing_ok=True)
db=sqlite3.connect(tmp)
def load(name,source,cols):
 with open('podaci/'+source+'.csv',encoding='utf-8-sig') as f:
  reader=csv.reader(f)
  assert len(next(reader))==len(cols.split(','))
  db.execute('CREATE TABLE '+name+'('+cols+')')
  db.executemany('INSERT INTO '+name+' VALUES ('+','.join(['?']*len(cols.split(',')))+')',reader)
load('planovi','Predmeti','plan TEXT PRIMARY KEY,predmet,broj INTEGER,prvi_rok,drugi_rok,katalog,ishodi INTEGER,struktura INTEGER,broj_izvora INTEGER')
load('izvori','Izvori','predmet,namjena,url,dohvat,konacni_url,naslov')
load('katalozi','Katalozi','opis,url,izvor,naziv,bajtovi INTEGER,sha256')
load('objave','Paketi','id,rok,naziv,vrsta,status,prilozi INTEGER,sha256,url,izvor')
load('datoteke','Datoteke','id,naziv,bajtovi INTEGER,sha256')
load('dokumenti','PDF','id,naziv,stranice INTEGER,znakovi INTEGER,tip,sha256')
load('rokovi','Po-predmetu','plan,godina INTEGER,rok,naziv,vrsta,napomena,id,status,url,izvor')
load('tragovi','Tragovi-kataloga','plan,oznaka,naslov,rijeci,url,status')
load("tragovi_ispita","Tragovi-ispita","plan,oznaka,naslov,godina INTEGER,rok,id,datoteka,stranica INTEGER,rijeci,broj INTEGER,url")
load("zadaci_2026","Zadaci-2026","rok,predmet,razina,dio,broj,orijentir,datoteka,stranica INTEGER,url")
db.execute('CREATE TABLE poglavlja(plan,redni_broj INTEGER,oznaka,blok,naslov,odluka,napomena,PRIMARY KEY(plan,redni_broj))')
for plan in json.load(open('podaci/plan.json')):
 for i,rec in enumerate(plan['a'],1):
  db.execute('INSERT INTO poglavlja VALUES (?,?,?,?,?,?,?)',(plan['id'],i,rec['i'],rec['g'].replace('@',' · '),rec['t'],rec['s'],rec['n']))
db.executescript("""
CREATE INDEX po_oznaci ON poglavlja(plan,oznaka);
CREATE INDEX po_roku ON rokovi(plan,godina,rok);
CREATE INDEX po_paketu ON dokumenti(id);
CREATE INDEX po_izvoru ON datoteke(id);
CREATE VIEW knjizice AS SELECT DISTINCT r.plan,r.godina,r.rok,r.naziv AS opis,r.id,d.naziv,d.stranice,d.tip,d.sha256,r.url FROM rokovi r JOIN dokumenti d USING(id) WHERE d.stranice>0;
CREATE VIRTUAL TABLE pretraga USING fts5(plan,oznaka,naslov,blok, tokenize='unicode61 remove_diacritics 2');
INSERT INTO pretraga SELECT plan,oznaka,naslov,blok FROM poglavlja;
""")
assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
assert not db.execute('SELECT plan FROM planovi p WHERE broj!=(SELECT count(*) FROM poglavlja WHERE plan=p.plan)').fetchall()
print(db.execute("SELECT plan,oznaka,naslov FROM pretraga WHERE pretraga MATCH 'pokretljivosti'").fetchall())
print(db.execute("SELECT count(*) FROM knjizice WHERE plan='SOC' AND godina=2026").fetchone())
db.commit();db.close();tmp.replace(out)
