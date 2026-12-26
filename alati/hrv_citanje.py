"""Kratki navodi djela iz javne domene. Brojevi označuju fizičke stranice PDF-a."""
CAMAO = 'A. G. Matoš, Camao · Kamenski promatra portret. „[...] mrke, nespokojne oči uperio je sa slike na njega kao ždrijela pune dvocijevke.”'
KIP = 'A. G. Matoš, Kip domovine leta 188* · Pepica odbija pobjeći pred vojskom. „Nedem, Joškec, nedem! Kaj mi moreju ovi grintavci? Ja nis’ niš kriva!” U završnici pripovjedač kaže „I nju i njega zakopaše krišom – krišom, dragi čitaoče, krišom…”'
CVIJET = 'A. G. Matoš, Cvijet sa raskršća · Prepričan prizor. Izabela želi ostati sa Solusom. Putnik je privučen djevojkom, no odlučuje nastaviti put sam.'
OPOMENA = """A. B. Šimić, Opomena · početak i završetak

Čovječe pazi
da ne ideš malen
ispod zvijezda!
[…]
Na svom koncu
mjesto u prah
pređi sav u zvijezde!"""
ZAPUSTENA = """A. B. Šimić, Zapuštena · ulomak

I dok žena stojeći po strani
Čeka
vučje lice jelo proguta
i ode"""
IZVORI = [
    ('2015-IA',False,8,CAMAO),
    ('2012-IB',False,10,KIP),
    ('2011-zimskiB',True,6,OPOMENA),
    ('2022-IA',False,4,ZAPUSTENA),
]
M = '\n\n'.join([CAMAO,CVIJET,KIP])
S = OPOMENA+'\n\n'+ZAPUSTENA
VJEZBE = {
    'HRV-D15-006': (M,
        'Što u opisu portreta otkriva doživljaj opasnosti u Kamenskoga? Usporedi ga s Pepičinim odnosom prema prijetnji.',
        'Oči su uspoređene s cijevima napunjene puške. Kamenski nepomičan portret doživljava kao oružje upereno u sebe. Pepici prijeti stvarna vojska, ali ona se poziva na svoju nedužnost. U prvome prizoru strah oživljava sliku, a u drugome povjerenje u pravednost potiskuje strah.'),
    'HRV-D21-006': (M,
        'Kako Matoš gradi napetost između želje za bliskošću i opasnosti ili gubitka? Oblikuj tezu i dva argumenta za Camao i Cvijet sa raskršća.',
        'Teza može glasiti da oba susreta nose nagovještaj prekida, ali se zapreka pojavljuje na različitim mjestima. U Camau pogled naslikanoga muža prodire u intimni prostor. Usporedba s oružjem najavljuje nasilje. U Cvijetu sa raskršća zapreka je Solusova odluka. Njegov odlazak pokazuje koliko mu je vlastita sloboda važna čak i kada mu se nudi bliskost.'),
    'HRV-D22-004': (M,
        'Sastavi nacrt eseja o tome kako završetci triju novela mijenjaju smisao ranijih prizora. Poveži barem dva prizora u istom argumentu.',
        'Teza. Završetak čitatelju otkriva što su likovi podcijenili i što su spremni izgubiti. Prvi argument. U Camau nasilni rasplet daje težinu slici oružja, a u Kipu domovine leta 188* tajni pokop pobija Pepičino uvjerenje da će je nedužnost zaštititi. Ponavljanje riječi „krišom” i obraćanje čitatelju iznose u javnost upravo ono što se pokušalo skriti. Drugi argument. Solus sam bira odlazak. Zato se raskršće naknadno može čitati kao mjesto izbora između prisnosti i slobode. Zaključak neka poveže različit stupanj slobode likova s posljedicama njihovih odluka.'),
    'HRV-D15-011': (ZAPUSTENA,
        'Prepiši ulomak kao jednu rečenicu. Što se mijenja kad glagol „Čeka” prestane biti zaseban stih?',
        'U prozi pogled odmah prelazi s čekanja na jelo. U pjesmi zaseban redak zadržava čitatelja uz ženinu radnju. Glagoli „proguta” i „ode” zatim u dva kratka koraka dovršavaju dolazak drugoga lika. Razlika u trajanju naglašava neravnopravnost susreta.'),
    'HRV-D21-011': (S,
        'Kako prijelomi stihova usmjeravaju pozornost na ljudski život? Oblikuj tezu i pokaži učinak jednoga prijeloma iz svake pjesme.',
        'Šimić izdvajanjem riječi daje težinu onome što bi u običnome govoru moglo proći nezapaženo. U Opomeni stanka nakon „malen” odgađa otkrivanje mjerila čovjekove malenosti. Tek sljedeći stih otvara prostor zvijezda. U Zapuštenoj se čekanje izdvaja u cijeli stih pa se čitatelj mora zadržati na onome što drugi lik jedva primjećuje.'),
    'HRV-D22-006': (S,
        'Sastavi nacrt eseja o tome može li čovjek izići iz svoje skučenosti u Opomeni i Zapuštenoj. Poveži govor, pjesničku sliku i oblik stiha.',
        'Teza. Opomena poziva svakoga čovjeka da nadiđe vlastitu malenost, dok Zapuštena prikazuje ženu kojoj svakodnevica sužava mogućnost promjene. U prvome argumentu poveži izravno obraćanje i imperative s prijelazom od položaja ispod zvijezda do mogućega prelaska u zvijezde. U drugome suprotstavi ženin izdvojeni stih o čekanju i sliku vučjega lica koje hranu brzo guta. U zaključku objasni razliku između poziva na promjenu i prikaza rutine.'),
}

def provjeri():
    import fitz
    import re
    from hashlib import sha256
    from napredak import rows,root
    def norm(text):
        return ' '.join(text.split())
    books={(r['Ispit'],r['Tip']=='Esej'):r for r in rows('analiza/HRV/Pitanja.csv')}
    for edition,essay,page,passage in IZVORI:
        book=books[edition,essay]
        digest=book['SHA256']
        path=root.parent/'izvori-skripti'/'objekti'/digest[:2]/digest
        assert sha256(path.read_bytes()).hexdigest()==digest
        with fitz.open(path) as pdf:
            source=norm(pdf[page-1].get_text())
        quotes=re.findall('„(.*?)”',passage) or passage.split('\n\n')[1].split('[…]')
        for quote in quotes:
            assert norm(quote.removeprefix('[...]')) in source,edition
        print(edition,book['Datoteka'],page)

if __name__=='__main__':
    provjeri()
