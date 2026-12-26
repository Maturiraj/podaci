"""Izradi čitljivu skriptu i provjerljivu vezu s katalogom bez čitanja ispitnih ključeva."""
import csv
from collections import defaultdict
from pathlib import Path

HR = Path(__file__).resolve().parents[1] / 'analiza/HRV'
OUT = HR / 'skripta'


def rows(name):
    with (HR / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(name, header, data):
    with (HR / (name + '.csv')).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(data)


def answer(text):
    return '<details><summary>Provjeri odgovor</summary>\n\n' + text + '\n\n</details>'


def generate():
    OUT.mkdir(exist_ok=True)
    titles = {r['Poglavlje']: r['Naslov'] for r in rows('Plan')}
    lessons = [s.split('|') for s in (HR/'lekcije.txt').read_text().splitlines()]
    assert [r[0] for r in lessons] == list(titles) and len(lessons) == 32
    evidence = {r['ID']:r for r in rows('revizija/Ishodi-u-skriptama')}
    catalog = {r['ID']:r for r in rows('Katalog')}
    exercises = rows('Vjezbe')
    assert len(exercises) == len(catalog) == 153 and len(evidence) == 65
    assert {x['ID'] for x in exercises} == set(catalog)
    # Preciznije mjesto pojedinačne vježbe unutar šireg plana ishoda.
    focus = {'18-001':3, '18-002':16, '18-003':7, '18-004':7, '18-005':32,
             '19-001':26, '19-002':20, '19-003':20, '19-004':19, '19-005':20,
             'D13-009':21, 'D13-010':21, 'D13-011':20, 'D13-012':19,
             'D13-001':32, 'D13-006':28, 'D13-007':31, 'D13-008':31,
             'D13-016':24, 'D13-017':24, 'D13-018':24, 'D13-019':31, 'D13-020':23,
             'D14-002':11, 'D14-003':13, 'D14-004':7, 'D14-005':11,
             'D14-011':13, 'D14-012':3, 'D15-001':11, 'D15-009':7, 'D15-013':8,
             'D15-014':4, 'D15-015':9, 'D15-016':7, 'D16-001':5, 'D16-002':8,
             'D16-003':3, 'D16-004':3, 'D16-005':1}
    groups = defaultdict(list)
    for x in exercises:
        key = x['ID'][4:]
        plans = x['Plan'].split(', ')
        target = f'H{focus[key]:02d}' if key in focus else plans[-1] if x['Oznaka polazišta']=='Djelo' and len(plans)>1 else plans[0]
        assert target in titles and x['Zadatak'] and x['Odgovor ili kriterij']
        groups[target].append(x)
    index = ['# Hrvatski jezik · dopune za 2026./2027.',
             'Najprije riješi primjer bez otvaranja odgovora. Za svaki odgovor na pitanje o čitanju označi dokaz u polaznom tekstu. U vježbama uz djela posluži se svojim primjerkom. Pri pisanju razlikuj godišnji izbor od širega popisa.',
             'Svaka od 32 cjeline ima autorski primjer. Uz njih su raspoređene 153 vježbe iz [zbirke](../Vjezbe.csv), svaka jednom. Broj vježbi uz cjelinu nije njezina težina na ispitu. Posebno vježbaj [čitanje prikaza](H31.md), [nepoznati ulomak](H32.md), [esej](H27.md) i [sažetak](H28.md).',
             '[Veza svakog zahtjeva s dopunom](Matrica.csv) · [Nalazi u postojećem kodu](../revizija/README.md) · [Službeni katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf)']
    matrix = []
    for h, lesson, question, solution in lessons:
        number = int(h[1:])
        link = f'https://maturiraj.vercel.app/skripte/hrv/{h.lower()}' if number <= 28 else ''
        index.append(f"- [{h} · {titles[h]}]({h}.md) · Broj zadataka u cjelini — {1+len(groups[h])}")
        doc = [f'# {h} · {titles[h]}', '[Sadržaj](README.md)' + (f' · [Otvori postojeću lekciju]({link})' if link else ' · Dodatna cjelina za rad uz skriptu'),
               lesson, '## Pokušaj sam', question, answer(solution)]
        if h=='H27':
            doc.append('Za ovu godinu otvori i [Matoševe novele](H29.md) te [Šimićevu poeziju](H30.md). Za ogledne zadatke i način bodovanja posluži se [katalogom od 22. stranice](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf#page=22).')
        if h in ('H29','H30'):
            doc.append('U svojem izdanju zapiši naslov, stranicu i prvu riječ odabranog odlomka ili strofe. Uz svaki dokaz napiši što pokazuje i na koji dio polaznoga pitanja odgovara. Za svoj nacrt upotrijebi [upute za esej](H27.md).')
        if h=='H29':
            doc.append('## Tri mjesta za čitanje\n\n- **Camao** · pronađi prvi prizor u kojem papiga ponavlja govor i završnicu. Kako se mijenja uloga ponavljanja?\n- **Cvijet sa raskršća** · usporedi Izabelin prijedlog i Solusovu odluku pri rastanku. Izdvoji sliku prostora kojom se može objasniti odlazak.\n- **Kip domovine leta 188\\*** · pronađi mjesto na kojem pripovjedač vrednuje prizor. Razdvoji vidljivi detalj i njegovu simboličku interpretaciju. Objasni na koga je usmjerena ironija.')
        sources = {}
        sections = []
        for x in groups[h]:
            uid, vid = x['ID'], x['Vježba']
            tag, src = x['Oznaka polazišta'], x['Polazište']
            source = ''
            if src and tag != 'Djelo':
                if src not in sources:
                    sources[src] = tag + str(len(sources)+1)
                source = f' · [Tekst {sources[src]}](#tekst-{sources[src].lower()})'
            sections.extend([f'## {vid}', f"[{x['Vrsta']}]({x['NCVVO']}){source}"])
            if tag=='Djelo':
                sections.append(src.replace("\n","<br>\n"))
            sections.extend([x['Zadatak'],answer(x['Odgovor ili kriterij'])])
            matrix.append([uid,x['Vrsta'],catalog[uid]['Zahtjev'],x['Plan'],h,vid,
                           h+'.md#'+vid.lower(),link,evidence.get(uid,{}).get('Nalaz','Dodatak'),x['NCVVO']])
        for src, label in sources.items():
            doc.extend(['## Tekst '+label, '~~~\n'+src+'\n~~~' if label.startswith('T') else src])
        doc.extend(sections)
        if h in ('H31','H32'):
            doc.append('[Još jedna vježba s rješenjima](../usporedi.md)')
        if number < 32:
            doc.append(f'[Sljedeća cjelina →](H{number+1:02d}.md)')
        (OUT/(h+'.md')).write_text('\n\n'.join(doc)+'\n')
    write('skripta/Matrica',['ID','Vrsta','Zahtjev','Izvorni plan','Dopuna','Vježba','Mjesto','Povezana ruta','Raniji nalaz','NCVVO'],sorted(matrix))
    (OUT/'README.md').write_text('\n\n'.join(index)+'\n')
    print(len(lessons),'cjelina i',len(matrix),'veza')


if __name__ == '__main__':
    generate()
