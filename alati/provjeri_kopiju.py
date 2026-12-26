import os,pathlib as p,subprocess as sp,sys,json,csv,tempfile,hashlib
from obnovi import decrypt,run
root=p.Path(__file__).resolve().parents[1]
key=p.Path(sys.argv[1]).resolve()
os.chdir(root)
tag='matura-2027-v1'
result=json.loads(sp.check_output(['gh','api','repos/Maturiraj/podaci/releases/497946560']))
assets={x['name']:x for x in result['assets'] if x['state']=='uploaded'}
rows=[];status=[];extra=[];missing=[]
expected={r[7] for r in list(csv.reader(open('podaci/Paketi.csv',encoding='utf-8-sig')))[1:] if r[6]}
with tempfile.TemporaryDirectory() as td:
 folder=p.Path(td);keyhome=folder/'keys';keyhome.mkdir(mode=0o700)
 run('gpg','--homedir',str(keyhome),'--batch','--quiet','--import',str(key))
 for year in range(2027,2009,-1):
  name='DM-'+str(year)+'.json'
  if name+'.gpg' not in assets:continue
  decrypt(name+'.gpg',folder/name,keyhome,folder,tag)
  data=json.loads((folder/name).read_text())
  for n,ch in data['dijelovi'].items():
   asset=assets[n+'.gpg'];rows.append([year,n+'.gpg',asset['size'],asset.get('digest'),ch])
  for url,v in data['dohvat'].items():
   status.append([year,url,v])
   if year!=2027 and url not in expected and v=='OK':extra.append(url)
  missing+=data['nedostaje']
  print(year,len(data['dijelovi']),len(data['nedostaje']),flush=True)
print('Dodatno dohvaćeno',len(extra),'nedostaje',len(missing),'veličina',sum(x[2] for x in rows))
for filename,cols,data in [('Kopija',['Godina','Šifrirani dio','Bajtovi','SHA256 na GitHubu','SHA256 nakon dešifriranja'],rows),('Dohvat-GitHub',['Godina','URL','Rezultat ili SHA256 kataloga'],status)]:
 with open('podaci/'+filename+'.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(cols);w.writerows(data)

