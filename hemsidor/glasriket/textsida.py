"""Liten markdown-läsare för klubbens textsidor och nyheter (bara standardbiblioteket).

Klarar det som finns i innehall/sidor och innehall/nyheter: rubriker, stycken, radbrytningar,
punkt- och nummerlistor, fet/kursiv/överstruken text, länkar, bilder, tabeller med | och citat.
"""
from __future__ import annotations

import html
import re

import yaml


def las(text: str) -> tuple[dict, str]:
    """Delar upp en .md-fil i huvud (YAML mellan ---) och text."""
    if text.startswith("---"):
        _, huvud, kropp = text.split("---", 2)
        return yaml.safe_load(huvud) or {}, kropp.strip()
    return {}, text.strip()


def _inline(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|~])", lambda m: "&#%d;" % ord(m.group(1)), t)
    # bilder och länkar (bild i länk först)
    t = re.sub(r"\[!\[([^\]]*)\]\(([^)\s]+)[^)]*\)\]\(([^)\s]*)[^)]*\)",
               lambda m: f'<a href="{_url(m.group(3))}"{_extern(m.group(3))}><img src="{_url(m.group(2))}" alt="{m.group(1)}" loading="lazy"></a>', t)
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)[^)]*\)",
               lambda m: f'<img src="{_url(m.group(2))}" alt="{m.group(1)}" loading="lazy">', t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]*)[^)]*\)",
               lambda m: f'<a href="{_url(m.group(2))}"{_extern(m.group(2))}>{m.group(1)}</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"(?<![\w_])_(?!\s)(.+?)(?<!\s)_(?![\w_])", r"<em>\1</em>", t)
    t = re.sub(r"~~(.+?)~~", r"<del>\1</del>", t)
    return t


def _url(u: str) -> str:
    u = html.unescape(u.strip())
    if u and not re.match(r"^(https?:|mailto:|tel:|/|#)", u):
        u = "https://" + u
    return html.escape(u)


def _extern(u: str) -> str:
    return ' rel="noopener"' if html.unescape(u).startswith("http") else ""


def till_html(md: str, hoppa_h1: bool = True) -> str:
    # **RUBRIK**Text (radbrytning som försvann i flytten från gamla sajten) -> rubrik på egen rad
    md = re.sub(r"(\*\*[^*\n]{2,60}\*\*)(?=[^\s.,:;!?)*\]])", r"\1\n", md)
    rader = md.splitlines()
    ut, i = [], 0
    stycke: list[str] = []

    def tom_stycke():
        if stycke:
            ut.append("<p>" + "<br>".join(_inline(r.strip()) for r in stycke) + "</p>")
            stycke.clear()

    while i < len(rader):
        r = rader[i]
        s = r.strip()
        if not s:
            tom_stycke(); i += 1; continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", s)
        if m:
            tom_stycke()
            niva = len(m.group(1))
            text = re.sub(r"^\*\*(.*)\*\*$", r"\1", m.group(2)).strip()
            if niva == 1 and hoppa_h1:
                i += 1; continue
            if text:
                niva = min(max(niva, 2), 4)
                ut.append(f"<h{niva}>{_inline(text)}</h{niva}>")
            i += 1; continue
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", s):
            tom_stycke(); ut.append("<hr>"); i += 1; continue
        if s.startswith("|") and i + 1 < len(rader) and re.match(r"^\|?\s*:?-{2,}", rader[i + 1].strip()):
            tom_stycke()
            def celler(x): return [c.strip() for c in x.strip().strip("|").split("|")]
            huvud = celler(s); i += 2
            kropp = []
            while i < len(rader) and rader[i].strip().startswith("|"):
                kropp.append(celler(rader[i])); i += 1
            th = "".join(f"<th>{_inline(c)}</th>" for c in huvud)
            tr = "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in rad) + "</tr>" for rad in kropp)
            if any(c for c in huvud):
                ut.append(f'<div class="tabell"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')
            else:
                ut.append(f'<div class="tabell"><table><tbody>{tr}</tbody></table></div>')
            continue
        if re.match(r"^([-*+]|\d+[.)])\s+", s):
            tom_stycke()
            numrerad = bool(re.match(r"^\d", s))
            punkter = []
            while i < len(rader) and (re.match(r"^\s*([-*+]|\d+[.)])\s+", rader[i]) or (rader[i].startswith("  ") and rader[i].strip() and punkter)):
                x = rader[i]
                if re.match(r"^\s*([-*+]|\d+[.)])\s+", x):
                    punkter.append(re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", x))
                else:
                    punkter[-1] += " " + x.strip()
                i += 1
            tagg = "ol" if numrerad else "ul"
            ut.append(f"<{tagg}>" + "".join(f"<li>{_inline(p)}</li>" for p in punkter) + f"</{tagg}>")
            continue
        if s.startswith(">"):
            tom_stycke()
            citat = []
            while i < len(rader) and rader[i].strip().startswith(">"):
                citat.append(rader[i].strip().lstrip(">").strip()); i += 1
            ut.append("<blockquote>" + till_html("\n".join(citat), False) + "</blockquote>")
            continue
        stycke.append(r); i += 1
    tom_stycke()
    return "\n".join(x for x in ut if x not in ("<p></p>", "<p><strong></strong></p>"))
