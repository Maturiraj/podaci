"""Obnovi obje tablice uz ponovno korištenje mjerenja za isti zvuk i ista vremena."""
import csv
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import eng_vremena as times
from eng_ponavljanje import align, samples


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def identity(row):
    return (row['ID'], row['Snimka SHA256'], row['Prvi prolaz s'], row['Ponavljanje s'])


def previous(positions, checks):
    cache = {}
    for row, check in zip(positions, checks, strict=True):
        assert (check['ID'],check['Prvi prolaz s'],check['Prijedlog ponavljanja s']) == (
            row['ID'], row['Prvi prolaz s'], row['Ponavljanje s'])
        assert check['Signal'] in ('Podudaranje','Provjeriti zvuk')
        assert identity(row) not in cache
        cache[identity(row)] = check
    return cache


def main():
    directory = times.directory
    old = read(directory/'Ponavljanja.csv')
    cache = previous(read(directory/'Vremena.csv'), old)
    fields = list(old[0])
    result = []
    reused = 0
    with TemporaryDirectory(dir=directory) as tmp:
        folder = Path(tmp)
        times.write_times(times.build(), folder/'Vremena.csv')
        positions = read(folder/'Vremena.csv')
        for row in positions:
            key = identity(row)
            if key in cache:
                result.append(cache[key])
                reused += 1
                continue
            ident, sha, t, u = key
            start, repeat = int(t), int(u)
            pos, value = align(samples(sha),start,repeat)
            ok = pos is not None and value>=0.65 and abs(pos-repeat)<=4
            values = [ident,t,u,round(pos,3) if pos is not None else '',round(value,4),
                      'Podudaranje' if ok else 'Provjeriti zvuk']
            result.append(dict(zip(fields,values,strict=True)))
        previous(positions,result)
        with (folder/'Ponavljanja.csv').open('w',encoding='utf-8-sig',newline='') as f:
            writer = csv.DictWriter(f,fields)
            writer.writeheader()
            writer.writerows(result)
        for name in ('Vremena.csv','Ponavljanja.csv'):
            (folder/name).replace(directory/name)
    print('Zadržano',reused,'izmjereno',len(result)-reused,Counter(r['Signal'] for r in result))


if __name__=='__main__':
    main()
