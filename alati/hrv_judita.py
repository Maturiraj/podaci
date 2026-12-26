"""Uspoređuje slovni slijed ulomaka u H12 sa stranicama izdanja e-Lektire."""
import argparse
import json
import re
import subprocess
from pathlib import Path


def letters(text):
    return re.sub('[^a-zčćžšđ]', '', text.lower())


def verify(module, pdf):
    pages = subprocess.check_output(['pdftotext', '-layout', str(pdf), '-']).decode().split('\f')
    path = module / 'app/skripte/data/hrv-components/poglavlje12.jsx'
    raw = path.read_text().split('const CIT_DATA2 = [', 1)[1].split('\n];', 1)[0]
    rows = json.loads('[' + raw.rstrip().removesuffix(',') + ']')
    if len(rows) != 40 or len({r['text'] for r in rows}) != 40:
        raise ValueError('Očekuje se 40 različitih ulomaka.')
    for i, row in enumerate(rows, 1):
        p = int(re.search(r'str\. (\d+)', row['meta'])[1])
        seq = letters(row['text'])
        if not seq or p < 1 or p > len(pages) or seq not in letters(pages[p-1]):
            raise ValueError(f'Provjeriti ulomak {i}, str. {p}')
    print(f'{len(rows)} različitih ulomaka pronađeno na navedenim stranicama.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('module', type=Path)
    parser.add_argument('pdf', type=Path)
    args = parser.parse_args()
    verify(args.module, args.pdf)
