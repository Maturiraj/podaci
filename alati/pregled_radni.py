"""Radni listovi za pojedinačni pregled i spremanje prosudbi.

python alati/pregled_radni.py pripremi KEM      izvadak knjižica i ključeva u ../rad-pregled (izvan repozitorija)
python alati/pregled_radni.py slika SHA256 STR  prikaz stranice za skenove, formule i slike
python alati/pregled_radni.py provjeri KEM      provjeri kratke retke bez zapisa
python alati/pregled_radni.py spremi KEM        provjeri kratke retke pregleda i zapiši analiza/<predmet>/pregled

Za slušanje se uz stranicu dodaje mjesto u snimci: 7@3:45 = dio 3, 45. sekunda, ili 7@p2 = 2. stranica
službenoga prijepisa.

Kratki redak: ID;stranice;ishod;poglavlje;ključ;status;obrazloženje
stranice: prazno za stranicu iz popisa ili 4-5 · ključ: k1.2 = kandidat 1, stranica 2 · više oznaka odvaja |
"""
from collections import defaultdict,Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import pymupdf as fitz
fitz.TOOLS.mupdf_display_errors(False)

root=Path(__file__).resolve().parents[1]
work=root.parent/'rad-pregled'
OUTPUT={'Potvrđeno','Otvoreno','Pisanje','Skupina','Povijesna iznimka','Izuzeto u knjižici','Priznato svima'}
HEAD=['ID','Od stranice','Do stranice','Ishod','Plan','Obrazloženje','Ključ SHA256','Stranica ključa','Status']

def rows(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def path(digest):
    return root.parent/'izvori-skripti'/'objekti'/digest[:2]/digest

def items(plan):
    """ID → (ispit, sastavnica, stranica, SHA knjižice)."""
    result={}
    for group in ('Izborni','Dodatni','Jezici','Ostali','ENG'):
        for r in rows(f'rokovi-obradeni/{group}/Cestice.csv'):
            if (r.get('Plan') or r.get('Predmet'))!=plan:
                continue
            exam=r.get('Knjižica ID') or r.get('Razinski rok') or r.get('Izdanje') or r['Rok']
            result[r['Čestica']]=(exam,r.get('Sastavnica') or r.get('Vrsta') or r.get('Oblik'),int(r['PDF stranica']),r['SHA256'],r['Paket'])
    if not result:
        raise SystemExit('Nema čestica za '+plan)
    return result

def keys():
    result=defaultdict(list)
    for r in rows('rokovi-obradeni/Kandidati-kljuceva.csv'):
        h=r['SHA256 kandidata']
        if h and h not in [x[0] for x in result[r['Ispit ili knjižica']]]:
            result[r['Ispit ili knjižica']].append((h,r['Kandidat'].split('/')[-1],r['Signal']))
    for r in rows('rokovi-obradeni/Prijepisi.csv'):
        result[r['Ispit']].append((r['Prijepis SHA256'],r['Datoteka'].split('/')[-1],'PRIJEPIS SLUŠANJA, nije ključ'))
    return result

def text(digest,only=None):
    """Tekst po stranici; dva uzastopna razmaka i prazni redovi se sažimaju."""
    if not path(digest).is_file():
        yield 0,'[NEMA U PREDMEMORIJI]'
        return
    if not path(digest).read_bytes()[:1024].count(b'%PDF-'):
        yield 0,'[NIJE PDF: metapodatak sustava]'
        return
    with fitz.open(path(digest),filetype='pdf') as pdf:
        for n,page in enumerate(pdf,1):
            if only and n not in only:
                continue
            body='\n'.join(' '.join(x.split()) for x in page.get_text(sort=True).splitlines() if x.strip())
            if len(body)<=40:
                cached=work/'ocr'/f'{digest}-{n}.txt'
                if cached.is_file():
                    body='\n'.join(' '.join(x.split()) for x in cached.read_text().splitlines() if x.strip())
                    body='[OCR, provjeriti prema slici]\n'+body
                else:
                    body+='\n[BEZ TEKSTA: otvoriti sliku]'
            yield n,body

LANGUAGE={'CES':'ces','SRP':'srp+srp_latn+hrv','MAG':'hun+hrv','ITA':'ita','TAL':'ita+hrv','NJEM':'deu+hrv','FRA':'fra+hrv','SPA':'spa+hrv','LAT':'lat+hrv','GRK':'grc+hrv','ENG':'eng'}

def recognize(job):
    digest,n,language=job
    target=work/'ocr'/f'{digest}-{n}.txt'
    with fitz.open(path(digest),filetype='pdf') as pdf:
        image=pdf[n-1].get_pixmap(dpi=200,colorspace=fitz.csGRAY).tobytes('png')
    done=subprocess.run(['tesseract','-','-','-l',language,'--psm','4'],input=image,capture_output=True,check=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'})
    target.write_bytes(done.stdout)

def ocr(plan):
    """Prepoznaj samo stranice bez tekstnoga sloja koje još nisu u predmemoriji."""
    (work/'ocr').mkdir(parents=True,exist_ok=True)
    data,available=items(plan),keys()
    digests={v[3] for v in data.values()}|{x[0] for e in {v[0] for v in data.values()} for x in available[e]}
    jobs=[(h,n,LANGUAGE.get(plan.split('-')[0],'hrv')) for h in sorted(digests) for n,body in text(h) if '[BEZ TEKSTA' in body]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(recognize,jobs))
    print(plan,'OCR stranica',len(jobs))

def recordings():
    result=defaultdict(list)
    for r in rows('rokovi-obradeni/Raspored-snimki.csv'):
        if not r['Status'].startswith(('Isključiti','Zasebna')):
            result[r['Ispit']].append((int(r['Broj dijela'] or 0),r['Snimka SHA256']))
    return {k:sorted(v) for k,v in result.items()}

def heard(parts):
    """Strojni prijepis po dijelovima; ponovljeni odsječci zapisuju se samo jednom."""
    seen=[]
    for part,digest in parts:
        source=work/'zvuk'/(digest+'.json')
        if not source.is_file():
            yield f'-- dio {part}: NEMA STROJNOG PRIJEPISA'
            continue
        lines=[]
        for begin,_,said in json.loads(source.read_text()):
            tokens=set(re.findall(r'\w{3,}',said.lower()))
            again=len(tokens)>5 and any(len(tokens&x)/len(tokens)>0.85 for x in seen)
            if not again:
                lines.append(f'{part}:{begin:.0f} {said}')
                seen.append(tokens)
        yield f'-- dio {part}\n'+'\n'.join(lines)

def prepare(plan):
    folder=work/plan
    (folder/'out').mkdir(parents=True,exist_ok=True)
    data,available,sound=items(plan),keys(),recordings()
    exams=defaultdict(list)
    for k,v in data.items():
        exams[v[0]].append((k,*v[1:]))
    with (folder/'KATALOG.txt').open('w',encoding='utf-8') as f:
        for r in rows(f'analiza/{plan}/Katalog.csv'):
            print(r['ID'],r['Vrsta'].replace('Kataloška stavka','').strip(),r['Zahtjev'],'→',r['Plan'],sep=' | ',file=f)
        print('\nPOGLAVLJA',file=f)
        for r in rows(f'analiza/{plan}/Plan.csv'):
            print(r['Poglavlje'],r['Naslov'],sep=' | ',file=f)
        repeated=Counter(r['Zahtjev'] for r in rows(f'analiza/{plan}/Katalog.csv'))
        if max(repeated.values())>1:
            print('\nPAŽNJA: isti tekst zahtjeva ponavlja se u različitim potpodručjima. Potpodručje odredi prema stranicama kataloga u nastavku.',file=f)
            pages=defaultdict(set)
            for r in rows(f'analiza/{plan}/Katalog.csv'):
                if repeated[r['Zahtjev']]>1 and '#page=' in r['Referenca']:
                    url,page=r['Referenca'].split('#page=')
                    pages[url.split('/')[-1]].add(int(page))
            for name,numbers in pages.items():
                with fitz.open(root.parent/'izvori-skripti/katalozi'/name) as pdf:
                    for n in sorted(numbers):
                        print(f'-- katalog str. {n}','\n'.join(x.strip() for x in pdf[n-1].get_text().splitlines() if x.strip() not in ('','•')),sep='\n',file=f)
    for exam,questions in exams.items():
        with (folder/(exam+'.txt')).open('w',encoding='utf-8') as f:
            print('ISPIT',exam,'· zapisa',len(questions),file=f)
            for n,(h,name,signal) in enumerate(available[exam],1):
                print(f'--- k{n} {name} [{signal}] {h}',file=f)
                if 'prazan obrazac' in signal and any('Ključ' in x[2] for x in available[exam]):
                    print('[izostavljeno: vjerojatno prazan obrazac, ključ je naveden zasebno]',file=f)
                    continue
                for page,body in text(h):
                    print(f'-- k{n}.{page}\n{body}',file=f)
            if any(part=='Slušanje' for _,part,*_ in questions) and not any('PRIJEPIS' in x[2] for x in available[exam]):
                print('--- STROJNI PRIJEPIS (dio:sekunda, ponavljanja izostavljena)',*heard(sound.get(exam,[])),sep='\n',file=f)
            books=defaultdict(lambda:defaultdict(list))
            for k,part,page,h,_ in questions:
                books[h][page].append(k+(f' ({part})' if part in ('Pisanje','esej','Slušanje') else ''))
            for h,by_page in books.items():
                print('=== KNJIŽICA',h,file=f)
                last=0
                for page,body in text(h):
                    if page>=min(by_page):
                        ids=by_page.get(page)
                        print(f'-- str. {page}'+(' · ID: '+', '.join(ids) if ids else ''),body,sep='\n',file=f)
    print(plan,len(exams),'ispita',len(data),'zapisa',folder)

def save(plan,write=True):
    subject=plan.split('-')[0]
    data,available,sound=items(plan),keys(),recordings()
    transcripts={r['Ispit']:r['Prijepis SHA256'] for r in rows('rokovi-obradeni/Prijepisi.csv')}
    catalog={r['ID'] for r in rows(f'analiza/{plan}/Katalog.csv')}
    chapters={r['Poglavlje'] for r in rows(f'analiza/{plan}/Plan.csv')}
    expected=defaultdict(dict)
    for k,v in data.items():
        expected[v[0]][k]=v
    destination=root/'analiza'/subject/'pregled'
    if write:
        destination.mkdir(parents=True,exist_ok=True)
    total=Counter()
    faults=0
    for file in sorted((work/plan/'out').glob('*.csv')):
        exam=file.stem
        problems=[]
        result={}
        for line in file.read_text(encoding='utf-8-sig').splitlines():
            if not line.strip() or line.startswith('ID;'):
                continue
            cells=[c.strip() for c in line.split(';',6)]
            if len(cells)!=7:
                problems.append('Broj polja: '+line[:60])
                continue
            k,span,codes,chapter,key,status,reason=cells
            reason=reason.replace(';',',')
            if k not in expected[exam] or k in result:
                problems.append('Nepoznat ili ponovljen ID '+k)
                continue
            part,page,sha=expected[exam][k][1:4]
            span,_,place=span.partition('@')
            transcript=['','','','']
            if part=='Slušanje':
                official=transcripts.get(exam)
                try:
                    if official:
                        assert place.startswith('p')
                        a,_,b=place[1:].partition('-')
                        transcript=[official,int(a),int(b or a),'Službeni prijepis']
                    elif place:
                        number,_,second=place.partition(':')
                        digests=dict(sound[exam])
                        transcript=[digests[int(number)],int(second),int(second),'Strojni prijepis']
                    else:
                        assert status=='Otvoreno'
                except (ValueError,KeyError,AssertionError):
                    problems.append(k+' mjesto u snimci '+place)
            first,_,last=(span or str(page)).partition('-')
            last=last or first
            if not (first.isdigit() and last.isdigit() and int(first)<=int(last)):
                problems.append(k+' stranice')
                continue
            if path(sha).is_file():
                with fitz.open(path(sha),filetype='pdf') as pdf:
                    if not 1<=int(first)<=int(last)<=len(pdf):
                        problems.append(k+' izvan knjižice')
            digest=key_page=''
            if key:
                try:
                    number,key_page=key.removeprefix('k').split('.')
                    digest=available[exam][int(number)-1][0]
                    with fitz.open(path(digest),filetype='pdf') as pdf:
                        assert 1<=int(key_page)<=len(pdf)
                except (ValueError,IndexError,AssertionError):
                    problems.append(k+' ključ '+key)
            if status not in OUTPUT:
                problems.append(k+' status '+status)
            if status in ('Otvoreno','Skupina','Izuzeto u knjižici','Povijesna iznimka','Priznato svima') and not codes:
                pass
            elif not codes or not set(codes.split('|'))<=catalog or not chapter or not set(chapter.split('|'))<=chapters:
                problems.append(k+' oznake '+codes+' '+chapter)
            if status in ('Izuzeto u knjižici','Povijesna iznimka','Priznato svima') and (codes or chapter):
                problems.append(k+' iznimka ima ishod')
            if status in ('Potvrđeno','Povijesna iznimka','Priznato svima') and not digest:
                problems.append(k+' bez ključa')
            if (part in ('Pisanje','esej'))!=(status=='Pisanje'):
                problems.append(k+' sastavnica pisanja')
            if len(reason)<15:
                problems.append(k+' obrazloženje')
            result[k]=[k,first,last,codes,chapter,reason,digest,key_page,status,*transcript]
        missing=set(expected[exam])-set(result)
        if missing:
            problems.append(f'Nedostaje {len(missing)}: '+', '.join(sorted(missing)[:8]))
        if problems:
            faults+=1
            print(exam,'NIJE SPREMLJENO',*problems[:12],sep='\n  ')
            continue
        if write:
            for kind in ('Kontekst','Slusanje'):
                selected=[result[k] for k in expected[exam] if (expected[exam][k][1]=='Slušanje')==(kind=='Slusanje')]
                if not selected:
                    continue
                extra=['Zvuk SHA256','Mjesto od','Mjesto do','Dokaz slušanja'] if kind=='Slusanje' else []
                with (destination/f'{kind}-{exam}.csv').open('w',encoding='utf-8-sig',newline='') as f:
                    w=csv.writer(f,delimiter=';')
                    w.writerow(HEAD+extra)
                    w.writerows(r[:len(HEAD)+len(extra)] for r in selected)
        total.update('Djelomično' if r[8]=='Potvrđeno' and r[5].startswith('Djelomično.') else r[8] for r in result.values())
    print(plan,dict(total),'neispravnih datoteka',faults)
    return faults

if __name__=='__main__':
    action,*args=sys.argv[1:]
    if action=='pripremi':
        for p in args:
            ocr(p)
            prepare(p)
    elif action in ('spremi','provjeri'):
        sys.exit(sum(save(p,action=='spremi') for p in args)>0)
    elif action=='slika':
        digest,page=args[:2]
        target=work/'slike'/f'{digest[:12]}-{page}.png'
        target.parent.mkdir(parents=True,exist_ok=True)
        with fitz.open(path(digest),filetype='pdf') as pdf:
            pdf[int(page)-1].get_pixmap(dpi=int(args[2]) if len(args)>2 else 90).save(target)
        print(target)
