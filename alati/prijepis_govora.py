"""Lokalni strojni prijepis snimki slušanja u ../rad-pregled/zvuk (izvan repozitorija).

python alati/prijepis_govora.py NJEM-A SPA-A [--model small] [--dretve 4]

Radni dokaz za pregled čestica. Nije službeni prijepis i ne sprema se u repozitorij.
"""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import time

root=Path(__file__).resolve().parents[1]
cache=root.parent/'rad-pregled'/'zvuk'
LANGUAGE={'NJEM':'de','SPA':'es','TAL':'it','FRA':'fr','ENG':'en'}

def schedule(plans):
    with (root/'rokovi-obradeni/Raspored-snimki.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['Ispit'].rsplit('-',2)[0] in plans and not r['Status'].startswith(('Isključiti','Zasebna')):
                yield r['Ispit'],int(r['Broj dijela'] or 0),r['Snimka SHA256']

def main():
    cli=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('planovi',nargs='+')
    cli.add_argument('--model',default='small')
    cli.add_argument('--dretve',type=int,default=4)
    cli.add_argument('--najvise',type=int,default=0)
    a=cli.parse_args()
    from faster_whisper import WhisperModel,BatchedInferencePipeline
    folder=cache/a.model
    folder.mkdir(parents=True,exist_ok=True)
    jobs=[x for p in a.planovi for x in sorted(schedule([p])) if not (folder/(x[2]+'.json')).exists()]
    model=BatchedInferencePipeline(WhisperModel(a.model,device='cpu',compute_type='int8',cpu_threads=a.dretve))
    import numpy as np
    begin=time.time()
    total=0
    for n,(exam,part,digest) in enumerate(jobs,1):
        if a.najvise and n>a.najvise:
            break
        out=folder/(digest+'.json')
        source=root.parent/'izvori-skripti'/'objekti'/digest[:2]/digest
        if out.exists() or not source.exists():
            continue
        pcm=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(source),'-f','f32le','-ac','1','-ar','16000','-'])
        segments,info=model.transcribe(np.frombuffer(pcm,dtype='<f4'),language=LANGUAGE[exam.split('-')[0]],beam_size=1,batch_size=8,vad_filter=True,without_timestamps=False)
        result=[[round(s.start,1),round(s.end,1),s.text.strip()] for s in segments]
        temporary=out.with_suffix('.tmp')
        temporary.write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
        temporary.replace(out)
        total+=info.duration
        print(f'{n}/{len(jobs)} {exam} {part} {info.duration:.0f}s ukupno {total/(time.time()-begin):.1f}x',flush=True)

if __name__=='__main__':
    main()
