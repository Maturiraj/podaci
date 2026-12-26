"""Evidencija osporenih oznaka ispita. Za obnovu treba susjedni klon skripte s poviješću PR-a 16."""
from pathlib import Path
from collections import Counter
import csv, subprocess, re
from napredak import rows,root
before='a931a8c320d2d234c6080feca5646e19816c2512'
after='9593f1e7abc762aab2c423569bf688e6d737f56f'
notes={
 'P01-2024-I-2':'Prepoznavanje iracionalnog broja i usporedba veličina različiti su zahtjevi.',
 'P01-2023-I-5':'Nejednadžba s apsolutnom vrijednošću umjesto prebrojavanja višekratnika.',
 'P10-2024-I-9':'Eksponencijalna jednadžba umjesto promjene vrijednosti linearne funkcije.',
 'P11-2023-I-12':'Linearna kombinacija zadanih vektora umjesto očitanja komponenata s crteža.',
 'P12-2022-II-13':'Određivanje kosinusa iz sinusa i kvadranta umjesto određivanja kuta iz triju stranica.',
 'P13-2021-II-24':'Trokut i upisana kružnica umjesto ploštine između kružnica i plašta valjka.',
 'P17-2023-I-20':'Zbroj dvadeset članova umjesto pet. Razlikuju se prvi član i način zadavanja niza.',
}
def source(commit,path):
 return subprocess.check_output(['git','-C',root.parent/'skripte','show',commit+':'+path],text=True)
def main():
 proof={r['ID']:r for r in rows('rokovi-obradeni/Prosudbe.csv') if r['ID'].startswith('MAT-B-')}
 result=[]
 for i in range(1,19):
  chapter=f'P{i:02}'
  path=f'app/skripte/data/mat/niza/{chapter.lower()}.js'
  a,b=source(before,path).splitlines(),source(after,path).splitlines()
  assert len(a)==len(b)
  for n,line in enumerate(a,1):
   m=re.search(r'MAT B (20\d\d) (LJETO|JESEN) · Zadatak (\d+) · (\d+) bod',line)
   if not m:continue
   y,season,num,points=m.groups()
   code=f"{y}-{'I' if season=='LJETO' else 'II'}-{num}"
   r=proof['MAT-B-'+code]
   assert 'Vježba za samoprovjeru' in b[n-1]
   match='MAT-B '+chapter in r['Poglavlje'].split('|')
   note=notes.get(chapter+'-'+code)
   assert match==bool(note),(chapter,code)
   urls=[f'https://github.com/Maturiraj/skripte/blob/{sha}/{path}#L{n}' for sha in [before,after]]
   result.append([chapter,r['ID'],points,r['Poglavlje'],note or 'Dodijeljena poglavlja službenog zadatka ne uključuju ovo poglavlje. Podrijetlo nije potvrđeno.',r['Obrazloženje'],r['Izvor SHA256'],r['Od stranice'],r['Do stranice'],r['NCVVO'],*urls])
 assert Counter(r[0] for r in result)=={f'P{i:02}':4 for i in range(1,19)}
 with (root/'analiza/MAT/Podrijetlo.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f)
  w.writerow(['Poglavlje B','Stara tvrdnja o izvoru','Stara tvrdnja o bodovima','Poglavlja za službeni zadatak','Razlog uklanjanja','Prosudba službenog zadatka','Knjižica SHA256','Od','Do','NCVVO','Prije','Poslije'])
  w.writerows(result)
 print(len(result),'vježbe, različitih oznaka',len({r[1] for r in result}))
if __name__=='__main__':main()
