"""Neovisna provjera približnih vremena na izvornom zvuku, bez prepisivanja govora."""
import csv
import subprocess
from collections import Counter
from functools import lru_cache

import numpy as np
from scipy.signal import correlate
from eng_vremena import source, directory

HZ = 4000

@lru_cache(maxsize=1)
def samples(h):
    raw = subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1',
        '-i',str(source(h)),'-ar',str(HZ),'-ac','1','-f','f32le','-'])
    return np.frombuffer(raw, np.float32).astype(np.float64)

def align(x, start, repeat, *, window=12):
    # Ne prijeći u ponavljanje niti uzimati tišinu kao dokaz.
    size = min(window, repeat-start-1, len(x)//HZ-repeat)
    if size < 4:
        return None, 0
    a = x[start*HZ:(start+size)*HZ]
    lo = max(start+size, repeat-8)
    b = x[lo*HZ:(repeat+size+8)*HZ]
    a = a - a.mean()
    aa = a@a
    if aa < 1e-6 or len(b) < len(a):
        return None, 0
    def sums(v):
        t = np.cumsum(np.r_[0.,v])
        return t[len(a):]-t[:-len(a)]
    bb = sums(b*b)-sums(b)**2/len(a)
    corr = correlate(b,a,mode='valid',method='fft')/np.sqrt(aa*np.maximum(bb,1e-6))
    idx = int(corr.argmax())
    return lo+idx/HZ, float(corr[idx])

def main():
    with (directory/'Vremena.csv').open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    result = []
    for row in rows:
        start, repeat = int(row['Prvi prolaz s']), int(row['Ponavljanje s'])
        pos, value = align(samples(row['Snimka SHA256']),start,repeat)
        ok = value>=0.65 and abs(pos-repeat)<=4
        result.append([row['ID'], start, repeat, round(pos,3) if pos is not None else '',
                       round(value,4), 'Podudaranje' if ok else 'Provjeriti zvuk'])
    with (directory/'Ponavljanja.csv').open('w',encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['ID','Prvi prolaz s','Prijedlog ponavljanja s','Maksimum s','Korelacija','Signal'])
        w.writerows(result)
    print(Counter(r[-1] for r in result))

if __name__ == '__main__':
    main()
