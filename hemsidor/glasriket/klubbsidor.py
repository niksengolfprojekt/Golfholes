"""Klubbens alla textsidor, nyheter, avdelningar och sponsorer (Eric 2026-12-11).

Allt innehåll från gamla glasriketsgk.se ligger som textfiler i innehall/sidor och innehall/nyheter
(verktyg/importera_gamla.py). Här blir de sidor i samma utseende som resten av sajten.
Menyn och avdelningarna styrs av innehall/struktur.yaml, sponsorerna av innehall/sponsorer.yaml.

Tänkt för alla åldrar: stor text, få val per skärm, länkkort i stället för små rullgardinsmenyer,
och samma två knappar (Banstatus, Boka starttid) överst på varje sida.
"""
from __future__ import annotations

import html
import re
from pathlib import Path
from urllib.parse import unquote

import yaml

import textsida

ROT = Path(__file__).resolve().parent
DATA = ROT / "innehall"
MANAD = ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september",
         "oktober", "november", "december"]


def e(s) -> str:
    return html.escape(str(s or ""), quote=True)


def datum_text(d) -> str:
    d = str(d or "")
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", d)
    return f"{int(m.group(3))} {MANAD[int(m.group(2)) - 1]} {m.group(1)}" if m else ""


class Klubbsidor:
    def __init__(self, bokning_url: str):
        self.bokning = bokning_url
        self.struktur = yaml.safe_load((DATA / "struktur.yaml").read_text(encoding="utf-8"))
        self.bort = set(self.struktur.get("bort") or [])
        self.ersatta = set(self.struktur.get("ersatta") or [])
        self.sidor: dict[str, tuple[dict, str]] = {}
        for fil in sorted((DATA / "sidor").glob("*.md")):
            if fil.stem in self.bort or fil.stem in self.ersatta:
                continue
            self.sidor[fil.stem] = textsida.las(fil.read_text(encoding="utf-8"))
        self.nyheter = []
        for fil in sorted((DATA / "nyheter").glob("*.md"), reverse=True):
            meta, md = textsida.las(fil.read_text(encoding="utf-8"))
            slug = (meta.get("gammal_url") or fil.stem).strip("/").split("/")[-1] or fil.stem
            self.nyheter.append({"slug": slug, "meta": meta, "md": md})
        self.sponsorer = (yaml.safe_load((DATA / "sponsorer.yaml").read_text(encoding="utf-8")) or {}).get("sponsorer", [])
        ordning = {"huvud": 0, "hal": 1, "partner": 2}
        self.sponsorer.sort(key=lambda s: ordning.get(s.get("niva"), 3))
        # Vilken avdelning hör en sida till? (för brödsmulor och "fler sidor")
        self.avdelning_for: dict[str, dict] = {}
        for avd in self.avdelningar:
            for post in self._poster(avd):
                if post.get("sida"):
                    self.avdelning_for.setdefault(post["sida"], avd)
            if avd.get("inledning"):
                self.avdelning_for.setdefault(avd["inledning"], avd)
        # Egna sidor (byggda av sidor/*.html) och deras avdelning
        for u, a in (("greenfee", "spela"), ("banan", "spela"), ("bli-medlem", "klubben"), ("kontakt", "klubben"),
                     ("halsponsorer", "sponsorer"), ("nyheter", "klubben")):
            self.avdelning_for.setdefault(u, self.avd(a))
        self.karta = self._lankkarta()

    # ------------------------------------------------------------ struktur
    @property
    def avdelningar(self) -> list[dict]:
        return self.struktur["avdelningar"]

    def avd(self, sokvag: str) -> dict:
        return next(a for a in self.avdelningar if a["sokvag"] == sokvag)

    def _poster(self, avd: dict) -> list[dict]:
        ut = list(avd.get("sidor") or [])
        for g in avd.get("grupper") or []:
            ut += g["sidor"]
        return ut

    def post_url(self, post: dict) -> str:
        if post.get("sida"):
            return f"/{post['sida']}/"
        return self.bokning if post["lank"] == "BOKNING" else post["lank"]

    def post_namn(self, post: dict) -> str:
        if post.get("namn"):
            return post["namn"]
        return self.sidor.get(post.get("sida"), ({}, ""))[0].get("titel", post.get("sida", ""))

    def _lankkarta(self) -> dict[str, str]:
        """Gamla adresser -> nya. Sidor behåller sin adress; nyheter flyttar till /nyheter/<namn>/."""
        k = dict(self.struktur.get("flyttade") or {})
        for n in self.nyheter:
            gammal = (n["meta"].get("gammal_url") or "").rstrip("/") + "/"
            if gammal != "/":
                k.setdefault(gammal, f"/nyheter/{n['slug']}/")
        for slug in self.bort:
            k.setdefault(f"/{slug}/", "/")
        return k

    def kanda(self) -> set[str]:
        """Alla adresser som sajten bygger (för att hitta döda länkar i gammal text)."""
        k = {"/", "/nyheter/", "/sponsorer/", "/greenfee/", "/banan/", "/bli-medlem/", "/kontakt/", "/halsponsorer/",
             "/integritet/", "/tack/"}
        k |= {f"/{s}/" for s in self.sidor} | {f"/nyheter/{n['slug']}/" for n in self.nyheter}
        k |= {f"/{a['sokvag']}/" for a in self.avdelningar}
        k |= {f"/banan/hal-{n:02d}/" for n in range(1, 19)}
        return k

    def skriv_om(self, text: str) -> str:
        """Byter gamla interna länkar i ett textstycke mot sajtens nya adresser. Länkar som pekar på
        något som inte längre finns (bläddringssidor, bilagesidor, gamla filer) blir vanlig text."""
        if not hasattr(self, "_kanda"):
            self._kanda = self.kanda()

        def ny_adress(url: str) -> str | None:
            bas = url.split("#")[0].split("?")[0]
            if not bas.endswith("/") and "." not in bas.rsplit("/", 1)[-1]:
                bas += "/"
            if bas in self.karta:
                return self.karta[bas]
            if bas.startswith(("/category/", "/page/", "/tag/", "/author/")) or re.search(r"/page/\d+/$", bas):
                return "/nyheter/"
            if bas == "/tavlingar/":
                return "/tavlingar/"
            if bas in self._kanda:
                return url
            return None

        def byt(m):
            url, attr_rest, inne = m.group(1), m.group(2), m.group(3)
            ny = ny_adress(url)
            if ny is None:
                return inne
            return f'<a href="{ny}"{attr_rest}>{inne}</a>'
        text = re.sub(r'<a href="(/(?!arkiv/|img/|css/|js/|fonts/)[^"]*)"([^>]*)>(.*?)</a>', byt, text, flags=re.S)
        # Filer som inte fanns kvar ens på gamla sajten: länken blir text, bilden tas bort
        finns = lambda u: (ROT / "tillgangar" / unquote(html.unescape(u)).lstrip("/")).is_file()
        text = re.sub(r'<img [^>]*src="(/arkiv/[^"]+)"[^>]*>', lambda m: m.group(0) if finns(m.group(1)) else "", text)
        text = re.sub(r'<a href="(/arkiv/[^"]+)"[^>]*>(.*?)</a>',
                      lambda m: m.group(0) if finns(m.group(1)) else m.group(2), text, flags=re.S)
        return text

    # ------------------------------------------------------------ meny
    def meny(self, aktiv: str) -> tuple[str, str]:
        """(menyrad för datorskärm, innehåll i mobilmenyn)."""
        stor = "".join(
            f'<li><a href="/{a["sokvag"]}/"{" aria-current=\"true\"" if aktiv == a["sokvag"] else ""}>{e(a["namn"])}</a></li>'
            for a in self.avdelningar)
        mobil = []
        for a in self.avdelningar:
            poster = self._poster(a)
            if a.get("egen") or not poster:
                mobil.append(f'<li><a class="mm-avd" href="/{a["sokvag"]}/">{e(a["namn"])}</a></li>')
                continue
            under = "".join(f'<li><a href="{e(self.post_url(p))}">{e(self.post_namn(p))}</a></li>' for p in poster)
            mobil.append(f'<li><details{" open" if aktiv == a["sokvag"] else ""}><summary>{e(a["namn"])}</summary>'
                         f'<ul><li><a href="/{a["sokvag"]}/">Allt om {e(a["namn"].lower())}</a></li>{under}</ul></details></li>')
        return stor, "".join(mobil)

    def aktiv_for(self, sokvag: str) -> str:
        forsta = sokvag.strip("/").split("/")[0]
        if any(a["sokvag"] == forsta for a in self.avdelningar):
            return forsta
        a = self.avdelning_for.get(forsta)
        return a["sokvag"] if a else ""

    # ------------------------------------------------------------ sponsorer
    def sponsorbild(self, s: dict) -> str:
        return "/img/sponsorer/" + re.sub(r"[^a-z0-9]+", "-", s["namn"].lower().translate(str.maketrans("åäöé", "aaoe"))).strip("-") + ".webp"

    def sponsor_rutor(self, klass: str = "") -> str:
        ut = []
        for s in self.sponsorer:
            if s.get("utan_bild"):
                bild = f'<span class="sp-text">{e(s["namn"])}</span>'
            else:
                bild = f'<img src="{self.sponsorbild(s)}" alt="{e(s["namn"])}" width="360" height="180" loading="lazy" decoding="async">'
            namn = f'<span class="sp-namn">{e(s["namn"])}</span>' if klass == "stor" and not s.get("utan_bild") else ""
            inne = (f'<a href="{e(s["url"])}" rel="noopener">{bild}{namn}</a>' if s.get("url")
                    else f'<span class="sp-ruta">{bild}{namn}</span>')
            ut.append(f'<li class="sp-{e(s.get("niva", "partner"))}">{inne}</li>')
        return f'<ul class="sp-rutor {klass}">' + "".join(ut) + "</ul>"

    def sponsor_fot(self) -> str:
        if not self.sponsorer:
            return ""
        return (f'<section class="sp-fot" aria-labelledby="sp-fot-rubrik"><div class="inne">'
                f'<div class="sp-fot-huvud"><h2 id="sp-fot-rubrik">Tack till våra sponsorer</h2>'
                f'<a class="pil" href="/sponsorer/">Alla sponsorer</a></div>{self.sponsor_rutor()}</div></section>')

    def sponsorsida(self) -> tuple[dict, str]:
        kontakt = "Marcus Isaksson"
        kropp = f"""<section class="sek sek-topp textsida-topp">
  <div class="inne smal">
    <nav class="smula" aria-label="Du är här"><a href="/">Start</a> <span aria-hidden="true">/</span> Sponsorer</nav>
    <h1>Våra sponsorer</h1>
    <p class="ingress">Utan företagen här skulle Glasriket inte vara samma bana. Tack för att ni finns med oss – välj gärna dem när du handlar.</p>
  </div>
</section>
<section class="sek sek-ljus">
  <div class="inne">
    {self.sponsor_rutor("stor")}
  </div>
</section>
<section class="sek">
  <div class="inne smal bli-sponsor">
    <h2>Vill ditt företag synas här?</h2>
    <p class="ingress">Bli sponsor eller ta ett eget hål på banan. Ert namn står på hålets skylt, på hålets sida här på webbplatsen och i klubbens kanaler.</p>
    <p class="knappar"><a class="knapp knapp-glod" href="/halsponsorer/">Om hålsponsring</a> <a class="knapp knapp-kontur" href="mailto:marcus@glasriketsgk.se">Mejla {kontakt}</a></p>
    <p>Ring {kontakt} på <a href="tel:047065320">0470-653 20</a> eller mejla <a href="mailto:marcus@glasriketsgk.se">marcus@glasriketsgk.se</a>.</p>
  </div>
</section>"""
        return ({"titel": "Våra sponsorer · Glasrikets GK", "sokvag": "sponsorer", "sponsorfot": "nej",
                 "beskrivning": "Företagen som stöder Glasrikets Golfklubb. Bli sponsor eller ta ett eget hål på banan."}, kropp)

    # ------------------------------------------------------------ sidor
    def _beskrivning(self, md: str, reserv: str) -> str:
        text = re.sub(r"!\[[^\]]*\]\([^)]*\)|\[([^\]]*)\]\([^)]*\)|[#*_>|`]", r"\1", md)
        text = " ".join(text.split())
        return (text[:150].rsplit(" ", 1)[0] + "…") if len(text) > 155 else (text or reserv)

    def _smula(self, avd: dict | None, titel: str) -> str:
        mitt = f'<a href="/{avd["sokvag"]}/">{e(avd["namn"])}</a> <span aria-hidden="true">/</span> ' if avd else ""
        return f'<nav class="smula" aria-label="Du är här"><a href="/">Start</a> <span aria-hidden="true">/</span> {mitt}{e(titel)}</nav>'

    def _fler(self, avd: dict | None, utom: str) -> str:
        if not avd or avd.get("egen"):
            return ""
        lankar = "".join(f'<li><a href="{e(self.post_url(p))}">{e(self.post_namn(p))}</a></li>'
                         for p in self._poster(avd) if p.get("sida") != utom)
        return (f'<aside class="fler" aria-labelledby="fler-rubrik"><h2 id="fler-rubrik">Mer under {e(avd["namn"].lower())}</h2>'
                f'<ul class="fler-lista">{lankar}</ul></aside>')

    def textsidor(self) -> list[tuple[dict, str]]:
        ut = []
        inledningar = {a.get("inledning") for a in self.avdelningar if a.get("inledning")}
        inbadd = self.struktur.get("inbaddningar") or {}
        for slug, (meta, md) in self.sidor.items():
            if slug in inledningar:
                continue
            avd = self.avdelning_for.get(slug)
            post = next((p for p in (self._poster(avd) if avd else []) if p.get("sida") == slug), {})
            titel = post.get("namn") or meta.get("titel") or slug
            datum = datum_text(meta.get("uppdaterad"))
            kropp = f"""<section class="sek sek-topp textsida-topp">
  <div class="inne smal">
    {self._smula(avd, titel)}
    <h1>{e(titel)}</h1>
    {f'<p class="uppdaterad">Senast uppdaterad {datum}</p>' if datum else ''}
  </div>
</section>
<section class="sek textsida-sek">
  <div class="inne smal">
    {f'<div class="inbaddning">{inbadd[slug]}</div>' if slug in inbadd else ''}
    <div class="text-innehall">
{self.skriv_om(textsida.till_html(md))}
    </div>
    {self._fler(avd, slug)}
  </div>
</section>"""
            ut.append(({"titel": f"{titel} · Glasrikets GK", "sokvag": slug,
                        "beskrivning": self._beskrivning(md, titel)}, kropp))
        return ut

    def avdelningssidor(self) -> list[tuple[dict, str]]:
        ut = []
        for avd in self.avdelningar:
            if avd.get("egen"):
                continue

            def kort(p):
                text = p.get("text") or ""
                return (f'<li><a class="lankkort" href="{e(self.post_url(p))}"><span class="lk-namn">{e(self.post_namn(p))}</span>'
                        f'{f"<span class=lk-text>{e(text)}</span>" if text else ""}</a></li>')
            grupper = "".join(f'<h2 class="lk-grupp">{e(g["namn"])}</h2><ul class="lankkort-lista">{"".join(kort(p) for p in g["sidor"])}</ul>'
                              for g in avd.get("grupper") or [])
            inledning = ""
            if avd.get("inledning") and avd["inledning"] in self.sidor:
                inledning = (f'<div class="text-innehall inledning">'
                             f'{self.skriv_om(textsida.till_html(self.sidor[avd["inledning"]][1]))}</div>')
            kropp = f"""<section class="sek sek-topp textsida-topp">
  <div class="inne">
    {self._smula(None, avd["namn"])}
    <h1>{e(avd["namn"])}</h1>
    <p class="ingress">{e(avd.get("ingress", ""))}</p>
  </div>
</section>
<section class="sek">
  <div class="inne">
    <ul class="lankkort-lista">{"".join(kort(p) for p in avd.get("sidor") or [])}</ul>
    {grupper}
  </div>
</section>
{f'<section class="sek sek-ljus"><div class="inne smal">{inledning}</div></section>' if inledning else ''}"""
            ut.append(({"titel": f"{avd['namn']} · Glasrikets GK", "sokvag": avd["sokvag"],
                        "beskrivning": avd.get("ingress", avd["namn"])}, kropp))
        return ut

    # ------------------------------------------------------------ nyheter
    def nyhet_kort(self, n: dict) -> str:
        m = n["meta"]
        kat = ", ".join(k for k in (m.get("kategorier") or []) if k != "Okategoriserade")
        return (f'<li><a class="nyhet" href="/nyheter/{e(n["slug"])}/"><span class="ny-datum">{datum_text(m.get("datum"))}</span>'
                f'<span class="ny-titel">{e(m.get("titel"))}</span>{f"<span class=ny-kat>{e(kat)}</span>" if kat else ""}</a></li>')

    def senaste(self, antal: int = 3) -> str:
        return '<ul class="nyheter-lista">' + "".join(self.nyhet_kort(n) for n in self.nyheter[:antal]) + "</ul>"

    def nyhetssidor(self) -> list[tuple[dict, str]]:
        ut = []
        avd = self.avd("klubben")
        ar: dict[str, list] = {}
        for n in self.nyheter:
            ar.setdefault(str(n["meta"].get("datum", ""))[:4], []).append(n)
        delar = "".join(f'<h2 class="ny-ar" id="ar-{a}">{a}</h2><ul class="nyheter-lista">{"".join(self.nyhet_kort(n) for n in lista)}</ul>'
                        for a, lista in ar.items())
        hopp = " ".join(f'<a href="#ar-{a}">{a}</a>' for a in ar)
        ut.append(({"titel": "Nyheter · Glasrikets GK", "sokvag": "nyheter",
                    "beskrivning": "Nyheter från Glasrikets Golfklubb: tävlingar, seniorer, ungdom, banan och klubben."},
                   f"""<section class="sek sek-topp textsida-topp">
  <div class="inne smal">
    {self._smula(avd, "Nyheter")}
    <h1>Nyheter</h1>
    <p class="ingress">Allt som hänt i klubben, nyast först.</p>
    <p class="ar-hopp">Hoppa till år: {hopp}</p>
  </div>
</section>
<section class="sek textsida-sek"><div class="inne smal">{delar}</div></section>"""))
        for i, n in enumerate(self.nyheter):
            m = n["meta"]
            titel = m.get("titel") or n["slug"]
            kat = ", ".join(k for k in (m.get("kategorier") or []) if k != "Okategoriserade")
            nyare = self.nyheter[i - 1] if i > 0 else None
            aldre = self.nyheter[i + 1] if i + 1 < len(self.nyheter) else None
            def granne(x, ord_, rel):
                if not x:
                    return "<span></span>"
                return (f'<a href="/nyheter/{e(x["slug"])}/" rel="{rel}"><span>{ord_}</span>'
                        f'{e(x["meta"].get("titel"))}</a>')
            nav = f'<nav class="ny-nav" aria-label="Fler nyheter">{granne(nyare, "Nyare", "prev")}{granne(aldre, "Äldre", "next")}</nav>'
            kropp = f"""<section class="sek sek-topp textsida-topp">
  <div class="inne smal">
    <nav class="smula" aria-label="Du är här"><a href="/">Start</a> <span aria-hidden="true">/</span> <a href="/nyheter/">Nyheter</a></nav>
    <h1>{e(titel)}</h1>
    <p class="uppdaterad">{datum_text(m.get("datum"))}{f" · {e(kat)}" if kat else ""}</p>
  </div>
</section>
<section class="sek textsida-sek">
  <div class="inne smal">
    <div class="text-innehall">
{self.skriv_om(textsida.till_html(n["md"]))}
    </div>
    {nav}
  </div>
</section>"""
            ut.append(({"titel": f"{titel} · Glasrikets GK", "sokvag": f"nyheter/{n['slug']}", "karta": "ja",
                        "beskrivning": self._beskrivning(n["md"], titel)}, kropp))
        return ut

    # ------------------------------------------------------------ omdirigeringar
    def redirects(self) -> str:
        rader = [f"{gammal} {ny} 301" for gammal, ny in self.karta.items() if gammal != ny]
        rader += ["/category/* /nyheter/ 301", "/page/* /nyheter/ 301", "/tag/* /nyheter/ 301", "/author/* /nyheter/ 301",
                  "/wp-content/uploads/* /arkiv/:splat 301"]
        return "\n".join(rader) + "\n"
