"""Lokalni izvoz za zadani predmet. Nikada ne upotrebljava putanju iz ZIP-a kao odredište."""
from pathlib import Path
import argparse, csv, hashlib, json, os, re, shutil
parser=argparse.ArgumentParser()
parser.add_argument('plan',help='Primjer SOC ili MAT-A')
parser.add_argument('izvor',type=Path,help='Korijen obnovljene zbirke')
parser.add_argument('cilj',type=Path)
parser.add_argument('--godina',type=int)
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
if not re.fullmatch('[A-Z]+(-[AB])?',args.plan):parser.error('Neispravna šifra')
records=list(csv.reader((root/'rokovi'/(args.plan+'.csv')).open(encoding='utf-8-sig')))[1:]
count=0
for k,year,session,title,kind,hist,key,status,url,ref in records:
 if args.godina and int(year)!=args.godina:continue
 index=args.izvor/'indeks'/(key+'.json')
 if not index.exists():continue
 data=json.loads(index.read_text())
 if data['url']!=url:raise ValueError(key)
 for j,(name,size,sha) in enumerate(data['files']):
  if not re.fullmatch('[a-f0-9]{64}',sha):raise ValueError(key)
  cleaned=re.sub(r'[^\w .()-]+','_',name.split('/')[-1])[-100:]
  try:cleaned=cleaned.encode('cp437').decode('cp852')
  except UnicodeError:pass
  if Path(cleaned).suffix.lower() not in {'.pdf','.mp3','.wma','.jpg','.png','.doc','.docx'} or '__MACOSX' in name:continue
  obj=args.izvor/'objekti'/sha[:2]/sha
  with obj.open('rb') as f:
   if hashlib.file_digest(f,'sha256').hexdigest()!=sha:raise ValueError(sha)
  folder=args.cilj/k/year/session/key
  folder.mkdir(parents=True,exist_ok=True)
  target=folder/('%03d-'%j+cleaned)
  if not target.exists():shutil.copyfile(obj,target)
  count+=1
print(count,'priloga u odabranom skupu.')

