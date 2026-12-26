"""Dopuni samo bibliografska polazišta. Ne mijenjaj identifikatore ni povijesne izvoze."""
import argparse
import json
from pathlib import Path
from collections import Counter

notes = Path(__file__).resolve().parents[1]/'analiza/HRV/revizija/Citanje.txt'
answers = {
    'HRV-D15-004': 'Leone iznosi indicije o vezi barunice Castelli i Silberbrandta. Ignjat osporava njegov zaključak. Kad Leone prizna vlastiti odnos s barunicom, otac se mora suočiti i sa sinovom ulogom u obiteljskom sukobu. To priznanje samo po sebi ne dokazuje optužbu o Silberbrandtu.',
    'HRV-D21-004': 'Dijalog razgrađuje sliku skladne građanske obitelji. Najprije pokaži kako Ignjat osporava Leoneovo tumačenje indicija o Silberbrandtu. Zatim objasni kako sinovo priznanje o vlastitom odnosu s barunicom pretvara raspravu o trećoj osobi u izravan sukob oca i sina.'
}


def apply(chapters):
    prompts = dict(line.split('|',1) for line in notes.read_text().splitlines())
    assert len(prompts)==19
    passages = {}
    for c in chapters.values():
        for t in c['tasks']:
            if t['id'][4:] in prompts:
                label = c['texts'][t['text']].split('\n')[0]
                passages[label] = prompts[t['id'][4:]]
    assert len(passages)==len(prompts)
    affected = Counter()
    for c in chapters.values():
        for i, original in enumerate(c['texts']):
            label = original.split('\n')[0]
            if label not in passages:
                continue
            updated = label+'\n\nUputa za čitanje u vlastitom izdanju\n'+passages[label]
            assert original in (label,updated)
            c['texts'][i] = updated
            for t in c['tasks']:
                if t.get('text')==i:
                    affected[t['id'][4:7]]+=1
                    if t['id'] in answers:
                        t['a'] = answers[t['id']]
    print(affected)
    assert affected=={'D15':14,'D16':5,'D21':19,'D22':4}
    return chapters


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path)
    parser.add_argument('--provjeri',action='store_true')
    args=parser.parse_args()
    before=args.file.read_text()
    output=json.dumps(apply(json.loads(before)),ensure_ascii=False,indent=2)+'\n'
    if args.provjeri:
        assert output==before
    else:
        args.file.write_text(output)
