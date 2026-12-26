"""Prijedlozi za recenzenta, nikad automatska potvrda pokrića."""

import csv, json, os, re, hashlib, requests
from pathlib import Path
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

os.chdir(Path(__file__).resolve().parents[1])
folder = Path(os.environ.get("MODEL_DIR", Path.home() / ".cache/matura-model"))
folder.mkdir(exist_ok=True, parents=True)
base = "https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/resolve/main/"
for name, sha in [
    (
        "tokenizer.json",
        "2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8",
    ),
    (
        "onnx/model.onnx",
        "10f7a088420252b26caf819236ca2c9d2987afd0fc06fec7553b542a5655a05a",
    ),
]:
    path = folder / Path(name).name
    if not path.exists():
        with requests.get(base + name, stream=True, timeout=120) as r:
            r.raise_for_status()
            with path.open("wb") as out:
                for block in r.iter_content(1048576):
                    out.write(block)
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(name)
tok = Tokenizer.from_file(str(folder / "tokenizer.json"))
tok.enable_truncation(max_length=128)
tok.enable_padding(pad_id=1, pad_token="<pad>")
options = ort.SessionOptions()
options.intra_op_num_threads = 4
session = ort.InferenceSession(
    str(folder / "model.onnx"), options, providers=["CPUExecutionProvider"]
)


def vectors(texts):
    texts = sorted(set(texts), key=lambda x: (len(x), x))
    result = {}
    for start in range(0, len(texts), 24):
        batch = texts[start : start + 24]
        enc = tok.encode_batch(batch)
        x, m, z = [
            np.array([getattr(e, key) for e in enc], dtype=np.int64)
            for key in ("ids", "attention_mask", "type_ids")
        ]
        a = session.run(None, dict(input_ids=x, attention_mask=m, token_type_ids=z))[0]
        v = (a * m[:, :, None]).sum(axis=1)
        result.update(zip(batch, v / np.linalg.norm(v, axis=1, keepdims=True)))
    return result


plans = {p["id"]: p["a"] for p in json.load(open("podaci/plan.json"))}
rows = list(csv.reader(open("provjera/Jedinice.csv", encoding="utf-8-sig")))[1:]


def query(r):
    return (
        re.sub(r"\([^()]*SŠ[^()]*\)|^\d[\d.]+ |^(Pristupnik|Učenik) ", "", r[6]).strip()
        or r[6]
    )


def label(c):
    return c["g"].split("@")[0] + " · " + c["t"]


v = vectors([query(r) for r in rows] + [label(c) for a in plans.values() for c in a])
limits = {}
for line in Path("provjera/rasponi.txt").read_text().splitlines():
    k, *groups = line.split()
    limits[k] = {}
    for group in groups:
        start, boxes = group.split(":")
        allowed = []
        for box in boxes.split(","):
            edges = list(map(int, box.split("-")))
            allowed.extend(range(edges[0] - 1, edges[-1]))
        assert 0 <= min(allowed) <= max(allowed) < len(plans[k])
        limits[k][int(start)] = allowed
    assert min(limits[k]) == 1 and max(limits[k]) <= sum(r[0] == k for r in rows)

from collections import Counter

idx = Counter()
with open("provjera/Prijedlozi.csv", "w", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "ID",
            "Redni broj u planu",
            "Prijedlog 1",
            "Naslov 1",
            "Sličnost 1",
            "Prijedlog 2",
            "Naslov 2",
            "Sličnost 2",
        ]
    )
    for r in rows:
        k = r[0]
        idx[k] += 1
        a = plans[k]
        scope = limits[k][max(n for n in limits[k] if n <= idx[k])]
        scores = {i: float(v[query(r)] @ v[label(a[i])]) for i in scope}
        fields = [
            item
            for i in sorted(scores, key=lambda i: -scores[i])[:2]
            for item in (a[i]["i"], a[i]["t"], round(scores[i], 4))
        ]
        w.writerow([r[1], idx[k]] + fields + [""] * (6 - len(fields)))
