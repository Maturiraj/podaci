"""Neovisna provjera odabranih formalizacija. Nije prepisani ključ ni pokus automatskog bodovanja."""
import csv
from itertools import product
from napredak import rows,root

def implies(a,b):
    return not a or b

def test_forms():
    # Nijek pogodbe ostaje isti nakon zamjene konjunkata.
    for a,b in product([False,True],repeat=2):
        negative=not implies(a,b)
        assert negative == (a and not b) == (not b and a)
        assert implies(a,b)==(not (not b and a))
    assert any(implies(a,b) != (b and a) for a,b in product([False,True],repeat=2))

    # Iz (A i B) -> ne C te C slijedi nijek cjeline, a ne oba nijeka.
    counter=[]
    for a,b,c in product([False,True],repeat=3):
        if implies(a and b,not c) and c:
            assert not (a and b)
            if not (not a and not b):
                counter.append((int(a),int(b),int(c)))
    assert counter==[(0,1,1),(1,0,1)]

    # Isključiva disjunkcija. Čak i ako pristanak podrazumijeva poziv,
    # ne izjednačujemo taj poziv s cijelom drugom granom.
    cases=[]
    for a,b,c,d,e in product([False,True],repeat=5):
        premise=(a and b) != (c and d)
        if premise and a and e and implies(e,d) and b:
            cases.append(tuple(map(int,(a,b,c,d,e))))
    assert cases==[(1,1,0,1,1)]

    # Primjer s jednakošću. Za univerzalnu tvrdnju dovoljan je slučaj y=x.
    for size in (1,2,3):
        domain=range(size)
        for x in domain:
            assert not all(y!=x for y in domain)
            assert all(implies(y!=x,y!=x) for y in domain)
    # Nepreklapanje ne jamči iscrpnost.
    assert not ({1} & {2}) and ({1}|{2})!={1,2,3}

def check_inventory():
    source={r['Čestica']:r for r in rows('rokovi-obradeni/Dodatni/Cestice.csv') if r['Predmet']=='LOG'}
    removed=list(rows('analiza/LOG/Izuzeta-polja.csv'))
    assert len(removed)==len({r['Pogrešan ID'] for r in removed})==16
    for r in removed:
        k=r['Pogrešan ID']
        assert k not in source and k.endswith('-P1.4')
        for n in '123':
            item=source[k[:-1]+n]
            assert item['SHA256']==r['Knjižica SHA256'] and item['PDF stranica']==r['PDF stranica'],k
    assert {r['Čestica'] for r in rows('rokovi-obradeni/Dodatni/Veze.csv') if r['Predmet']=='LOG'}==set(source)
    for r in rows('rokovi-obradeni/Dodatni/Rokovi.csv'):
        if r['Predmet']=='LOG':
            assert sum(x['Knjižica ID']==r['Rok ID'] for x in source.values())==int(r['Izdvojene čestice'])

def main():
    test_forms()
    check_inventory()
    audited={r['ID']:r for r in rows('rokovi-obradeni/Prosudbe.csv') if r['ID'].startswith('LOG-')}
    notes={
        '2024-II-P3.3':'Za A → B oba poretka A ∧ ¬B i ¬B ∧ A daju isti nijek u sva četiri slučaja. Usporediti P3.2 i P3.3.',
        '2024-I-P6.2':'Za A → B široki doseg ¬(¬B ∧ A) čuva istinitosne vrijednosti. Uski doseg B ∧ A ne čuva ih za A=0 i B=0. Razjasniti jezični doseg.',
        '2024-I-P6.1':'Ako (A ∧ B) → ¬C, tada uz C vrijedi ¬(A ∧ B). Za A=1, B=0, C=1 ne vrijedi ¬A ∧ ¬B.',
        '2024-I-P5.4':'Grane A ∧ B i C ∧ D. Uz A=B=D=E=1 i C=0 vrijedi isključivi izbor i E → D, ali ne vrijedi ¬B. Dodatna premisa E → C promijenila bi prosudbu.',
        '2022-I-P2.1':'Za svaki odabrani x u domeni, postavljanje y=x pobija ∀y (y≠x ∧ R(x,y)). Provjeriti je li nejednakost trebala biti uvjet pogodbe.',
        '2023-I-P9.2':'U domeni {1,2,3} skupovi {1} i {2} nemaju zajednički element. Treći element izvan oba pokazuje zašto treba provjeriti iscrpnost.'
    }
    out=[]
    for suffix,note in notes.items():
        r=audited['LOG-'+suffix]
        assert r['Status']=='Otvoreno' and r['Ključ SHA256']
        out.append([r[k] for k in ['ID','Ishod','Poglavlje','Od stranice','Do stranice','Stranica ključa','NCVVO']]+[note])
    with (root/'analiza/LOG/Protuprimjeri.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Ishod','Plan','Prva stranica','Zadnja stranica','Stranica ključa','NCVVO','Provjera uz navedene pretpostavke'])
        w.writerows(out)

if __name__=='__main__':
    main()
