"""Složi pregled za nastavu uz očuvanje izvornog statusa svake procjene."""
from collections import Counter
import re
from hrv_lekcije import HR, OUT, rows, write, generate


def by_id(name):
    data = rows(name)
    keyed = {x['ID']: x for x in data}
    assert len(keyed) == len(data), name
    return keyed


def build():
    generate()
    q = by_id('Pitanja')
    auto = by_id('pregled/Veze-pregleda')
    assert set(auto) == set(by_id('Za-pregled')) and len(auto)==3361
    extra = {}
    for name in ['Tumacenje','Citanje','Jezik','Knjizevnost']:
        block = by_id('pregled/'+name)
        assert not extra.keys() & block.keys()
        extra.update(block)
    assert set(extra)==set(by_id('pregled/Za-rucni-pregled')) and len(extra)==2024
    control = by_id('pregled/Prosudba-razlika')
    assert set(control) == {x['ID'] for x in rows('pregled/Kontrola') if x['Isti ishod']=='Ne'}
    assert not control.keys() & auto.keys()
    matrix = by_id('skripta/Matrica')
    confirmed = by_id('revizija/Ishodi-u-skriptama')
    assert len(confirmed)==65 and len(rows('revizija/Provjera-ispravaka'))==21
    assert len(rows('revizija/Aktivna-poglavlja'))==28
    lessons = {p.stem:p.read_text() for p in OUT.glob('H*.md')}
    assert len(lessons)==32
    for v in matrix.values():
        assert lessons[v['Dopuna']].count('## '+v['Vježba']+'\n')==1
    for doc in lessons.values():
        assert doc.count('<details>')==doc.count('</details>')
        for target in re.findall(r'\]\(#(tekst-[^)]+)\)',doc):
            assert '## '+target.replace('-',' ').title()+'\n' in doc
    result, changes = [], []
    for key,r in q.items():
        if r['Status']=='Izuzeto':
            continue
        outcome, plan = r['Ishodi'],r['Plan']
        status, why = r['Status'],r['Osnova procjene']
        if key in control:
            x = control[key]
            outcome, plan, why = x['Ishod'],x['Plan'],x['Obrazloženje']
            status = 'Usporedba neslaganja'
        if key in auto:
            first = auto[key]
            assert (first['SHA256'],first['PDF stranica'],first['Prvotni plan'],first['Prvotni ishod']) == (r['SHA256'],r['PDF stranica'],plan,outcome)
            status = first['Status pregleda']
            if key in extra:
                x = extra[key]
                outcome, plan, why = x['Ishod'],x['Plan'],x['Obrazloženje']
                status = 'Dodatni prijedlog'
            elif status=='Okvir vježbe':
                outcome, plan, why = '',first['Predloženi plan'],first['Dokaz']
            else:
                assert status in ('Potvrđen obrazac','Ispravak prema obrascu')
                outcome, plan, why = first['Predloženi ishod'],first['Predloženi plan'],first['Dokaz']
        assert plan in lessons and why, key
        assert outcome in confirmed or (not outcome and status=='Okvir vježbe'), key
        ref = matrix[outcome]['Mjesto'] if outcome else plan+'.md'
        line = [key,r['PDF stranica'],r['Status'],r['Ishodi'],r['Plan'],status,outcome,plan,why,ref]
        result.append(line)
        if outcome and (outcome!=r['Ishodi'] or plan!=r['Plan']):
            changes.append(line)
    count=Counter(x[5] for x in result)
    assert len(q)==5222 and len(result)==5206 and count['Okvir vježbe']==86
    header=['ID','PDF stranica','Početni status','Početni ishodi','Početni plan','Metoda','Prijedlog ishoda','Plan pitanja','Osnova','Srodna vježba u skripta/']
    write('Radna-matrica',header,result)
    write('pregled/Promjene',header,changes)
    print(count, 'promjene',len(changes),'od toga ishod',sum(r[3]!=r[6] for r in changes),'plan',sum(r[4]!=r[7] for r in changes))
    print('Različiti ishodi ispita',len(set(r[6] for r in result if r[6])))


if __name__ == '__main__':
    build()
