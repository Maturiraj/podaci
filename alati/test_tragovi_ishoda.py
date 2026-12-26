"""python3 -m unittest discover -s alati -p "test_tragovi*"  (izmišljeni primjeri)"""

import subprocess
import tempfile
import unittest
from pathlib import Path

from tragovi_ishoda import tragovi

KAT = [{"ID": "X-1", "Zahtjev": "opisati isparavanje vode", "Plan": "P01"}]
SKRIPTA = """export default {
  uvod: 'Isparavanje vode je prijelaz u paru.',
  a: 1,
  b: 2,
  c: 3,
  d: 4,
  kviz: [
    { q: 'Gdje nastaje kamen?' },
  ],
}
"""


def repo(mapa, datoteka):
    def git(*a):
        subprocess.run(["git", "-C", mapa, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], check=True, capture_output=True)

    git("init", "-q")
    put = Path(mapa, "app/skripte/data", datoteka)
    put.parent.mkdir(parents=True)
    put.write_text(SKRIPTA, encoding="utf-8")
    git("add", ".")
    git("commit", "-qm", "t")


class Test(unittest.TestCase):
    def test_gradivo_da_pitanje_ne(self):
        with tempfile.TemporaryDirectory() as d:
            repo(d, "sociologija/x.js")
            (_, t), = tragovi("SOC", "HEAD", d, KAT)
            self.assertEqual(t["gradivo"][0], 1.0)
            self.assertLess(t["pitanje"][0], 1.0)
            self.assertEqual(t["primjer"][0], 0.0)

    def test_nema_skripte(self):
        with tempfile.TemporaryDirectory() as d:
            repo(d, "sociologija/x.js")
            self.assertIsNone(tragovi("FIZ", "HEAD", d, KAT))


if __name__ == "__main__":
    unittest.main()
