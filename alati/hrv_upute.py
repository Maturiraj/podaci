"""Dodaj upute izvornim vježbama bez promjene povijesnog izvoza PR-a 22."""
import argparse
import json
from pathlib import Path
from hrv_kurikulum import extend, HR


def generate():
    data = json.loads(extend()[0])
    rows = (HR / 'upute-primjena.txt').read_text().splitlines()
    hints = {}
    for line in rows:
        code, hint = line.split('|')
        if code in hints or len(hint.strip()) < 60 or hint in hints.values():
            raise ValueError(code)
        hints[code] = hint
    tasks = {t['id']: t for ch in data.values() for t in ch['tasks']}
    expected = {key for key, t in tasks.items() if not t.get('hint')}
    if len(expected) != 53 or set(hints) != expected:
        raise ValueError(sorted(set(hints) ^ expected))
    for code, hint in hints.items():
        tasks[code]['hint'] = hint
    tasks['H31-B3']['q'] = 'Razvrstaj tvrdnje „Prosječan broj ulazaka u autobus koji polazi u 15 sati pao je za deset” i „Čekanje je nepravedno”.'
    tasks['H32-B6']['q'] = 'Usporedi ključ u ulomku Rezervni ključ s povratnom kartom u ulomku Na peronu. Potkrijepi usporedbu jednim postupkom iz svakoga teksta.'
    for line in (HR / 'dorade-primjena.txt').read_text().splitlines():
        code, answer = line.split('|')
        if code not in expected or not answer.strip():
            raise ValueError(code)
        expected.remove(code)
        tasks[code]['a'] = answer
    return json.dumps(data, ensure_ascii=False, indent=2) + '\n'


def verify_delta(output):
    original = json.loads(extend()[0])
    updated = json.loads(output)
    counts = {'q': 0, 'a': 0, 'hint': 0}
    assert list(original) == list(updated)
    for slug, ch in original.items():
        new = updated[slug]
        assert original[slug]['texts'] == new['texts']
        assert original[slug]['intro'] == new['intro']
        for before, after in zip(ch['tasks'], new['tasks'], strict=True):
            assert before['id'] == after['id'] and after['hint'].strip()
            if before.get('hint'):
                assert before == after
            for key in before.keys() | after.keys():
                if before.get(key) != after.get(key):
                    counts[key] += 1
    assert counts == {'q': 2, 'a': 9, 'hint': 53}, counts
    print(counts)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('izlaz', type=Path)
    cli.add_argument('--provjeri', action='store_true')
    args = cli.parse_args()
    output = generate()
    verify_delta(output)
    if args.provjeri:
        if output != args.izlaz.read_text():
            raise SystemExit('Sadržaj vježbi ne odgovara izvozu.')
    else:
        args.izlaz.write_text(output)
