"""Pretvori ručne bilješke o PR-u 11 u provjerljive poveznice. Argument je repozitorij skripti."""
from pathlib import Path
import csv
import json
import re
import subprocess
import sys

repo = Path(sys.argv[1]).resolve()
sha = '908c2435b4868791c96b421a6c6dcdb32f12d645'
base = Path('app/skripte/data/psi')
out = Path(__file__).resolve().parents[1] / 'analiza/PSI'
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip() == sha
subprocess.run(['git', 'diff', '--exit-code', sha, '--', base], cwd=repo, check=True)
js = """import {psychologyModules as ms} from './modules.js'
import {PSI_ISHODI} from './katalog.js'
console.log(JSON.stringify([Object.keys(PSI_ISHODI),ms.flatMap(m=>m._chapters)]))"""
tags, chapters = json.loads(subprocess.check_output(
    ['node', '--input-type=module', '-e', js], cwd=repo/base))
with (out/'Katalog.csv').open(encoding='utf-8-sig') as f:
    catalog = list(csv.DictReader(f))
assert tags == [a+str(i+1) for a,n in [('A',7),('B',28),('C',19)] for i in range(n)]
assert len(catalog) == 54 and len(chapters) == 28
by_tag = dict(zip(tags, catalog))
sources = {p.relative_to(repo):p.read_text().splitlines() for p in (repo/base/'modules').glob('*.js')}
rows = []
for line in (out/'Pregled-PR11.txt').read_text().splitlines():
    tag, loc, refs, note = line.split(' ', 3)
    number, section = map(int, loc.split('.'))
    c = chapters[number-1]
    assert tag in c['katalog'], (tag, number)
    (path, start), = [(p,i) for p,lines in sources.items() for i,s in enumerate(lines)
                      if "slug: '"+c['slug']+"'" in s]
    lines = sources[path]
    def anchor(name, index=1):
        nums = [i+1 for i in range(start,len(lines)) if re.match(r'^\s*'+name+':',lines[i])]
        n = nums[index-1]
        assert not any('slug:' in s for s in lines[start+1:n])
        return f'https://github.com/Maturiraj/skripte/blob/{sha}/{path}#L{n}'
    theory = anchor('heading', section) if section else anchor('mustKnow')
    for ref in refs.split(','):
        task = ref.startswith('T')
        i = int(ref[1:])
        item = c['tasks' if task else 'quiz'][i-1]
        assert item['q'] and item['steps' if task else 'exp']
        offset = 0 if task else len(c['tasks'])
        rows.append([by_tag[tag]['ID'], tag, by_tag[tag]['Plan'], c['title'], theory,
                     ref, anchor('q',offset+i), anchor('steps' if task else 'exp', i), note])
assert {r[1] for r in rows} == set(tags)
with (out/'Lekcije-PR11.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w = csv.writer(f)
    w.writerow(['ID','Oznaka','Plan','Poglavlje PR11','Lekcija','Vježba','Primjer u zadatku','Postupak ili objašnjenje','Zapažanje za reviziju'])
    w.writerows(rows)
print(len(rows), 'veza za 54 zahtjeva')
