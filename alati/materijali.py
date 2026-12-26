import requests, bs4, os, csv, fitz, hashlib, concurrent.futures as cf, re, json
from pathlib import Path
from urllib.parse import urljoin, urlparse

os.chdir(Path(__file__).resolve().parents[1])
cache = Path(os.environ.get("CACHE", "/tmp/matura-2027-web"))
cache.mkdir(exist_ok=True)


def fetch(row):
    k, url = row
    f = cache / hashlib.sha256(url.encode()).hexdigest()
    try:
        if not f.exists():
            with requests.get(url, timeout=18, stream=True) as r:
                if r.status_code != 200:
                    return [k, url, str(r.status_code), "", "", "", ""]
                data = b""
                for chunk in r.iter_content(262144):
                    data += chunk
                    if len(data) > 42000000:
                        return [k, url, "preveliko", "", "", "", ""]
                f.write_bytes(data)
                f.with_suffix(".url").write_text(r.url)
        data = f.read_bytes()
        final = f.with_suffix(".url").read_text()
        if data[:5] == b"%PDF-":
            d = fitz.open(stream=data, filetype="pdf")
            pages = [" ".join(pg.get_text().split()) for pg in d]
            text = " ".join(pages)
            title = text[:100]
            typ = "PDF " + str(len(pages))
            f.with_suffix(".pages").write_text(json.dumps(pages, ensure_ascii=False))
        else:
            s = bs4.BeautifulSoup(data, "html.parser")
            title = " ".join(s.title.stripped_strings) if s.title else ""
            links = [
                [" ".join(a.stripped_strings)[:130], urljoin(final, a["href"])]
                for a in s.select("a[href]")
            ]
            f.with_suffix(".links").write_text(json.dumps(links, ensure_ascii=False))
            text = s.get_text(" ", strip=True)
            typ = (
                "HTML"
                if len(text) > 400
                and not re.search(
                    "captcha|404|not found|attention required|access denied|robot|just a moment|not a bot|blocked",
                    title,
                    re.I,
                )
                else "provjeriti"
            )
        f.with_suffix(".txt").write_text(text)
        return [
            k,
            url,
            typ,
            title[:135],
            final,
            len(text),
            hashlib.sha256(data).hexdigest(),
        ]
    except Exception as e:
        return [k, url, type(e).__name__, "", "", "", ""]


if __name__ == "__main__":
    a = [
        l.split("|", 1)
        for l in Path("provjera/izbor.txt").read_text().splitlines()
        if l
    ]
    with cf.ThreadPoolExecutor(7) as ex, open(
        "provjera/Dohvat.csv", "w", encoding="utf-8-sig"
    ) as f:
        w = csv.writer(f)
        w.writerow(
            [
                "Predmet",
                "URL",
                "Vrsta ili status",
                "Naslov",
                "Konačna adresa",
                "Znakovi",
                "SHA256",
            ]
        )
        for row in ex.map(fetch, a):
            w.writerow(row)
            f.flush()
