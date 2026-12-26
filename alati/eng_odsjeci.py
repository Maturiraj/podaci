"""Tri neovisna četverosekundna prozora za dijagnostiku slabih korelacija."""
import csv
from eng_dopuni import read, previous
from eng_ponavljanje import align, samples, directory


def diagnose():
    times = read(directory/'Vremena.csv')
    checks = read(directory/'Ponavljanja.csv')
    previous(times, checks)
    for row, check in zip(times, checks, strict=True):
        if check['Signal'] != 'Provjeriti zvuk':
            continue
        x = samples(row['Snimka SHA256'])
        t, u = int(row['Prvi prolaz s']), int(row['Ponavljanje s'])
        pos, corr = align(x, t, u)
        assert abs(float(check['Korelacija'])-corr) < 0.0001
        for offset in (0, 4, 8):
            if t+offset+4 > u:
                break
            match, value = align(x, t+offset, u+offset, window=4)
            delta = round(match-u-offset, 4) if match is not None else ''
            yield [row['ID'],check['Korelacija'],t+offset,u+offset,delta,round(value,4)]


if __name__ == '__main__':
    data = list(diagnose())
    with (directory/'Odsjecci.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['ID','Izvorna korelacija','Od s','Očekivano ponavljanje s','Odstupanje s','Korelacija 4 s'])
        writer.writerows(data)
    print('Odsječaka',len(data))
