"""Ispiši strukturne dokaze iz ZIP-a i Git referenci bez izvršavanja sadržaja arhive."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile


TOKEN = re.compile(r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)|[{}\[\](),:]""", re.S)
REFERENCES = {
    'geo': 'origin/feat/geografija-skripta',
    'psi': 'origin/feat/psihologija-skripta',
}


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True)


def plain(html):
    return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', html)).split())


def fields(html, css_class):
    pattern = rf'<div[^>]*class="[^"]*\b{css_class}\b[^"]*"[^>]*>(.*?)</div>'
    return [plain(match) for match in re.findall(pattern, html, re.S)]


def array(source, name):
    """Pronađi zadani deklarativni niz i izbroji njegove elemente."""
    match = re.search(rf'\b{re.escape(name)}\s*[:=]\s*(\[)', source)
    if not match:
        return None, None
    depth = 1
    items = 0
    start = match.end()
    for token in TOKEN.finditer(source, start):
        value = token.group()
        if value in ('[', '{', '('):
            if depth == 1:
                items += 1
            depth += 1
        elif value in (']', '}', ')'):
            depth -= 1
            if depth == 0:
                return items, source[start:token.start()]
        elif depth == 1 and value[0] in ('"', "'", '`'):
            items += 1
    raise ValueError(f'Nezatvoren niz {name}')


def archive_inventory(path):
    result = {}
    with ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if not re.search(r'/(?:geografija|psihologija)/.*\.html$', name, re.I):
                continue
            raw = archive.read(name)
            html = raw.decode('utf-8')
            title = re.search(r'<title>(.*?)</title>', html, re.S)
            geo = '/geografija/' in name
            keys = ('DRILLS', 'ALL_Q', 'ALL_PAIRS', 'RID_ITEMS') if geo else (
                'EVO_STAGES', 'RESEARCHERS', 'FOUR_QUAD', 'QUIZ_DATA', 'DRILL_DATA', 'FLASH_DATA', 'FITB_DATA'
            )
            declarations = {key: array(html, key) for key in keys}
            result[Path(name).name] = {
                'title': plain(title[1]) if title else '',
                'sha256': sha256(raw).hexdigest(),
                'sections': fields(html, 'sec-badge') if geo else [],
                'figures': fields(html, 'av-title') if geo else [],
                'counts': {key: count for key, (count, _) in declarations.items()},
                'hashes': {
                    key: sha256(' '.join(body.split()).encode()).hexdigest()
                    for key, (_, body) in declarations.items() if body is not None
                },
            }
    return result


def git_inventory(repo):
    result = {}
    for subject, ref in REFERENCES.items():
        path = 'poglavlja' if subject == 'geo' else 'modules'
        files = git(repo, 'ls-tree', '-r', '--name-only', ref, f'app/skripte/data/{subject}/{path}/').splitlines()
        data = {}
        for file in files:
            text = git(repo, 'show', f'{ref}:{file}')
            key = 'naslov' if subject == 'geo' else 'title'
            titles = re.findall(rf"(?m)^  {key}: ['\"](.+?)['\"],", text)
            sections = re.findall(r'(?m)^    \["([^"]+)", \d+,', text) if subject == 'geo' else []
            data[file] = {'titles': titles, 'sections': sections}
        result[subject] = {'ref': ref, 'commit': git(repo, 'rev-parse', ref).strip(), 'files': data}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--repo', type=Path, default=Path('/workspace/skripte'))
    args = parser.parse_args()
    print(json.dumps({'archive': archive_inventory(args.archive), 'git': git_inventory(args.repo)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
