"""Odvoji položaj u planu od preporučenog mjesta za vježbu."""
import csv
from collections import defaultdict
from napredak import rows,root

REASONS = {
    'ENG-A-10-006':'U poglavljima 17 i 18 uvježbava se čitanje. U 10 i 12 primijeniti gramatičke i značenjske tragove za dopunjavanje. Provjeriti stvarni oblik svake povijesne skupine.',
    'LAT-A-10-009':'Uz analizu proze i stiha u 15 i 16 posebno uvježbati vrste zavisnih rečenica u 13 i 14. Odabir ovisi o vrsti rečenice.',
    'LAT-A-10-007':'Infinitivne konstrukcije obraditi u 9, a ablativ apsolutni u 10. Usporediti oblik u izvornoj rečenici prije izbora.',
    'GRK-09-007':'Uz čitanje i vokabular uvježbati samostalan prijevod konstrukcije u 12.',
    'GRK-09-006':'U 12 usporediti ponuđene prijevode i objasniti razliku u padežu ili glagolskome obliku.',
    'GRK-11-016':'Uz polis u 17 prikazati kazališne pojmove u kontekstu tragedije i komedije u 19.',
    'MAG-15-006':'U 17 isplanirati više gledišta, zatim u 18 obrazložiti i povezati zaključke.',
    'ITA-17-006':'U uvodu povezati poetiku s povijesnim kontekstom, a tumačenje ulomka ostaviti u 16.',
    'ITA-17-007':'U uvodu povezati razvoj autorova stvaralaštva s biografijom. U 16 primijeniti na konkretni ulomak.',
    'HRV-19-001':'Razlučiti primjenu pravila od traženja pogreške. Pravopis i zareze dodatno vježbati u H25 i H26.',
    'HRV-19-002':'Razvrstavanje riječi prema leksičkim obilježjima povezati s H22. Za gramatičke kategorije zadržati jezični plan.',
    'HRV-18-004':'Razlikovati prepoznavanje postupka u ulomku od definicije pojma. H17 i H18 služe i za vježbanje na primjerima.',
    'HRV-18-001':'Prije općeg pregleda otvoriti posebno poglavlje o djelu ako postoji.',
}
OUT=root/'rokovi-obradeni'

def main():
    reviewed={r['ID']:r for r in rows(OUT/'Prosudbe.csv')}
    seen=set()
    by_plan={}
    conflicts=defaultdict(set)
    related=defaultdict(set)
    for row in rows('analiza/Predmeti.csv'):
        p=row['Plan']
        by_plan[p]=({r['ID']:r for r in rows('analiza/'+p+'/Katalog.csv')},
                    {r['Poglavlje']:r['Naslov'] for r in rows('analiza/'+p+'/Plan.csv')})
    for folder in ['Izborni','Dodatni','Jezici','Ostali','MAT','ENG','HRV']:
        name={'MAT':'Zadatci','HRV':'Aktivne-veze'}.get(folder,'Veze')
        for r in rows(f'rokovi-obradeni/{folder}/{name}.csv'):
            if folder=='HRV':
                p='HRV'
                state=r['Pregled']
                chapters=r['Poglavlje pitanja']
            elif folder=='MAT':
                p='MAT-'+r['Razina']
                state='Prijedlog'
                chapters=r['Plan']
            else:
                p=r.get('Predmet') or r.get('Plan') or r['Čestica'][:5]
                state=r.get('Status','Skupina')
                chapters=r['Poglavlje']
            identifier=r.get('ID') or r['Čestica']
            cat,titles=by_plan[p]
            if identifier in reviewed:
                if identifier in seen:
                    continue
                seen.add(identifier)
                item=reviewed[identifier]
                if item['Status'] in ('Otvoreno','Skupina','Izuzeto u knjižici','Povijesna iznimka'):
                    continue
                if item['Status']=='Bod svima' and not item['Ishod']:
                    assert not item['Poglavlje'],identifier
                    continue
                locations=set(filter(None,item['Poglavlje'].split('|')))
                assert locations and locations<=titles.keys(),identifier
                for code in filter(None,item['Ishod'].split('|')):
                    related[p,code].add(identifier)
                    # Uz više poglavlja nije zadano sparivanje po redoslijedu.
                    # Prijavi samo ishod kojemu nijedno mjesto ne odgovara.
                    if locations.isdisjoint(cat[code]['Plan'].split(', ')):
                        for ch in locations:
                            conflicts[p,code,ch,item['Status']].add(identifier)
                continue
            for ch in filter(None,chapters.split(', ')):
                assert ch in titles, (identifier,ch)
                for code in filter(None,r['Ishod'].split('|')):
                    assert code in cat,(identifier,code)
                    related[p,code].add(identifier)
                    if ch not in cat[code]['Plan'].split(', '):
                        conflicts[p,code,ch,state].add(identifier)
    assert seen==reviewed.keys(), reviewed.keys()-seen
    with (OUT/'Razlike-poglavlja.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['Plan','Ishod','Poglavlja u izvornom planu','Poglavlje uz zadatak','Naslov','Vrsta procjene','Zapisa','Primjer ID','Napomena za reviziju'])
        for (p,code,ch,state),ids in sorted(conflicts.items()):
            cat,titles=by_plan[p]
            writer.writerow([p,code,cat[code]['Plan'],ch,titles[ch],state,len(ids),min(ids),
                             REASONS.get(code,'Usporediti kontekst pitanja i mjesto vježbe prije izmjene plana.')])
    with (OUT/'Zahtjevi-bez-veze.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['Plan','ID','Vrsta','Zahtjev','Poglavlja','NCVVO'])
        for p,(cat,_) in by_plan.items():
            for code,r in cat.items():
                if not related[p,code]:
                    writer.writerow([p,code,r['Vrsta'],r['Zahtjev'],r['Plan'],r['Referenca']])
    print(len(by_plan),'planova,',len(conflicts),'skupina za provjeru položaja vježbe')
if __name__=='__main__':
    main()
