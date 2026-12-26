"""Provjeri jesu li objavljene kućice zimskih listova 2010. doista prazne."""
import csv
import hashlib
from pathlib import Path
import fitz
from napredak import rows,root

def inspect(directory):
    proof=[]
    records={r['Ispit']:r for r in rows('rokovi-obradeni/HRV/Provjera-ključeva.csv')
             if r['ID'] in ('2010-zimskiA-1','2010-zimskiB-1')}
    assert len(records)==2
    for exam,record in sorted(records.items()):
        digest=record['SHA-256']
        raw=(directory/digest[:2]/digest).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest
        with fitz.open(stream=raw,filetype='pdf') as doc:
            assert len(doc)==2
            for i,page in enumerate(doc):
                # Samo prostor odgovora. Identifikacijske kućice su ispod y=710.
                boxes=[d['rect'] for d in page.get_drawings() if abs(d['rect'].width-11.34)<.11
                       and abs(d['rect'].height-11.34)<.11 and d['rect'].y0<710]
                assert len(boxes)=={'2010-zimskiA':[160,142],'2010-zimskiB':[159,147]}[exam][i]
                image=page.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY)
                white=sum(all(image.pixel(round(box.x0*2)+x,round(box.y0*2)+y)[0]==255
                              for x in range(3,19) for y in range(3,19)) for box in boxes)
                assert white==len(boxes)
                proof.append([exam,i+1,len(boxes),white,digest,record['NCVVO paket']])
    return proof

if __name__=='__main__':
    data=inspect(root.parent/'izvori-skripti'/'objekti')
    with (root/'rokovi-obradeni/HRV/Prazni-obrasci.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['Ispit','PDF stranica','Kućice','Kućice s potpuno bijelim središtem','SHA256','NCVVO paket'])
        writer.writerows(data)
