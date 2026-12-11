"""Bygger delsidorna under /golfklubbar/<del>/ (en sida per del i klubbpaketet, med påhittat före/efter).

Kör:  python hemsida/verktyg/delsidor.py   (skriver hemsida/sidor/2x-del-*.html)
"""
from pathlib import Path
SIDOR = Path(__file__).resolve().parents[1] / 'sidor'
DELAR = [
 ("halguider","Hålguider"),("skyltar","Skyltar på tee"),("sponsormeny","Sponsormeny"),
 ("profil","Grafisk profil"),("hemsida","Hemsida"),("sociala-medier","Sociala medier"),
]
def nav(aktiv):
    li="".join(f'<li><a href="/golfklubbar/{s}/"{" aria-current=\"page\"" if s==aktiv else ""}>{n}</a></li>' for s,n in DELAR)
    return f'''<section class="sek delnavsek">
  <div class="inne">
    <h2>Allt hänger ihop</h2>
    <ul class="delnav">{li}</ul>
  </div>
</section>
'''
def jamfor(klass, fore, efter, caption, vila=50):
    return f'''<figure class="jamfor mock {klass}" data-vila="{vila}" style="--x:100%">
      <div class="yta fore" aria-hidden="true">{fore}</div>
      <div class="yta efter" aria-hidden="true">{efter}</div>
      <div class="handtag" aria-hidden="true"><i></i></div>
      <span class="lapp l-fore" aria-hidden="true">Före</span>
      <span class="lapp l-efter" aria-hidden="true">Med TACADA</span>
      <input class="reglage" type="range" min="0" max="100" value="100" aria-label="Dra för att jämföra före och efter">
      <figcaption class="visuellt-dold">{caption}</figcaption>
    </figure>'''
def sida(nr, slug, titel, beskr, h1, ingress, figur, h2, punkter, cta_h, cta_p):
    extra_fil=Path(__file__).resolve().parent/'delsidor_extra'/f'{slug}.html'
    extra=extra_fil.read_text(encoding='utf-8')+'\n' if extra_fil.exists() else ''
    skript='skript: hal\n' if slug=='halguider' else ''
    pu="".join(f"<li><b>{b}</b><span>{s}</span></li>" for b,s in punkter)
    text=f'''<!--
titel: {titel} · TACADA
beskrivning: {beskr}
sokvag: golfklubbar/{slug}/
{skript}-->
<section class="sidhjalte delhjalte">
  <canvas class="topo" data-kulle="0.86,0.3" aria-hidden="true"></canvas>
  <div class="inne">
    <a class="tillbaka" href="/golfklubbar/">Klubbpaketet</a>
    <h1>{h1}</h1>
    <p>{ingress}</p>
  </div>
</section>

<section class="sek jamforsek">
  <div class="inne">
    {figur}
    <p class="fotnot">Påhittad klubb och påhittade företag. Dra i reglaget.</p>
  </div>
</section>

{extra}
<section class="sek sand">
  <div class="inne">
    <div class="rubrikgrupp"><h2>{h2}</h2></div>
    <ul class="vinster ljus">{pu}</ul>
  </div>
</section>

{nav(slug)}
<section class="sek mork">
  <canvas class="topo" data-kulle="0.2,0.7" aria-hidden="true"></canvas>
  <div class="inne">
    <div class="rubrikgrupp">
      <h2>{cta_h}</h2>
      <p class="ingress">{cta_p}</p>
    </div>
    <a class="knapp" href="/kontakt/">Kontakta oss</a>
  </div>
</section>
'''
    (SIDOR/f"{nr}-del-{slug}.html").write_text(text, encoding="utf-8")

CTA_P = "Hör av er, så visar vi konkret hur det kan se ut hos er, med era hål och era sponsorer i fokus."

# ---- 1 Hålguider (samma kort som på startsidan)
start=(SIDOR/"01-start.html").read_text()
a=start.index('<figure class="jamfor hal"'); b=start.index('</figure>',a)+len('</figure>')
halkort=start[a:b]
sida(21,"halguider","Hålguider","Hålguider för golfklubbar: varje hål med längder, index och PRO:ns råd, i klubbens egen stil.",
 "Hål som golfarna sparar.",
 "Varje hål i sin bästa dager, med längder, index och PRO:ns råd. Inramat i klubbhuset, på skärmen, i fickan och på tee. Och med plats för sponsorns namn där alla tittar.",
 halkort,
 "Det här får klubben",
 [("Alla hål, samma klass","Arton hål som hänger ihop, i klubbens färger och typsnitt. Från hål 1 till 18."),
  ("Plats för sponsorn","Varje hål kan bära ett företags namn, snyggt och tydligt. Det gör hålet lättare att sälja."),
  ("Överallt där golfarna tittar","På väggen, i mobilen, på skärmen i klubbhuset och på skylten vid tee."),
  ("Ni godkänner allt","Inget visas innan ni har sagt ja. Ändras banan, ändrar vi hålen.")],
 "Vill ni se ett av era egna hål?", CTA_P)

# ---- 2 Skyltar
skylt_fore='''<div class="utomhus">
  <div class="bradd"><b>HÅL 7</b><span>PAR 4 &nbsp;·&nbsp; HCP 5</span><img src="/img/fore-efter/hal-07-fore.webp" alt="" width="587" height="1600" loading="lazy"><em>Gul 341 m</em><em>Röd 298 m</em>
    <span class="st st1">NORDVIK <small>Bil &amp; Däck AB</small></span>
    <span class="st st2">BERGS RÖR</span>
    <span class="st st3">Pizzeria Bella</span>
    <span class="st st4">Ekbacka Bygg &amp; Måleri</span>
  </div>
  <i class="stolpe s1"></i><i class="stolpe s2"></i>
</div>'''
skylt_efter='''<div class="utomhus snygg">
  <div class="plattor">
    <div class="pl p1"><small>Hål 7</small><b>Nordvik-hålet</b></div>
    <div class="pl p2"><img src="/img/fore-efter/hal-07-efter.webp" alt="" width="587" height="1600" loading="lazy"><div><b>7</b><span>Par 4 · Index 5</span><span class="l"><i></i>372 <i></i>341 <i></i>298</span><p>Sikta mot vänsterkanten, bollen rullar in mot mitten.</p></div></div>
    <div class="pl p3"><b>NORDVIK</b><i class="qr"></i></div>
  </div>
  <i class="stolpe s1"></i><i class="stolpe s2"></i>
</div>'''
sida(22,"skyltar","Skyltar på tee","Skyltar på tee för golfklubbar: hålet, längderna och sponsorn på en skylt i klubbens egen stil.",
 "Skylten där alla stannar.",
 "Vid tee står varje golfare still en stund och tittar framåt. Där hör sponsorn hemma, på en skylt som ser ut som klubben och inte som en anslagstavla.",
 jamfor("skyltmock", skylt_fore, skylt_efter, "En gammal teeskylt full av olika sponsorskyltar jämförs med en enhetlig skylt i tre plattor med hålets namn, hålguiden och sponsorns logga."),
 "Det här får klubben",
 [("Tre plattor, ett uttryck","Hålets namn med sponsorn, hålguiden och sponsorns logga. Samma form på alla arton hål."),
  ("Sponsorn syns rätt","Ett företag per hål, i klubbens färger. Det ser genomtänkt ut, och det märker sponsorn."),
  ("Lätt att byta","Byter hålet sponsor byts bara sponsorplattan. Hålguiden sitter kvar."),
  ("Tryckfärdigt","Vi tar fram allt material, klart att tillverka.")],
 "Vill ni se hur era skyltar kan se ut?", CTA_P)

# ---- 3 Sponsormeny
meny_fore='''<div class="papper">
  <h3 class="wordart">Sponsra klubben 2027!</h3>
  <i class="clipboll"></i>
  <ul>
    <li><b>Guldsponsor</b> – stor skylt + logga på hemsidan</li>
    <li><b>Silversponsor</b> – liten skylt</li>
    <li><mark><b>Bronssponsor</b> – namn på tavlan i klubbhuset</mark></li>
    <li><b>Hålsponsor</b> – kontakta kansliet</li>
    <li>Banner vid rangen ??</li>
    <li>Övrigt, hör av dig!!</li>
  </ul>
  <p>Frågor? Ring kansliet tisdagar 10–12</p>
</div>'''
meny_efter='''<div class="menykort-stort">
  <small>Ekbacka GK</small>
  <h3>Sponsormeny</h3>
  <div class="ratt"><em>Förrätt · Exponering</em><span>Ert eget hål</span><span>Skylt på tee</span><span>Logga på hemsidan</span></div>
  <div class="ratt"><em>Varmrätt · Aktivering</em><span>Hålutmaning för medlemmarna</span><span>Kickoff på banan</span><span>Golfkurs för personalen</span></div>
  <div class="ratt"><em>Efterrätt · Värdskap</em><span>Sponsormiddag i klubbhuset</span><span>Greenfeekort till era kunder</span></div>
  <p>Varje rätt förklarad. Klar att lägga på bordet.</p>
</div>'''
sida(23,"sponsormeny","Sponsormeny","Sponsormeny för golfklubbar: alla sätt att synas och vara med, samlade i en meny som klubben lägger på bordet hos varje företag.",
 "En meny som gör det lätt att säga ja.",
 "Hålen, skyltarna och ett tjugotal andra sätt att synas och vara med, samlade på ett ställe. Företaget väljer det som passar dem, och klubben har något snyggt att visa upp.",
 jamfor("menymock", meny_fore, meny_efter, "En rörig sponsorlista i ett ordbehandlingsdokument jämförs med en elegant sponsormeny i tre delar: exponering, aktivering och värdskap."),
 "Det här får klubben",
 [("Ett bättre samtal","Med menyn på bordet pratar ni om vad företaget vill uppnå, inte om en prislista."),
  ("Fler sätt att vara med","Från ett eget hål till en kväll i klubbhuset. Det finns något för både den lilla firman och den stora."),
  ("Gjord tillsammans med er","Vi bygger menyn kring det klubben faktiskt kan erbjuda, i klubbens egen profil."),
  ("Sponsorn ser vad den får","Varje del förklarad, så att företaget vet vad det betalar för och kan visa det vidare.")],
 "Vill ni se en meny för er klubb?", CTA_P)

# ---- 4 Profil
profil_fore='''<div class="skrivbord">
  <span class="lg lg1">EKBACKA GK</span>
  <span class="lg lg2">Ekbacka Golfklubb</span>
  <span class="lg lg3">EGK</span>
  <span class="lg lg4">ekbacka golf</span>
  <span class="lapp-gul">Vilken logga gäller??</span>
  <span class="chip c1">röd?</span><span class="chip c2">blå?</span><span class="chip c3">grön</span><span class="chip c4">gul</span>
</div>'''
profil_efter='''<div class="profilark">
  <div class="markdel"><i class="monogram">E</i><b>Ekbacka</b><span>Golfklubb · Sedan 1964</span></div>
  <div class="farglista"><span style="--f:#1F3B2D">Ekgrön</span><span style="--f:#6B7F4E">Mossa</span><span style="--f:#EFE7D6">Linne</span><span style="--f:#B08A4E">Mässing</span></div>
  <div class="typprov"><b>Aa</b><span>Rubriker i en klassisk antikva</span><i>Aa</i><span>Brödtext som är lätt att läsa</span></div>
  <div class="tillamp"><span>Scorekort</span><span>Keps</span><span>Hemsida</span><span>Skylt</span></div>
</div>'''
sida(24,"profil","Grafisk profil","Grafisk profil för golfklubbar: logotyp, färger och typsnitt som klubben äger och som fungerar överallt, från scorekortet till skylten.",
 "En klubb. En logga. En känsla.",
 "Många klubbar har vuxit fram med fem versioner av loggan och en färg för varje styrelse. Vi samlar ihop det till en profil som klubben kan vara stolt över, och som håller i många år.",
 jamfor("profilmock", profil_fore, profil_efter, "Fem olika versioner av en klubbs logga i olika färger och typsnitt jämförs med en samlad grafisk profil med logga, färger och typsnitt."),
 "Det här får klubben",
 [("Klubbens egen för alltid","Loggan och profilen blir klubbens. Ni bestämmer över den, i dag och om tjugo år."),
  ("Funkar överallt","Lika snygg broderad på kepsen som i hörnet av ett inlägg eller på en skylt."),
  ("Lätt att följa","En enkel manual, så att alla som gör något för klubben gör det på samma sätt."),
  ("Sponsorerna passar in","När klubben har en tydlig profil blir sponsorernas närvaro snyggare också.")],
 "Vill ni se vad er profil kan bli?", CTA_P)

# ---- 5 Hemsida
webb_fore='''<div class="webblasare"><div class="krom"><i></i><i></i><i></i><span>ekbackagk.se</span></div>
  <div class="gammal">
    <div class="topp"><i class="clipboll"></i>Välkommen till Ekbacka GK!!</div>
    <div class="kropp">
      <ul class="vanster"><li>Hem</li><li>Nyheter</li><li>Banan</li><li>Tävlingar</li><li>Bokning</li><li>Länkar</li><li>Gästbok</li><li>Kontakt</li></ul>
      <div class="mitt">
        <p class="nyhet">NYHET!! Banan öppnar 15/4 om vädret tillåter</p>
        <p>Ekbacka Golfklubb grundades 1964 och har idag ca 900 medlemmar. Banan är en 18-hålsbana i skogsmiljö. Greenfee betalas i receptionen. Glöm inte att registrera dig i receptionen innan start. Hundar ska vara kopplade.</p>
        <img src="/img/start-morgon-900.webp" alt="" width="900" height="922" loading="lazy">
        <p>Klicka <u>här</u> för att se våra sponsorer. Klicka <u>här</u> för banguiden (PDF 14 MB).</p>
        <span class="raknare">Besökare: 004217</span>
      </div>
    </div>
  </div>
</div>'''
webb_efter='''<div class="webblasare"><div class="krom"><i></i><i></i><i></i><span>ekbackagk.se</span></div>
  <div class="ny">
    <div class="bild"><nav><b>Ekbacka</b><span>Banan</span><span>Spela</span><span>Sponsorer</span><span>Klubben</span></nav><h3>Banan väntar.</h3><em>Boka starttid</em></div>
    <div class="kort3"><div><img src="/img/hal/hal-07.webp" alt="" width="404" height="1100" loading="lazy"><b>Hål för hål</b></div><div><span class="namnlapp">Nordvik-hålet</span><b>Bli sponsor</b></div><div><img src="/img/referens-host.webp" alt="" width="1400" height="781" loading="lazy"><b>Nyheter</b></div></div>
    <p class="sponsrad">Nordvik · Bergs Rör · Pizzeria Bella · Ekbacka Bygg</p>
  </div>
</div>'''
sida(25,"hemsida","Hemsida","Hemsida för golfklubbar: banan först, enkel att hitta i och med en hedersplats för varje sponsor.",
 "En hemsida som får folk att vilja spela.",
 "Banan först, bokningen ett tryck bort och sponsorerna på en plats där de faktiskt syns. Snygg i mobilen, där de flesta golfare tittar.",
 jamfor("webbmock", webb_fore, webb_efter, "En gammaldags klubbhemsida med blå länkar och besöksräknare jämförs med en modern hemsida där banan syns först och sponsorerna har en egen plats."),
 "Det här får klubben",
 [("Banan säljer sig själv","Stora bilder av era hål och en känsla av att vara på plats."),
  ("Hedersplats för sponsorer","Varje sponsor syns med logga och länk, och hålsponsorn på sitt eget hål."),
  ("Lätt för kansliet","Ni kan själva lägga upp nyheter och ändra öppettider, utan krångel."),
  ("Vi sköter resten","Vi håller sidan igång och hjälper till när något ska uppdateras.")],
 "Vill ni se hur er hemsida kan bli?", CTA_P)

# ---- 6 Sociala medier
some_fore='''<div class="telefonbord"><div class="telefon">
  <div class="ighuvud"><i></i><b>ekbackagk</b></div>
  <div class="igbild gammal"><img src="/img/start-morgon-900.webp" alt="" width="900" height="922" loading="lazy"><span class="skrik">TÄVLING LÖRDAG!!!</span><span class="skrik2">ANMÄL DIG NU</span></div>
  <p class="igtext"><b>ekbackagk</b> Hej alla!! Glöm inte lördagens tävling, anmälan i receptionen eller på hemsidan!!! #golf #ekbacka #tävling #lördag #golfsweden #sport #fore</p>
</div></div>'''
some_efter='''<div class="telefonbord"><div class="telefon">
  <div class="ighuvud"><i class="mono">E</i><b>ekbackagk</b></div>
  <div class="igbild ny"><img src="/img/banrunda/tee-900.webp" alt="" loading="lazy"><span class="ignr">7</span><div class="igplatta"><small>Hål 7 presenteras av</small><b>Nordvik-hålet</b></div></div>
  <div class="igrad"><span>&#9825;</span><span>&#9675;</span><span>&#10148;</span><i></i><i class="pa"></i><i></i></div>
  <p class="igtext"><b>ekbackagk</b> Hål 7 har fått ett namn. Tack Nordvik för att ni är med oss säsongen 2027.</p>
</div></div>'''
sida(26,"sociala-medier","Sociala medier","Sociala medier för golfklubbar: färdiga inlägg i klubbens stil, med plats för sponsorerna.",
 "Inlägg som ser ut som klubben.",
 "Oavsett vem på kansliet som trycker på publicera. Färdiga mallar och inlägg i klubbens profil, där sponsorerna får synas på ett sätt de gärna delar vidare.",
 jamfor("somemock", some_fore, some_efter, "Ett rörigt inlägg med skrikig text över en suddig bild jämförs med ett lugnt inlägg som visar hål 7 och sponsorns namn."),
 "Det här får klubben",
 [("Färdigt att publicera","Mallar och inlägg i klubbens färger och typsnitt. Ni fyller i, vi har gjort resten."),
  ("Sponsorn delar vidare","Ett snyggt inlägg om sponsorns hål är något företaget gärna visar för sina egna följare."),
  ("Samma stil varje gång","Det spelar ingen roll vem som lägger upp. Flödet ser ut som klubben."),
  ("Lätt att komma igång","Färdiga omslag och höjdpunkter för profilen, klara från första dagen.")],
 "Vill ni se hur ert flöde kan se ut?", CTA_P)
print("klart")
