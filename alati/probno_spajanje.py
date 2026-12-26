#!/usr/bin/env python3
"""Probno spaja otvorene PR-ove modula u privremenoj kopiji i pokreće testove aplikacije.

  python3 alati/probno_spajanje.py skripte ispiti
  python3 alati/probno_spajanje.py skripte=69,70,10 server= --bez-testova

`modul` uzima sve otvorene PR-ove, `modul=1,2` samo navedene tim redom, `modul=` samo svježi main.
Ništa ne šalje na GitHub. Repozitoriji moraju biti klonirani jedan pokraj drugoga.
Ispis je sažetak; cijeli zapis je u datoteci navedenoj na kraju.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KORIJEN = Path(__file__).resolve().parents[2]
PLAN = 'plan/v1-integracija'


def git(mapa, *a, uvjet=True):
    r = subprocess.run(['git', '-C', str(mapa), *a], capture_output=True, text=True)
    if uvjet and r.returncode:
        raise RuntimeError(f"git {' '.join(a)}: {r.stderr.strip()[-300:]}")
    return r


def redoslijed(provi):
    """PR koji stoji na grani drugog PR-a dolazi nakon njega."""
    po_grani = {p['grana']: p for p in provi}
    red, vidjeno = [], set()

    def dodaj(p):
        if p['broj'] in vidjeno:
            return
        vidjeno.add(p['broj'])
        if p['baza'] in po_grani:
            dodaj(po_grani[p['baza']])
        red.append(p)

    for p in sorted(provi, key=lambda p: p['broj']):
        dodaj(p)
    return red


def otvoreni(modul):
    upit = f'repos/Maturiraj/{modul}/pulls?state=open&per_page=100'
    r = subprocess.run(['gh', 'api', upit], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f'{modul}: {r.stderr.strip()[-300:]}')
    return [{'broj': p['number'], 'grana': p['head']['ref'], 'baza': p['base']['ref'], 'sha': p['head']['sha']}
            for p in json.loads(r.stdout)]


def spoji(modul, brojevi, cilj):
    repo = KORIJEN / modul
    provi = otvoreni(modul) if brojevi != [] else []
    if brojevi:
        po_broju = {p['broj']: p for p in provi}
        nema = [b for b in brojevi if b not in po_broju]
        if nema:
            raise RuntimeError(f'{modul}: nisu otvoreni {nema}')
        provi = [po_broju[b] for b in brojevi]
    else:
        provi = redoslijed(provi)
    git(repo, 'fetch', '-q', 'origin', 'main', *[f"refs/pull/{p['broj']}/head" for p in provi])
    git(repo, 'worktree', 'add', '-q', '--detach', str(cilj), 'origin/main')
    ok, sukobi = [], []
    for p in provi:
        r = git(cilj, '-c', 'user.name=proba', '-c', 'user.email=proba@localhost',
                'merge', '-q', '--no-edit', p['sha'], uvjet=False)
        if r.returncode == 0:
            ok.append(p['broj'])
            continue
        datoteke = git(cilj, 'diff', '--name-only', '--diff-filter=U').stdout.split()
        git(cilj, 'merge', '--abort', uvjet=False)
        sukobi.append((p['broj'], datoteke or [r.stderr.strip()[-120:]]))
    return ok, sukobi


def testiraj(kopije, privremeno, zapis):
    app = KORIJEN / 'app'
    git(app, 'fetch', '-q', 'origin', PLAN)
    rad = privremeno / 'app'
    git(app, 'worktree', 'add', '-q', '--detach', str(rad), f'origin/{PLAN}')
    kopije['app'] = rad
    if not (app / 'node_modules').exists():
        raise RuntimeError(f'Prvo pokreni npm ci u {app}')
    (rad / 'node_modules').symlink_to(app / 'node_modules')
    moduli = [x for m, k in kopije.items() if m != 'app' for x in ('--modul', f'{m}={k}')]
    ishod = []
    for naziv, naredba in [
        ('sastav', ['node', 'scripts/integration/sastavi.mjs', '--prepisi', *moduli]),
        ('testovi', ['node', 'scripts/integration/provjera.mjs']),
        ('ispitni ključevi', ['node', 'scripts/security/exam-secret-scan.mjs']),
    ]:
        r = subprocess.run(naredba, cwd=rad, capture_output=True, text=True)
        izlaz = re.sub(r'\x1b\[[0-9;]*m', '', r.stdout + r.stderr)
        zapis.write(f'\n===== {naziv} ({r.returncode})\n{izlaz}')
        ishod.append((naziv, r.returncode, izlaz))
        if naziv == 'sastav' and r.returncode:
            break
    return ishod


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('moduli', nargs='+')
    ap.add_argument('--bez-testova', action='store_true')
    a = ap.parse_args()
    privremeno = Path(tempfile.mkdtemp(prefix='probno-', dir=KORIJEN))
    put = Path(tempfile.gettempdir()) / f'{privremeno.name}.log'
    kopije, ispis, greska = {}, [], False
    try:
        with put.open('w', encoding='utf-8') as zapis:
            for m in a.moduli:
                modul, znak, popis = m.partition('=')
                brojevi = [int(b) for b in popis.split(',') if b] if znak else None
                kopije[modul] = privremeno / modul
                ok, sukobi = spoji(modul, brojevi, kopije[modul])
                ispis.append(f"{modul}: spojivo {len(ok)}, sukob {len(sukobi)}")
                greska |= bool(sukobi)
                zapis.write(f'{modul}: {ok} | {sukobi}\n')
                ispis += [f"  #{b}: {', '.join(d[:3])}{' …' if len(d) > 3 else ''}" for b, d in sukobi]
            if not a.bez_testova:
                for naziv, kod, izlaz in testiraj(kopije, privremeno, zapis):
                    greska |= kod != 0
                    sazetak = re.findall(r'^(?:Prošlo|Tests ).*$', izlaz, re.M)[-1:]
                    ispis.append(f"{naziv}: {'u redu' if kod == 0 else 'PAD'} {' '.join(sazetak)}".rstrip())
                    if kod:
                        ispis += [f'  {r.strip()[:160]}' for r in izlaz.splitlines()
                                  if re.search(r'FAIL|PAD|Error:|^\s*[×✗]', r)][:8]
    except RuntimeError as e:
        greska = True
        ispis.append(f'STOP: {e}')
    finally:
        for modul, kopija in kopije.items():
            git(KORIJEN / modul, 'worktree', 'remove', '--force', str(kopija), uvjet=False)
        shutil.rmtree(privremeno, ignore_errors=True)
    print('\n'.join(ispis[:28] + ([f'… još {len(ispis) - 28}'] if len(ispis) > 28 else [])))
    print(f'Zapis: {put}')
    return 1 if greska else 0


if __name__ == '__main__':
    sys.exit(main())
