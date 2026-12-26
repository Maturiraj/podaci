"""Prikaži kojim se originalnim vježbama uvježbava korak izostavljen u ispitnoj čestici."""
import csv
from pathlib import Path
import sys
from napredak import rows, root

assignments = {
    'podatak': ['2025-II-22'],
    'usporedba': ['2024-II-23'],
    'namjena': ['2025-I-26','2026-II-30'],
    'stav': ['2025-II-30'],
    'uputa': ['2024-I-25','2024-II-27'],
    'naziv': ['2024-II-24','2025-I-22','2026-I-24','2026-II-25'],
    'ton': ['2024-I-29','2026-I-27','2026-I-30'],
    'slika': ['2025-I-27'],
    'zavrsetak': ['2026-I-25','2026-II-29'],
    'razdoblje': ['2025-II-36'],
}

def main():
    code = (Path(sys.argv[1])/'app/skripte/hrv/Dokaz.jsx').read_text()
    tasks = {r['ID']:r for r in rows('rokovi-obradeni/HRV/Provjerene-veze.csv')
             if 2023<=int(r['ID'][:4])<=2026 and r['Odluka']=='Povijesna razlika · djelomično'}
    output = []
    for key, ids in assignments.items():
        marker = "['"+key+"', '"
        assert code.count(marker)==1
        left,right = code.split(marker)
        name = right.split("'",1)[0]
        for ident in ids:
            row = tasks.pop(ident)
            outcome = row['Ishod']
            assert left.rsplit("'HRV-",1)[-1].split("'")[0] == outcome[4:]
            path = 'h03/vjezbe' if outcome=='HRV-18-001' else 'h31'
            output.append([ident,outcome,row['Obrazloženje'],name,key,'/skripte/hrv/'+path+'#'+outcome,row['NCVVO'],row['Od stranice'],row['Do stranice']])
    assert not tasks and len(output)==18
    with (root/'analiza/HRV/revizija/Dodatna-primjena.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Zadatak','Ishod','Ograničenje izvornika','Nova vježba','Oznaka','Ruta u prijedlogu','NCVVO','Od stranice','Do stranice'])
        w.writerows(sorted(output))

if __name__=='__main__':
    main()
