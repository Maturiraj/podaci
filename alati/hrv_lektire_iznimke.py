"""Drugi pregled granica izbora djela, bez promjene povijesnog bodovanja."""
import csv
from collections import Counter
from napredak import rows, root

# Ručna odluka po broju zadatka nakon pregleda zahtjeva i ranijeg obrazloženja.
groups = [
    ('H13', 'Druga književna vrsta i djelo', 'Usporediti plač i pastoralu. Poznavanje Suza sina razmetnoga ne uvjetuje razumijevanje Dubravke.', '2016-IIA-43'),
    ('H15', 'Urednički rad', 'Podatak o književnoj periodici dati u bilješci o autoru. Za Prijana Lovru izdvojiti raspravu o domaćim književnim temama.', '2011-IA-43 2015-IIB-49'),
    ('H15', 'Programski članak', 'Povezati raspravu u okviru pripovijetke s programskim tekstom samo kao proširenje. Ne tražiti identifikaciju članka iz samog okvira.', '2016-IA-47 2018-IIA-47'),
    ('H15', 'Povijesni roman', 'Razlikovati prepoznavanje likova i prizora drugih romana od razumijevanja položaja Lovre. Imenovanje Šenoe zajedničko je samo na razini autora.', '2011-zimskiB-30 2014-IA-47.3 2014-IA-47.5 2014-IB-43 2015-IIB-20 2016-IB-43 2016-IIB-44 2019-IIA-48'),
    ('H15', 'Povjestice', 'Poučiti razlici pripovijedanja u stihu i prozi. Za određivanje vrste ponuditi novi ulomak s dokazima.', '2018-IA-45'),
    ('H16', 'Dramski ciklus', 'Razdvojiti odnose likova u drami od popisa ostalih naslova ciklusa. Za usporedbu s drugom dramom priložiti kontekst.', '2010-IA-43.5 2011-IIA-60 2011-IIB-58 2011-zimskiB-55 2013-IB-35 2013-IIA-45 2016-IA-35'),
    ('H16', 'Roman', 'Za provjeru književnopovijesnih obilježja romana dati ulomak. Poznavanje romana nije dokaz razumijevanja dramskog sukoba.', '2010-IIB-67.1 2011-IB-48 2011-IB-49 2011-IB-50 2017-IIA-54 2017-IIB-54'),
    ('H16', 'Usporedba romana i drame', 'Motiv povratka potkrijepiti zasebno za svakoga protagonista. Za usporedbu dati oba polazišta.', '2011-zimskiB-53 2013-IIB-25 2014-IA-38'),
    ('H16', 'Ustanova', 'Kulturnopovijesni podatak odvojiti od obilježja drame i njezine izvedbe.', '2011-IB-56'),
    ('H16', 'Ratna novela', 'Za proširenje razlikovati način prikaza ranjenika u noveli od scenskog prikaza obitelji u drami.', '2016-IIA-15 2021-IA-52'),
    ('H16', 'Kajkavska poezija', 'Za vježbu jezične analize ponuditi pjesnički ulomak. Nije dovoljan dijalog iz drame.', '2021-IB-52'),
]


def generate():
    partial = {}
    for chapter, label, action, ids in groups:
        for ident in ids.split():
            assert ident not in partial
            partial[ident] = (chapter, label, action)
    records = []
    summary = Counter()
    active = {r['ID']:r for r in rows('rokovi-obradeni/HRV/Aktivne-veze.csv')}
    for r in rows('rokovi-obradeni/HRV/Provjerene-veze.csv'):
        ident, chapter, decision = r['ID'], r['Plan'], r['Odluka']
        if chapter not in ('H12','H13','H14','H15','H16'):
            continue
        a = active[ident]
        assert a['Poglavlje pitanja']==chapter and a['Ishod']==r['Ishod']
        if decision in ('Potvrđeno','Ispravak'):
            summary[chapter, 'Puna veza'] += 1
            continue
        if decision == 'Povijesna razlika · djelomično':
            expected, label, action = partial.pop(ident)
            assert chapter == expected
        elif decision == 'Otvoreno · nepotvrđen ključ':
            assert ident.startswith('2010-zimski')
            label, action = 'Zimski rok bez ključa', 'Zadržati analizu čitanja bez automatskoga bodovanja. Ne preuzimati ključ drugoga roka.'
        else:
            assert decision == 'Odluka NCVVO-a · bod svima' and ident=='2012-IA-39'
            label, action = 'Više čitanja', 'Tražiti argument za tumačenje motiva saga. Za izvorni rok poštovati odluku o bodu svima.'
        summary[chapter,decision] += 1
        records.append([ident, chapter, r['Ishod'], decision, label, action, r['Od stranice'], r['Do stranice'], r['NCVVO']])
    assert not partial and len(records)==48
    with (root/'analiza/HRV/revizija/Iznimke-H12-H16.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['ID','Plan','Ishod','Ranija prosudba','Razlog izdvajanja','Primjena u nastavi','PDF od','PDF do','Izvor'])
        out.writerows(records)
    print(summary, sum(summary.values()))


if __name__ == '__main__':
    generate()
