"""Lokalna provjera arhivskih snimki stranih jezika, bez izvoza zvuka."""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import csv
import hashlib
from pathlib import Path
import subprocess
from napredak import rows,root

archive=root.parent/'izvori-skripti'
cache=archive/'provjera-audio'
def inspect(digest):
    path=archive/'objekti'/digest[:2]/digest
    if not path.is_file():
        return 'Datoteka nije u arhivi',''
    with path.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==digest
    target=cache/(digest+'.v1')
    if target.is_file():
        return 'Dekodirano',target.read_text()
    try:
        job=subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-progress','pipe:1','-threads','1','-i',str(path),'-map','0:a:0','-f','null','-'],capture_output=True,timeout=120,text=True)
    except subprocess.TimeoutExpired:
        return 'Vrijeme isteklo',''
    values=dict(line.split('=',1) for line in job.stdout.splitlines() if '=' in line)
    if job.returncode or job.stderr or values.get('progress')!='end':
        return 'Pogreška pri dekodiranju',''
    duration=values.get('out_time_us','')
    if not duration.isdigit() or int(duration)<=0:
        return 'Neodređeno trajanje',''
    seconds=str(round(int(duration)/1e6,3))
    target.write_text(seconds)
    return 'Dekodirano',seconds

def generate():
    cache.mkdir(exist_ok=True)
    files=[r for group in ('ENG','Jezici') for r in rows('rokovi-obradeni/'+group+'/Audio.csv')]
    hashes=sorted({r['SHA256'] for r in files})
    with ThreadPoolExecutor(4) as pool:
        results=dict(zip(hashes,pool.map(inspect,hashes),strict=True))
    with (root/'rokovi-obradeni/Snimke.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Ispit','Datoteka','Provjera','Završno vrijeme u sekundama','SHA256','NCVVO'])
        for r in files:
            w.writerow([r.get('Rok') or r['Razinski rok'],r['Datoteka'],*results[r['SHA256']],r['SHA256'],r['NCVVO']])
    print(len(files),'zapisa',len(hashes),'različitih otisaka',Counter(results[r['SHA256']][0] for r in files))
if __name__=='__main__':
    generate()
