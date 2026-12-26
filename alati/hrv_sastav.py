"""Sastavi promijenjene datoteke Hrvatskog ili provjeri njihov sadržaj u testnoj kopiji."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory

from hrv_sastavi_vjezbe import merged, path as exercises

BASE='f4535a4'
REVISIONS={
    32:'417ad69',33:'7409a3e',34:'6ed22a2',36:'a935140',37:'dab3138',38:'c67185d',
    39:'63ae43f',40:'a411602',41:'880d4aa',42:'670c8a4',43:'82b9c07',44:'bf60944',
    45:'4631ad9',46:'098d7a5',47:'10901d4',48:'5327cae',49:'09c8fe7',50:'bccc91c',
    51:'a58f80b',52:'fc9647c',53:'f0f9bed',54:'225ed81',
}

def assemble(repo):
    def git(*args):
        return sp.check_output(['git','-C',repo,*args])
    changes=defaultdict(list)
    for rev in REVISIONS.values():
        for file in git('diff','--name-only',BASE,rev).decode().splitlines():
            assert file.startswith(('app/skripte/','__tests__/skripte/')) and '..' not in Path(file).parts
            changes[file].append(rev)
    with TemporaryDirectory() as tmp:
        files=[Path(tmp)/v for v in ['current','base','new']]
        for file,revs in changes.items():
            if file==exercises:
                assert set(revs)=={'63ae43f','a411602','880d4aa','82b9c07'}
                yield file,(json.dumps(merged(repo),ensure_ascii=False,indent=2)+'\n').encode()
                continue
            data=git('show',revs[0]+':'+file)
            for rev in revs[1:]:
                base=git('show',BASE+':'+file)
                update=git('show',rev+':'+file)
                for f,b in zip(files,[data,base,update]):
                    f.write_bytes(b)
                result=sp.run(['git','merge-file','-p',*files],stdout=sp.PIPE)
                if result.returncode:
                    raise ValueError(f'Sukob u {file} uz {rev}')
                data=result.stdout
            yield file,data

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('repo',type=Path)
    p.add_argument('target',type=Path)
    p.add_argument('--provjeri',action='store_true')
    args=p.parse_args()
    outputs=dict(assemble(args.repo))
    if args.provjeri:
        diff=[f for f,b in outputs.items() if not (args.target/f).is_file() or (args.target/f).read_bytes()!=b]
        if diff:raise SystemExit('\n'.join(diff))
    else:
        args.target.mkdir(parents=True,exist_ok=False)
        for f,b in outputs.items():
            (args.target/f).parent.mkdir(parents=True,exist_ok=True)
            (args.target/f).write_bytes(b)
    print(len(REVISIONS),'prijedloga,',len(outputs),'datoteka')
