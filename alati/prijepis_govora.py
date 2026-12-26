"""Lokalni strojni prijepis snimki slušanja u ../rad-pregled/zvuk (izvan repozitorija).

python alati/prijepis_govora.py NJEM-A SPA-A [--procesi 4]

Model Parakeet TDT 0.6b v3 (int8, sherpa-onnx) preuzima se s Hugging Facea u ../rad-pregled/modeli.
Radni dokaz za pregled čestica. Nije službeni prijepis i ne sprema se u repozitorij.
"""
import argparse
import csv
import json
from multiprocessing import Pool
from pathlib import Path
import subprocess
import time
import numpy as np

root=Path(__file__).resolve().parents[1]
work=root.parent/'rad-pregled'
cache=work/'zvuk'
RATE=16000
model=None

def schedule(plans):
    with (root/'rokovi-obradeni/Raspored-snimki.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['Ispit'].rsplit('-',2)[0] in plans and not r['Status'].startswith(('Isključiti','Zasebna')):
                yield r['Ispit'],int(r['Broj dijela'] or 0),r['Snimka SHA256']

def start():
    global model
    import sherpa_onnx
    d=work/'modeli'/'parakeet'
    model=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=str(d/'encoder.int8.onnx'),decoder=str(d/'decoder.int8.onnx'),joiner=str(d/'joiner.int8.onnx'),tokens=str(d/'tokens.txt'),num_threads=1,model_type='nemo_transducer')

def speech(pcm):
    """Odsječci govora do 28 s, odvojeni najmanje 0,6 s tišine."""
    step=RATE//10
    n=len(pcm)//step
    level=np.sqrt((pcm[:n*step].reshape(n,step)**2).mean(1))
    active=level>max(0.004,np.percentile(level,95)*0.03)
    begin=last=None
    for i in range(n):
        if active[i]:
            if begin is None:
                begin=i
            last=i
        if begin is not None and (i-last>=6 or i-begin>=280 or i==n-1):
            if last-begin>=3:
                yield max(0,begin-2)*step,min(n,last+4)*step
            begin=last=None

def unique(pcm):
    """Utišaj drugi prolaz: prozori od 10 s čija se ovojnica podudara s ranijim zvukom."""
    step=RATE//20
    n=len(pcm)//step
    envelope=np.log(np.sqrt((pcm[:n*step].reshape(n,step)**2).mean(1))+1e-3)
    width,hop=200,20
    size=1<<int(np.ceil(np.log2(n+width)))
    spectrum=np.fft.rfft(envelope,size)
    total=np.concatenate([[0],np.cumsum(envelope)])
    square=np.concatenate([[0],np.cumsum(envelope**2)])
    spread=np.sqrt(np.maximum(1e-6,(square[width:]-square[:-width])/width-((total[width:]-total[:-width])/width)**2))
    drop=np.zeros(n,bool)
    for i in range(width,n-width,hop):
        window=envelope[i:i+width]
        deviation=window.std()
        if deviation<0.3:
            continue
        match=np.fft.irfft(spectrum*np.conj(np.fft.rfft((window-window.mean())/deviation,size)),size)[:i-width+1]
        if (match/width/spread[:i-width+1]).max()>0.93:
            drop[i:i+width]=True
    result=pcm.copy()
    result[:n*step][np.repeat(drop,step)]=0
    return result

def transcribe(job):
    exam,part,digest=job
    source=root.parent/'izvori-skripti'/'objekti'/digest[:2]/digest
    pcm=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(source),'-f','f32le','-ac','1','-ar',str(RATE),'-']),dtype='<f4')
    result=[]
    pcm=unique(pcm)
    for a,b in speech(pcm):
        stream=model.create_stream()
        stream.accept_waveform(RATE,pcm[a:b])
        model.decode_stream(stream)
        if stream.result.text.strip():
            result.append([round(a/RATE,1),round(b/RATE,1),stream.result.text.strip()])
    out=cache/(digest+'.json')
    temporary=out.with_suffix('.tmp')
    temporary.write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
    temporary.replace(out)
    return exam,part,len(pcm)/RATE

def main():
    cli=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('planovi',nargs='+')
    cli.add_argument('--procesi',type=int,default=4)
    a=cli.parse_args()
    cache.mkdir(parents=True,exist_ok=True)
    from huggingface_hub import snapshot_download
    snapshot_download('csukuangfj/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8',local_dir=work/'modeli'/'parakeet',allow_patterns=['*.onnx','tokens.txt'])
    jobs=list(dict.fromkeys(x for p in a.planovi for x in sorted(schedule([p])) if not (cache/(x[2]+'.json')).exists()))
    begin,total=time.time(),0
    with Pool(a.procesi,start) as pool:
        for n,(exam,part,seconds) in enumerate(pool.imap_unordered(transcribe,jobs),1):
            total+=seconds
            print(f'{n}/{len(jobs)} {exam} {part} {seconds:.0f}s ukupno {total/(time.time()-begin):.1f}x',flush=True)

if __name__=='__main__':
    main()
