"""Presjek kataloga i pet lekcija u PR-u 18. Brojevi redaka vezani su za jedan commit."""
import csv
from pathlib import Path
base = Path(__file__).resolve().parents[1]/'analiza/KEM'
rev = 'c77ec54d5bd4d22e5ea57c1fa28b5aed1ca72f60'
src = f'https://github.com/Maturiraj/skripte/blob/{rev}/app/skripte/data/kem/modules/01-temelji-kemije.js'
# Prvi stupac određuje opseg dokaza. Za svaku stavku ostaje provjera na konačnoj verziji.
findings = {
'10-001': ('704-725','Vrste veza i svojstva spojeva. Dodati razvrstavanje čistih tvari i smjesa po sastavu.'),
'10-004': ('561-570 584-584','Usporedba Na i K. Dodati samostalnu usporedbu halogena s objašnjenjem.'),
'10-005': ('561-570 619-658','Trendovi i iznimke za Mg/Al i F/Cl. Tražiti zajedničko tumačenje četiriju svojstava iz konfiguracija.'),
'11-001': ('716-720 770-777','Procjena iz četiriju razlika elektronegativnosti. Provjeriti primjenu na graničnom slučaju.'),
'12-001': ('704-725','Vrsta veze i vodljivost. Dopuniti usporedbu kemijskih svojstava.'),
'12-002': ('704-725 807-807','Građa i međučestične sile. Dodati usporedbu vrelišta iz izmjerenih podataka.'),
'12-003': ('704-710','Vodljivost krutine i taline NaCl. Dodati utjecaj uvjeta na kemijske promjene.'),
'13-011': ('372-380','Tablica ljusaka. Nedostaje vježba očitavanja nepoznatoga grafa i modela.'),
'13-012': ('704-710 770-777','Primjeri formula. Zatražiti i samostalno imenovanje i pisanje formula.'),
'13-013': ('57-62 780-787','Brojanje čestica i valentnih elektrona. Dodati račun s koeficijentom i zagradama.'),
'14-003': ('780-787','Lewisov prikaz amonijaka opisan koracima. Dodati crtež, ionski primjer i organski spoj.'),
'14-004': ('57-62 102-134','Protoni i neutroni te granični slučaj ¹H. Provjeriti prijenos na zapis nepoznatog nuklida.'),
'14-005': ('205-223 304-304 366-366 437-446','Izotopi i izoelektronski parovi. Zatražiti razvrstavanje miješane skupine čestica.'),
'14-006': ('217-217 273-292 310-324','Ponderirana relativna atomska masa klora. Nedostaje račun relativne i apsolutne mase molekule.'),
'14-007': ('370-396 437-456','Konfiguracije atoma i iona. Zatražiti i zbrojeve po ljuskama iz položaja u sustavu.'),
'14-013': ('704-725 770-777 818-818','Ionska i kovalentna veza. Dodati spoj u kojem se pojavljuju obje vrste veza.'),
'14-014': ('740-740 780-787 801-801','Oblici molekula. Dodati postupak prebrojavanja elektronskih domena i samostalan primjer iona.'),
'15-002': ('725-725 807-807','Vodikova veza. Usporediti dominantne interakcije polarnih i nepolarnih molekula.'),
'15-003': ('370-396 437-500','Konfiguracije Cl, Cl⁻ i Fe³⁺ te iznimke Cr i Cu. Provjeriti samostalno zapisivanje na novom ionu.'),
'15-004': ('411-417 597-617 638-638','Perioda i skupina iz konfiguracije. Dodati provjeru obrnutog postupka s helijem.'),
'15-005': ('725-725 807-807','Vodikove veze u vodi. Usporediti sposobnost stvaranja veza u čistim tvarima i u vodi.'),
'16-005': ('584-584','Reaktivnost Na i K. Nedostaje predviđanje reaktivnosti spojeva.'),
}
with (base/'Katalog.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==len({r['ID'] for r in rows})==123
assert {'KEM-'+key for key in findings} <= {r['ID'] for r in rows}
with (base/'Revizija.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f)
    out.writerow([*rows[0],'Opseg','Nalaz i sljedeći korak','Dokaz u PR-u 18'])
    for row in rows:
        loc,note=findings.get(row['ID'][4:],('','Nema zasebne obrade u ovih pet poglavlja. Provjeriti pri izradi navedene cjeline plana.'))
        refs=' '.join(src+'#L'+part.replace('-','-L') for part in loc.split())
        out.writerow([*row.values(),'Povezan sadržaj' if loc else 'Izvan opsega',note,refs])
