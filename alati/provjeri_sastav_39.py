"""Provjeri lokalni indeks skripti za zajednički pokus na app 8872ca3."""
import subprocess
import sys
from collections import Counter, defaultdict

base = 'f4535a4'
heads = {27:'1e45c91', 32:'417ad69', 33:'7409a3e', 34:'6ed22a2',
         35:'2daa9a2', 36:'a935140', 37:'dab3138', 38:'c67185d', 39:'63ae43f'}
tree = 'd2fd6c9d013db6285c86c8be75a068641df432a4'


def git(*args):
    return subprocess.check_output(['git', '-C', sys.argv[1], *args]).decode().strip()


def changes(revision, path):
    lines = git('diff', '--no-renames', '-U0', base, revision, '--', path).splitlines()
    return Counter(line for line in lines if line.startswith(('+', '-'))
                   and not line.startswith(('+++ ', '--- ')))


def main():
    owners = defaultdict(list)
    assert git('write-tree') == tree
    assert not git('diff', '--name-only')
    for pr, head in heads.items():
        assert git('merge-base', base, head) == git('rev-parse', base), pr
        for path in git('diff', '--no-renames', '--name-only', base, head).splitlines():
            owners[path].append(head)
    assert set(owners) == set(git('diff', '--no-renames', '--name-only', '--cached', base).splitlines())
    for path, refs in owners.items():
        if len(refs) == 1:
            assert not git('diff', '--cached', '--name-only', refs[0], '--', path), path
        else:
            expected = sum((changes(ref, path) for ref in refs), Counter())
            actual = changes('--cached', path)
            assert actual == expected, (path, expected-actual, actual-expected)
            print(path, refs)
    print(tree, len(owners), 'datoteka')


if __name__ == '__main__':
    main()
