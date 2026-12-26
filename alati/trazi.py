import requests, bs4, json, time, concurrent.futures as cf, re, csv, os, sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parents[1])
Path("provjera").mkdir(exist_ok=True)
cache = Path(os.environ.get("CACHE", "/tmp/matura-2027-web"))
cache.mkdir(exist_ok=True)
names = {
    x["id"].split("-")[0]: x["name"].split(" · ")[0]
    for x in json.load(open("podaci/plan.json"))
    if x["id"].split("-")[0] not in ["HRV", "MAT", "ENG", "FIZ", "KEM"]
}


def search(item):
    k, q = item
    import hashlib

    f = cache / hashlib.sha256(q.encode()).hexdigest()
    if not f.exists():
        try:
            r = requests.get(
                "https://search.brave.com/search", params={"q": q}, timeout=20
            )
            r.raise_for_status()
            f.write_bytes(r.content)
        except Exception as e:
            print(k, str(e)[:45], flush=True)
            raise
        time.sleep(45)
    s = bs4.BeautifulSoup(f.read_bytes(), "html.parser")
    rows = []
    for a in s.select('.snippet[data-type="web"]'):
        title = a.select_one(".title")
        url = a.select_one("cite")
        if not url or not title:
            continue
        url = re.sub(r"\s*›\s*", "/", url.get_text(strip=True)).replace(" ", "")
        if url.startswith(("http://", "https://")):
            rows.append([k, q, title.get_text(" ", strip=True), url])
    print(k, len(rows), flush=True)
    return rows


if __name__ == "__main__":
    queries = [(k, "skripta " + n.lower() + " matura") for k, n in names.items()]
    extra = Path("provjera/upiti.txt")
    if extra.exists():
        queries += [l.split("|", 1) for l in extra.read_text().splitlines() if l]
    with cf.ThreadPoolExecutor(1) as ex, open(
        cache / "Pretraga.csv", "w", encoding="utf-8-sig"
    ) as f:
        w = csv.writer(f)
        w.writerow(
            ["Predmet", "Upit", "Naslov rezultata", "Prikazana adresa za provjeru"]
        )
        for item in queries:
            try:
                rows = search(item)
            except requests.RequestException:
                break
            w.writerows(rows)
            f.flush()
