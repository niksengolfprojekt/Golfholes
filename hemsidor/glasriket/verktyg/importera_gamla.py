"""Hämtar ALLT innehåll från klubbens nuvarande WordPress-sajt (glasriketsgk.se) till textfiler.

Engångsverktyg (Eric 2026-12-11: "All info som finns på hemsidan idag måste finnas med").
Kräver bs4 + markdownify (finns i molnmiljön); själva bygget (bygg.py) behöver dem inte.

  python3 verktyg/importera_gamla.py            # sidor + nyheter + bilder/dokument
  python3 verktyg/importera_gamla.py --utan-filer

Resultat:
  innehall/sidor/<slug>.md      en fil per sida, med titel, gammal adress och menyplats överst
  innehall/nyheter/<datum>-<slug>.md
  tillgangar/arkiv/...          bilder och dokument från sajten (samma mappar som wp-content/uploads)
  innehall/import-logg.yaml     vad som hämtades, vad som saknas
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

import yaml
from bs4 import BeautifulSoup
from markdownify import markdownify

ROT = Path(__file__).resolve().parents[1]
SAJT = "https://www.glasriketsgk.se"
UPP = SAJT + "/wp-content/uploads/"
SIDOR = ROT / "innehall" / "sidor"
NYHETER = ROT / "innehall" / "nyheter"
ARKIV = ROT / "tillgangar" / "arkiv"
UA = {"User-Agent": "Mozilla/5.0 (innehallsflytt)"}


def hamta(url: str, binar: bool = False):
    for forsok in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r:
                d = r.read()
                return d if binar else d.decode("utf-8", "replace")
        except Exception as fel:  # noqa: BLE001
            if forsok == 3:
                raise
            time.sleep(2 * (forsok + 1))


def api(typ: str) -> list[dict]:
    ut, sida = [], 1
    while True:
        try:
            d = json.loads(hamta(f"{SAJT}/wp-json/wp/v2/{typ}?per_page=100&page={sida}"
                                 "&_fields=id,slug,title,link,parent,modified,date,categories"))
        except Exception:
            break
        if not isinstance(d, list) or not d:
            break
        ut += d
        sida += 1
    return ut


def menytrad() -> dict[str, list[str]]:
    """slug -> menyväg, ur verktyg/gammal-meny.txt (indrag = nivå)."""
    vagar, stack = {}, []
    for rad in (ROT / "verktyg" / "gammal-meny.txt").read_text(encoding="utf-8").splitlines():
        if not rad.strip():
            continue
        niva = (len(rad) - len(rad.lstrip(" "))) // 2
        namn, _, url = rad.strip().rpartition("  ")
        stack = stack[:niva] + [namn.strip()]
        m = re.match(r"^/([^#?]+?)/?$", url.strip())
        if m:
            vagar.setdefault(m.group(1).split("/")[-1], stack[:])
    return vagar


filer: dict[str, str] = {}


def lokal(url: str) -> str:
    """Byter en uppladdad fil mot vår kopia i tillgangar/arkiv/."""
    rel = url.split("/wp-content/uploads/", 1)[1].split("?")[0]
    filer[url] = rel
    return "/arkiv/" + rel


def rensa(html: str) -> str:
    s = BeautifulSoup(html, "html.parser")
    el = s.select_one(".entry-content") or s.select_one("#main-content") or s
    for t in el.select("script, style, noscript, form, .et_pb_social_media_follow, .sharedaddy"):
        t.decompose()
    for t in el.find_all("iframe"):
        src = t.get("src", "")
        p = s.new_tag("p")
        a = s.new_tag("a", href=src)
        a.string = "Öppna inbäddat innehåll (" + re.sub(r"^https?://(www\.)?", "", src).split("/")[0] + ")"
        p.append(a)
        t.replace_with(p)
    for t in el.find_all(["img"]):
        src = t.get("data-src") or t.get("src") or ""
        if "/wp-content/uploads/" in src:
            # största versionen: ta bort -200x200 osv.
            src = re.sub(r"-\d+x\d+(\.\w+)$", r"\1", src)
            t["src"] = lokal(src)
        elif "emoticons" in src:
            t.decompose()
            continue
        for k in list(t.attrs):
            if k not in ("src", "alt"):
                del t[k]
    for a in el.find_all("a"):
        h = a.get("href", "")
        if "/wp-content/uploads/" in h:
            a["href"] = lokal(h)
        elif h.startswith(SAJT):
            a["href"] = h[len(SAJT):] or "/"
    md = markdownify(str(el), heading_style="ATX", bullets="-", strip=["span", "div", "section", "article", "font"])
    md = re.sub(r"\[/?et_pb[^\]]*\]", "", md)
    md = md.replace(" ", " ")
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md).strip()
    return md


def skriv(mapp: Path, namn: str, meta: dict, kropp: str) -> None:
    mapp.mkdir(parents=True, exist_ok=True)
    (mapp / f"{namn}.md").write_text("---\n" + yaml.safe_dump(meta, allow_unicode=True, sort_keys=False) + "---\n\n" + kropp + "\n", encoding="utf-8")


def ladda_filer(logg: dict) -> None:
    """Hämtar varje /arkiv/-fil som textfilerna och sponsorlistan pekar på (åtta åt gången).
    Filnamnen sparas avkodade (Flaggtävling, inte Flaggt%C3%A4vling) så att webbservern hittar dem.
    Stora bilder krymps till högst 1600 px så att repot inte sväller."""
    import re
    from concurrent.futures import ThreadPoolExecutor
    from io import BytesIO
    from urllib.parse import quote, unquote
    from PIL import Image
    rels: set[str] = set()
    for md in list(SIDOR.glob("*.md")) + list(NYHETER.glob("*.md")) + [ROT / "innehall" / "sponsorer.yaml"]:
        for m in re.finditer(r"arkiv/(\d{4}/\d{2}/[^)\s\"'#]+)", md.read_text(encoding="utf-8")):
            rels.add(unquote(m.group(1)))
    logg["filer"] = len(rels)

    def en(rel: str) -> None:
        mal = ARKIV / rel
        if mal.exists():
            return
        try:
            d = hamta(SAJT + "/wp-content/uploads/" + quote(rel), binar=True)
        except Exception as fel:  # noqa: BLE001
            logg["fel"].append(f"{rel}: {fel}")
            return
        mal.parent.mkdir(parents=True, exist_ok=True)
        if mal.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") and len(d) > 400_000:
            try:
                im = Image.open(BytesIO(d))
                im.thumbnail((1600, 1600))
                ut = BytesIO()
                if mal.suffix.lower() in (".jpg", ".jpeg"):
                    im.convert("RGB").save(ut, "JPEG", quality=82, optimize=True)
                else:
                    im.save(ut, optimize=True)
                if ut.tell() < len(d):
                    d = ut.getvalue()
            except Exception:  # noqa: BLE001
                pass
        mal.write_bytes(d)

    with ThreadPoolExecutor(8) as pool:
        list(pool.map(en, sorted(rels)))


def main(utan_filer: bool) -> None:
    vagar = menytrad()
    logg = {"hamtad": time.strftime("%Y-%m-%d %H:%M"), "sidor": 0, "nyheter": 0, "fel": [], "utanfor_meny": []}
    from html import unescape
    for p in api("pages"):
        slug = p["slug"]
        try:
            md = rensa(hamta(p["link"]))
        except Exception as fel:  # noqa: BLE001
            logg["fel"].append(f"{p['link']}: {fel}")
            continue
        meta = {"titel": unescape(p["title"]["rendered"]), "gammal_url": p["link"].replace(SAJT, ""),
                "uppdaterad": p["modified"][:10], "meny": vagar.get(slug)}
        if not meta["meny"]:
            logg["utanfor_meny"].append(meta["gammal_url"])
        skriv(SIDOR, slug, meta, md)
        logg["sidor"] += 1
    kat = {c["id"]: unescape(c["name"]) for c in json.loads(hamta(SAJT + "/wp-json/wp/v2/categories?per_page=100&_fields=id,name"))}
    for p in api("posts"):
        if (NYHETER / (f"{p['date'][:10]}-{p['slug']}"[:90] + ".md")).exists():
            logg["nyheter"] += 1
            continue
        try:
            md = rensa(hamta(p["link"]))
        except Exception as fel:  # noqa: BLE001
            logg["fel"].append(f"{p['link']}: {fel}")
            continue
        meta = {"titel": unescape(p["title"]["rendered"]), "datum": p["date"][:10],
                "kategorier": [kat.get(c, str(c)) for c in p.get("categories", [])],
                "gammal_url": p["link"].replace(SAJT, "")}
        skriv(NYHETER, f"{p['date'][:10]}-{p['slug']}"[:90], meta, md)
        logg["nyheter"] += 1
    if not utan_filer:
        ladda_filer(logg)
    (ROT / "innehall" / "import-logg.yaml").write_text(yaml.safe_dump(logg, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"{logg['sidor']} sidor, {logg['nyheter']} nyheter, {len(filer)} filer, {len(logg['fel'])} fel")


if __name__ == "__main__":
    if "--bara-filer" in sys.argv:
        lg = {"fel": []}
        ladda_filer(lg)
        print(lg["filer"], "filer,", len(lg["fel"]), "fel", lg["fel"][:20])
    else:
        main("--utan-filer" in sys.argv)
