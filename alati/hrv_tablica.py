"""Ispravak za H31 nakon povijesnog izvoza #22, s uputama #39 ili bez njih."""
import argparse
import json
from pathlib import Path


def correct(raw):
    chapter = json.loads(raw)['h31']
    task, = [t for t in chapter['tasks'] if t['id'] == 'HRV-D13-019']
    source = chapter['texts'][task['text']]
    article, table = source.split('\n\nTablica T\n')
    rows = table.split('\n', 1)[1]
    assert len(rows.splitlines()) == 3 and article.endswith('\n' + rows)
    corrected = article.removesuffix('\n' + rows) + '\n\nTablica T\n' + table
    assert corrected.count(rows) == 1
    before, after = [json.dumps(s, ensure_ascii=False) for s in (source, corrected)]
    assert raw.count(before) == 1
    return raw.replace(before, after)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('izlaz', type=Path)
    parser.add_argument('--provjeri', action='store_true')
    parser.add_argument('--upute', action='store_true', help='Uključi dopune iz PR-a 39')
    args = parser.parse_args()
    if args.upute:
        from hrv_upute import generate
        raw = generate()
    else:
        from hrv_kurikulum import extend
        raw = extend()[0]
    output = correct(raw)
    if args.provjeri:
        assert args.izlaz.read_text() == output
    else:
        args.izlaz.write_text(output)
