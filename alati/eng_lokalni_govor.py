"""Lokalni radni prijepis za pronalaženje odlomaka. Nije izvor, ključ ni potvrda ishoda.

Koristi faster-whisper 1.2.1 s lokalnim Systran/faster-whisper-base.en.
Predmemorija ostaje izvan javnih repozitorija. Bez slanja snimki i bez izvoza teksta u podaci.
"""
import argparse, csv, hashlib, json, os, subprocess
import numpy as np
from pathlib import Path
from faster_whisper import WhisperModel

root=Path(__file__).resolve().parents[1]
archive=root.parent/'izvori-skripti'
model_sha='2a166925539a16005f14ff328359f9b9adb9dc4fb631bb3b227526862e93e2ef'
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model',type=Path)
    parser.add_argument('rokovi',nargs='+')
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--dijelovi',type=int,nargs='+')
    mode.add_argument('--cijela',action='store_true',help='Jedna snimka, vremena od početka datoteke')
    args=parser.parse_args()
    assert sha(args.model/'model.bin')==model_sha
    cache=archive/'provjera-audio'/'radni-eng'/model_sha
    cache.mkdir(parents=True,exist_ok=True)
    status='Jedna snimka' if args.cijela else 'Numerirani dio'
    parts=[''] if args.cijela else [str(i) for i in args.dijelovi]
    with (root/'rokovi-obradeni/Raspored-snimki.csv').open(encoding='utf-8-sig',newline='') as f:
        sources=[r for r in csv.DictReader(f) if r['Status']==status and r['Ispit'].startswith('ENG-')]
    model=None
    for exam in args.rokovi:
        for i in parts:
            r,=[r for r in sources if r['Ispit']==exam and r['Broj dijela']==i]
            h=r['Snimka SHA256']
            p=archive/'objekti'/h[:2]/h
            assert sha(p)==h
            out=cache/(h+'.json')
            if not out.exists():
                if model is None:
                    model=WhisperModel(str(args.model),device='cpu',compute_type='int8',cpu_threads=2,local_files_only=True)
                pcm=subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(p),'-f','f32le','-ac','1','-ar','16000','-'])
                segments,_=model.transcribe(np.frombuffer(pcm,dtype='<f4'),language='en',beam_size=1,condition_on_previous_text=False,vad_filter=True)
                result=[[round(s.start,2),round(s.end,2),s.text.strip()] for s in segments]
                if not result: raise ValueError(f'Bez prepoznatog govora {exam} {i}')
                tmp=out.with_suffix('.tmp')
                tmp.write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
                tmp.replace(out)
            print(exam,i or 'cijela',h[:10],len(json.loads(out.read_text())),flush=True)
if __name__=='__main__':
    main()
