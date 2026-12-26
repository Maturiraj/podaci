"""Lokalna obnova pojedinih godišta. Ključ nikad ne odlazi na GitHub."""
import argparse,subprocess as sp,pathlib as p,tempfile,hashlib,tarfile,json,os
def run(*a,**kw):return sp.run(a,check=True,**kw)
def decrypt(asset,dest,keyhome,folder,release):
 src=folder/asset
 if not src.exists():run('gh','release','download',release,'--repo','Maturiraj/podaci','-p',asset,'-O',str(src))
 run('gpg','--homedir',str(keyhome),'--batch','--quiet','--output',str(dest),'--decrypt',str(src))
 src.unlink()
def restore(key,year,target,release):
 with tempfile.TemporaryDirectory() as td:
  folder=p.Path(td);keyhome=folder/'keys';keyhome.mkdir(mode=0o700)
  run('gpg','--homedir',str(keyhome),'--batch','--quiet','--import',str(key))
  meta=folder/('DM-'+str(year)+'.json')
  decrypt(meta.name+'.gpg',meta,keyhome,folder,release)
  data=json.loads(meta.read_text())
  for name,checksum in data['dijelovi'].items():
   assert p.Path(name).name==name and name.startswith('DM-') and name.endswith('.tar')
   dest=folder/name
   decrypt(name+'.gpg',dest,keyhome,folder,release)
   with dest.open('rb') as f:
    if hashlib.file_digest(f,'sha256').hexdigest()!=checksum:raise ValueError(name)
   with tarfile.open(dest) as t:
    for m in t:
     if not m.isfile() or not m.name.startswith(('podaci/','katalozi/','indeks/','objekti/')):raise ValueError(m.name)
     t.extract(m,target,filter='data')
   dest.unlink()
  print(year,'Provjereno dijelova',len(data['dijelovi']),'Nedostaje prema početnom stanju',len(data['nedostaje']))
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('key',type=p.Path);a.add_argument('target',type=p.Path);a.add_argument('years',type=int,nargs='+')
 a.add_argument('--release',default='matura-2027-v1')
 args=a.parse_args()
 if args.target.exists() and any(args.target.iterdir()):a.error('Odaberi novu ili praznu mapu.')
 for year in args.years:restore(args.key,year,args.target,args.release)

