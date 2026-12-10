"""Växjö GK live-presentation (Älmhults upplägg). python3 bygg.py -> index.html. Huvud/CSS/JS lånas från webb-kiladalen/src.html."""
import re, os
D = os.path.dirname(os.path.abspath(__file__))
K = open('/mnt/project-files/tacada/saljpitch/webb-kiladalen/src.html', encoding='utf-8').read()
head = K[:K.find('<section')]
tail = K[K.find('</div></div>\n<div id="kont">'):]
head = head.replace('<title>TACADA · Kiladalens GK</title>', '<title>TACADA · Växjö GK</title>')
head = re.sub(r'<meta name="claude:search"[^>]*>', '<meta name="claude:search" content="En kort säljpresentation i tio bilder för en golfklubb, som visas i helskärm och bläddras med piltangenter eller klick. Mörkgröna och elfenbensfärgade bilder, punkter som dyker upp en i taget, ett hålkort och en prissida.">', head)
LM = 'Underlag: Ortofoto och Markhöjdmodell ©Lantmäteriet, bearbetat, CC BY 4.0'
KL, KORT = 'Växjö Golfklubb', 'Växjö GK'
def hd(n, lj=False, extra=''):
    return f'<div class="hd{" lj" if lj else ""}"{extra}><span class="ord">{{{{ORD}}}}</span><span class="nr">{n:02d}</span></div>'

prob = ['Mycket av banans värde blir aldrig en intäkt.',
 'Hemsidan gör inte så mycket för sponsorerna som den skulle kunna.',
 'Det blir sällan tid att lägga ut bilder och nyheter.',
 'Tiden räcker sällan till för att utveckla sponsorsidan, så den blir ungefär som förra året.',
 'Loggan och färgerna ser olika ut på skylt, tröja och hemsida.']
saljer = [('Alla 18 hål, redo att säljas', 'En hålguide med varje hål i riktig form, längder och PRO:ns råd. Varje hål blir ett färdigt sponsorpaket: hålet bär företagets namn och loggan syns i hålguiden, på hemsidan och på skärmen i klubbhuset. Inlägg i klubbens kanaler och ett färdigt inlägg att dela själv och en egen tröja med hålet tryckt. Skylt vid tee och flagga på green finns som tillval.', 'Varje hål blir något ett företag vill sätta sitt namn på.'),
 ('Sponsormeny', '15–20 sätt att synas hos er, med kort förklaring och pris. Tas fram tillsammans med er.', 'Fler sätt för ett företag att vara med än en skylt.'),
 ('Säljstöd', 'Argument, svar på vanliga invändningar och hur paketen säljs in, steg för steg.', 'Fler kan hjälpa till att sälja. Det hänger inte på en eller två eldsjälar.'),
 ('Sammanställning efter säsongen', 'En rapport till varje sponsor om hur hålet har synts under året.', 'Ett konkret svar på ”Vad fick vi för pengarna?” när avtalet ska förnyas.')]
syns = [('Hemsida med banan i fokus', 'En hemsida där banan, hålen och sponsorerna står i centrum. Hosting och löpande uppdateringar ingår.', 'Sponsorerna syns där medlemmar och gäster faktiskt tittar.'),
 ('Grafisk profil och manual', 'Logga, färger och typsnitt samlade och formade efter banan, med en manual.', 'Skylt, tröja och hemsida ser ut som samma klubb. Stoltheten syns utåt.'),
 ('Kit för sociala medier', 'Färdiga inlägg och mallar i klubbens profil för hela säsongen.', 'Flödet blir av utan extra tid, och sponsorerna syns där.'),
 ('Drift, år 2 och 3', 'Hålguiden och hemsidan hålls igång, uppdateras och hostas.', 'Ni behöver inte tänka på teknik.')]
def kort(lst, start):
    return ''.join(f'<div class="vk steg"><em>{start+k:02d}</em><h3>{a}</h3><p>{b}</p><div class="vv"><span>Värdet</span>{c}</div></div>' for k, (a, b, c) in enumerate(lst))

S = []
S.append(f'''<section class="s" data-n="Omslag">
  <div class="fb kb"><img src="img/omslag.jpg" alt="Växjö GK:s bana ovanifrån"></div>
  <div class="hd lj"><span class="ord">{{{{ORD}}}}</span></div>
  <img class="a" style="--d:900;position:absolute;right:80px;top:40px;width:110px;z-index:3" src="img/logga.png" alt="Växjö GK logga">
  <div class="t lj" style="top:auto;bottom:110px;color:var(--e)">
    <span class="ey a" style="--d:0">{KL}</span>
    <h1 class="a" style="--d:150">Vi skapar värde<br>till varje hål.</h1>
    <p class="a" style="--d:400;color:#E8E1D3;max-width:640px">Och ger Växjö GK förutsättningarna att öka intäkterna från sponsorerna.</p>
  </div>
</section>''')
rows = ''.join(f'<button type="button" class="ig steg"><i></i><span>{a}</span></button>' for a in prob)
S.append(f'''<section class="s" data-n="Känner ni igen er?">
  {hd(2)}
  <div class="t" style="width:1440px;top:105px;gap:10px">
    <span class="ey a">Det som håller intäkterna tillbaka</span>
    <h2 class="a" style="--d:120;font-size:52px">Saker som klubbar upplever.</h2>
    <div class="igl">{rows}</div>
    <h3 class="steg" style="color:#5A4426;font-size:48px;margin-top:34px;text-align:center">Känns någon av dessa igen?</h3>
  </div>
</section>''')
S.append(f'''<section class="s mork" data-n="En fråga">
  <canvas class="topo" data-k="0.62,0.45"></canvas>
  {hd(3)}
  <div class="t" style="top:230px;width:1300px">
    <span class="ey a">En fråga</span>
    <h2 class="a" style="--d:150;font-size:56px;line-height:1.3">Tänk om ni hade ett enkelt sätt att öka intäkterna från sponsorerna, kunde visa varje sponsor vad pengarna ger och hade full koll internt på all intäkt i verksamheten.</h2>
    <h2 class="a" style="--d:1300;font-size:56px;color:var(--b);margin-top:28px">Vore det intressant för er?</h2>
  </div>
</section>''')
S.append(f'''<section class="s mork" data-n="Vi gör jobbet">
  <div class="fb kb"><img src="img/s09.jpg" alt="Hål vid Helgasjön ovanifrån"></div>
  {hd(4, True)}
  <div class="t lj" style="top:auto;bottom:120px;width:1440px">
    <span class="ey a">Det är här TACADA kommer in</span>
    <h2 class="a" style="--d:150;max-width:900px">Vi gör jobbet. Intäkterna stannar hos klubben.</h2>
    <p class="a" style="--d:400;max-width:820px">TACADA tar fram allt som behövs för att visa upp hålen och sälja dem. Ni godkänner, ni säljer och ni bestämmer priset.</p>
    <div class="a tre" style="--d:700"><div><em>Klubben</em>Skickar logga och scorekort.</div><div><em>Klubben</em>Godkänner allt innan det visas.</div><div><em>Klubben</em>Säljer hålen, med materialet som stöd.</div></div>
  </div>
</section>''')
S.append(f'''<section class="s" data-n="Er bana och ett räkneexempel">
  {hd(5, extra=' style="right:800px"')}
  <div class="t" style="width:700px">
    <span class="ey a">{KL} · Araby</span>
    <h2 class="a" style="--d:120">Arton hål. Arton chanser att synas.</h2>
    <p class="a" style="--d:260">Park och skog vid Helgasjön, några minuter från Växjö centrum. Arton hål som slutar över vassviken in mot klubbhuset.</p>
    <div class="rk a" style="--d:500">
      <div><span>10 000 kr per hål</span><b><i data-rakna="180000">180 000</i> kr/år</b></div>
      <div><span>20 000 kr per hål</span><b><i data-rakna="360000">360 000</i> kr/år</b></div>
      <div><span>25 000 kr per hål</span><b><i data-rakna="450000">450 000</i> kr/år</b></div>
    </div>
    <p class="liten a" style="--d:700;font-size:13px;font-style:italic">Om alla 18 hål är sålda. Räkneexempel, inget löfte om försäljning eller pris. Klubben sätter priset och behåller intäkten. Exklusive moms.</p>
  </div>
  <div class="hb kb" style="width:720px"><img src="img/oversikt.jpg" alt="Växjö GK:s bana ovanifrån med hålnummer och scorekort"></div>
  <span class="kalla lj" style="left:auto;right:20px">{LM}</span>
</section>''')
S.append(f'''<section class="s mork" data-n="Nordvik-hålet">
  <canvas class="topo" data-k="0.3,0.5"></canvas>
  {hd(6, extra=' style="left:820px"')}
  <div class="kb" style="position:absolute;left:60px;top:40px;width:660px;height:820px;overflow:hidden"><img src="img/kort.jpg" alt="Hålkort för hål 18 med sponsorplakett" style="width:100%;height:100%;object-fit:contain"></div>
  <div class="t" style="left:820px;width:700px;top:140px">
    <span class="ey a">{KL} · Hål 18</span>
    <h2 class="a" style="--d:120">Nordvik-hålet.</h2>
    <p class="a" style="--d:260">Banans svåraste hål bär ett företags namn. Index 1, utslag över vassviken och sista inspelet mot klubbhuset.</p>
    <div class="sx2 a" style="--d:450"><div><span>På banan</span>Hålets namn på skylten vid tee, med hålbild, logga och QR-kod. Skylten är ett tillval.</div><div><span>I klubbens kanaler</span>Logga i hålguiden, på hemsidan och på skärmen i klubbhuset. Inlägg under säsongen.</div><div><span>Efter säsongen</span>En sammanställning av hur hålet har synts.</div></div>
    <p class="liten a" style="--d:700">Nordvik är ett påhittat exempel. Längder ungefärliga tills klubben bekräftat scorekortet.</p>
  </div>
  <span class="kalla">{LM}</span>
</section>''')
S.append(f'''<section class="s" data-n="Det som säljer hålen">
  {hd(7)}
  <div class="t" style="width:1440px;top:130px;gap:16px">
    <span class="ey a">Det här ingår · 1 av 2</span>
    <h2 class="a" style="--d:120">Det som säljer hålen.</h2>
    <div class="vks forsta">{kort(saljer, 1)}</div>
  </div>
</section>''')
S.append(f'''<section class="s sand" data-n="Det som får klubben att synas">
  {hd(8)}
  <div class="t" style="width:1440px;top:130px;gap:16px">
    <span class="ey a">Det här ingår · 2 av 2</span>
    <h2 class="a" style="--d:120">Det som får klubben att synas.</h2>
    <div class="vks">{kort(syns, 5)}</div>
  </div>
</section>''')
pr = K.split('<section')[19]
pr = '<section' + pr[:pr.rfind('</section>') + 10]
pr = pr.replace('<span class="nr">19</span>', '<span class="nr">09</span>').replace('<span>Sponsormeny och sammanställning</span><strong>ingår</strong>', '<span>Sponsormeny, säljstöd och sammanställning</span><strong>ingår</strong>').replace('<span>Hålguide för alla hål, år 1</span><strong>79 990 kr</strong>','<span>Hålguide och sponsorhål, år 1</span><strong>109 990 kr</strong>').replace('244 945','214 945').replace('144 955','114 955').replace('<span>Hemsida med banan i fokus</span><strong>39 990 kr</strong>','<span>Hemsida med banan i fokus</span><strong class="gratis">Kostnadsfritt</strong>').replace('<span>Grafisk profil och manual</span><strong>24 990 kr</strong>','<span>Grafisk profil och manual</span><strong class="gratis">Kostnadsfritt</strong>').replace('<span>Kit för sociala medier</span><strong>19 995 kr</strong>','<span>Kit för sociala medier</span><strong>24 975 kr</strong>')
S.append(pr)
S.append(f'''<section class="s mork" data-n="Nästa steg">
  <div class="fb kb"><img src="img/slut.jpg" alt="Banan vid klubbhuset ovanifrån"></div>
  {hd(10, True)}
  <div class="t lj" style="width:1440px;top:250px">
    <span class="ey a">Nästa steg</span>
    <h2 class="a" style="--d:120">Vill ni att vi tar fram fler hål åt er?</h2>
    <div class="a" style="--d:400;display:grid;grid-template-columns:repeat(3,1fr);gap:40px;margin-top:60px">
      <div style="border-top:1px solid var(--b);padding-top:20px"><span class="ey">01</span><h3 style="margin:30px 0 10px">Ett samtal</h3><p style="font-size:19px">Ni pekar ut hålen ni vill se.</p></div>
      <div style="border-top:1px solid var(--b);padding-top:20px"><span class="ey">02</span><h3 style="margin:30px 0 10px">Era hål</h3><p style="font-size:19px">Vi tar fram dem i samma stil som hål 18.</p></div>
      <div style="border-top:1px solid var(--b);padding-top:20px"><span class="ey">03</span><h3 style="margin:30px 0 10px">Ert beslut</h3><p style="font-size:19px">Ni ser dem i mobilen, på skylten och på skärmen. Sedan bestämmer ni.</p></div>
    </div>
  </div>
  <div class="a" style="--d:800;position:absolute;left:80px;right:80px;bottom:70px;display:flex;justify-content:space-between;align-items:end;color:var(--e);z-index:2"><span style="width:180px">{{{{ORD}}}}</span><span style="font-size:17px;letter-spacing:.1em">tacada.se</span></div>
</section>''')
head = head.replace('<h1>Kiladalens GK</h1>', '<h1>Växjö GK</h1>').replace('<p>21 bilder.', '<p>10 bilder. Punkterna kommer fram en i taget.')
src = head + '\n'.join(S) + '\n' + tail
css = '''
.steg{opacity:0;transform:translateY(18px);transition:opacity .6s ease,transform .6s cubic-bezier(.2,.7,.2,1)}
.steg.syn{opacity:1;transform:none}
.igl{display:grid;border-top:1px solid var(--l);margin-top:14px}
.ig{display:grid;grid-template-columns:34px 1fr;gap:22px;align-items:start;text-align:left;background:none;border:0;border-bottom:1px solid var(--l);padding:24px 0;cursor:pointer;font:400 34px/1.3 Marcellus,serif;color:var(--g)}
.ig b{display:block;font:400 28px Marcellus,serif;color:var(--g);margin-bottom:2px}
.ig i{width:26px;height:26px;border:1.5px solid var(--g);border-radius:4px;margin-top:7px;position:relative;transition:background .25s}
.ig.val i{background:var(--g)}
.ig.val i::after{content:"";position:absolute;left:8px;top:2px;width:7px;height:14px;border:solid var(--e);border-width:0 2px 2px 0;transform:rotate(45deg)}
.pris strong.gratis{color:var(--mb);font-weight:600}
.tre{display:grid;grid-template-columns:repeat(3,1fr);gap:30px;margin-top:30px}
.tre div{border-top:1px solid var(--b);padding-top:16px;font-size:19px;color:var(--e)}
.tre em{display:block;font-style:normal;font-size:12px;font-weight:600;letter-spacing:.22em;text-transform:uppercase;color:var(--b);margin-bottom:8px}
.rk{display:grid;border-top:1px solid var(--l);margin-top:24px}
.rk div{display:flex;justify-content:space-between;align-items:baseline;padding:16px 0;border-bottom:1px solid var(--l);font-size:19px}
.rk b{font:400 38px Marcellus,serif;color:var(--g)}.rk b i{font-style:normal}
.sx2{display:grid;border-top:1px solid rgba(243,237,226,.2)}
.sx2 div{padding:16px 0;border-bottom:1px solid rgba(243,237,226,.2);font-size:19px;color:var(--pg);line-height:1.45}
.sx2 span{display:block;font-size:12px;font-weight:600;letter-spacing:.22em;text-transform:uppercase;color:var(--b);margin-bottom:6px}
.vks{display:grid;grid-template-columns:repeat(4,1fr);gap:26px;margin-top:20px}
.vks.forsta{grid-template-columns:1.9fr 1fr 1fr 1fr}
.vks.forsta .vk:first-child p{font-size:18px;line-height:1.5}
.vk{background:var(--e);border-top:3px solid var(--g);padding:26px 26px 28px;display:flex;flex-direction:column;gap:12px;box-shadow:0 16px 40px rgba(41,45,40,.08);min-height:430px}
.s:not(.sand) .vk{background:#FBF8F2}
.vk em{font-style:normal;font-size:14px;font-weight:600;letter-spacing:.14em;color:var(--b)}
.vk h3{font-size:28px}
.vk p{font-size:20px;line-height:1.5;color:var(--k)}
.vv{margin-top:auto;border-top:1px solid var(--l);padding-top:16px;font:400 22px/1.35 Marcellus,serif;color:var(--g)}
.vv span{display:block;font:600 12px Inter,sans-serif;letter-spacing:.22em;text-transform:uppercase;color:var(--mb);margin-bottom:8px}
'''
src = src.replace('</style>', css + '</style>', 1)
# stegvis visning: nästa klick visar nästa punkt innan bilden byts
src = src.replace("const fram=()=>visa(i+1),bak=()=>visa(i-1);",
  "const fram=()=>{const h=S[i].querySelector('.steg:not(.syn)');if(h){h.classList.add('syn');return}visa(i+1)},bak=()=>{const j=i-1;visa(j);if(S[j])S[j].querySelectorAll('.steg').forEach(x=>x.classList.add('syn'))};")
src = src.replace("S[i].classList.remove('on');i=n;", "S[i].classList.remove('on');i=n;S[i].querySelectorAll('.steg').forEach(x=>x.classList.remove('syn'));")
src = src.replace("document.querySelectorAll('.kr').forEach(", "document.querySelectorAll('.ig').forEach(b=>b.addEventListener('click',()=>{if(b.classList.contains('syn'))b.classList.toggle('val')}));document.querySelectorAll('.kr').forEach(")
src = src.replace('1 / 21', '1 / 10')
# ordmärke
o = open('/home/user/Golfholes/hemsida/mallar/ordmarke.svg', encoding='utf-8').read()
o = re.sub(r'<title>.*?</title>', '', o)
vb = re.search(r'viewBox="([^"]+)"', o).group(1)
inner = re.sub(r'^.*?<svg[^>]*>|</svg>\s*$', '', o, flags=re.S)
src = src.replace('<div id="prog">', f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="ord" viewBox="{vb}">{inner}</symbol></svg><div id="prog">', 1)
w, h = vb.split()[2:]
src = src.replace('{{ORD}}', f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="TACADA" fill="currentColor"><use href="#ord"/></svg>')
assert '{{' not in src, re.findall(r'\{\{\w+', src)
open(os.path.join(D, 'index.html'), 'w', encoding='utf-8').write(src)
print(len(src), src.count('<section'))
