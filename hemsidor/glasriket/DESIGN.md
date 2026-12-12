# Glasrikets GK – designfil

**Idé:** Glaskulan öppnas. Sidan börjar med banan i ett glasklot mot nattblått, samma klot som i klubbens sigill
"Småland", och klotet vidgas till hela skärmen: glaset i Glasriket och skogen i Fylleryd i en och samma rörelse. Sedan hela banan ovanifrån i dagens årstid,
där varje hål går att zooma in på (Eric 2026-10-30: toppen ska andas kvalitet, Småland och skogsbana, stolthet för
medlemmar och lust för gäster; banöversikten i avsnitt 2).

Registrerad i `hemsidor/designregister.yaml` (riktning `arstiderna`, toppbild `glaskula`).

## Typsnitt (klubbens profil "Glas och skog")
- Rubriker och siffror: Spectral 400/500. Brödtext och knappar: Hanken Grotesk 400–600.
- Fem storlekar på startsidan: display `clamp(46px, 8vw, 112px)`, rubrik
  `clamp(34px, 4.6vw, 60px)`, ingress 21 px, brödtext 17 px, liten 13–15 px. Inget under 13 px.
- Inga små versaler med spärrning ovanför rubriker. Rubriker balanseras (`text-wrap: balance`).

## Färger
| Roll | Färg |
|---|---|
| Sidans botten | dimma `#EEF3EC` |
| Kartans botten (samma som banöversiktens papper) | `#FBF2ED` |
| Text, mörka ytor | natt `#10202E`, djup `#1D4756` |
| Glas (detaljer) | is `#9CC9C3` |
| Knapp och vald hålsiffra | glöd `#D9A441` |

## Startsidan, avsnitt för avsnitt
0. **Öppningen (Eric 2026-12-11):** första besöket per flik börjar på en djupglasblå sida med bara sigillet.
   Kristallkulan fylls med banan och växer till entrén. Hoppas över vid klick och vid `prefers-reduced-motion`.
1. **Entrén (helskärm, Eric 2026-10-31, låst 2026-11-01):** kulan öppnas till helbild, ett ljusskimmer drar genom
   glaset och bilden glider långsammare än sidan. Rubriken "Välkommen till Glasriket" (Eric 2026-12-12: ödmjuk, familjär, inbjudande ton, inte högtravande), ingressen om
   björkarna, "Boka starttid" och "Se banan". Ingen "Välkommen hem"-rad (struken), ingen versalrad, inga
   textskuggor. Bilden byts mot klubbens eget foto i `forbered.py` (STAMNINGSBILD).
2. **Banan:** rubrik, en mening som byts efter årstid och "Se alla 18 hål" bredvid kartan. Siffrorna tänds en
   efter en (hål 1–18) direkt, så att man förstår att de går att trycka på. Tryck på ett hål: hålbilden (samma årstid),
   par, längd och rubrik visas under knapparna; andra trycket går till hålet. Under hålet en ruta för hålsponsorns logga.
   Tryck zoomar kartan in på hålet ("Visa hela banan" eller Esc zoomar ut). På mobil: rubrik, karta, sedan hålet.
3. **Alla arton hål:** en rad hålkort att svepa i sidled. Ett avsnitt med hål i ögonhöjd väntar tills alla
   18 hål har en sådan vy (Eric 2026-10-27); CSS-klasserna `signatur`/`sig-*` finns kvar för det.
4. **Naturen:** bilden går ut i kanten, kort text om Fylleryd.
5. **Vägar in:** greenfee, medlemskap, hålsponsor – ytor utan ramar.
6. **Hitta hit** med öppettider.

## Årstider
- Efter datum i `site.js`: vinter december–februari, vår mars–maj, sommar juni–augusti, höst september–november (Eric 2026-12-12: alla fyra årstider, vinter nu; ersätter "ingen vinterbana" från 2026-11-01).
- Hålsidorna har knappar Vår/Sommar/Höst/Vinter under hålbilden. Den nya årstiden växer fram genom bilden (WebGL, ljusa partier först, ~1,7 s); formen står still. Lugnt läge: direkt byte, utan WebGL: kort övertoning. Valet följer med resten av besöket.
- Hålbilderna är stil B "ritad" (Eric 2026-12-12) i `klubbar/glasriket/halbilder/hal-NN-malad.webp`; stil A finns i git och i `/mnt/project-files/glasriket/halbilder-stil-a/`. Hål 2: hindret mitt på är ett vattenhinder med liggande granitstolpar, ingen bäck.
- Byts av skriptet: kartan, hålbilderna på alla sidor och kartans ingress. Utan skript syns sommaren.
- Granskning: lägg till `?arstid=var|sommar|host|vinter` i adressen; valet gäller resten av besöket.
- Hålbilderna färgas om i koden (`arstid.py`): varje pixel behåller plats och ljushet, bara kulören byts efter
  vad den är (gräs, barrträd, lövträd, sand). Tees, prickar och flagga lämnas orörda. Formen ändras aldrig.

## Rörelse
Bara transform och opacitet. Rubriken stiger in vid laddning, toppbilden zoomar sakta ut, delarna glider in när
de syns. Allt stängs av med `prefers-reduced-motion`.

## Bilder
Bara riktiga hål och riktiga vyer. Kartan och hålbilderna bygger på Lantmäteriets data; ytan är målad, formen
aldrig ändrad. Inga personer. Lantmäteriet-raden står i sidfoten. Ingen AI-rad eller "visualiseringar"-rad någonstans.

## Historik
- v1 standardmall – fälld i mätt kontroll.
- v2 flygfilm över hål 14 med nedräkning – filmen fälld av Eric (för låg kvalitet), nedräkningen behölls.
- v3 (2026-10-25) stämningsbild, årstid efter datum, sponsorruta. Nedräkningen borttagen samma kväll.
- Förslag 2 (2026-10-27): banan som toppbild, svepbar rad med alla hål, nya säljtexter. Stämningsfotot finns kvar i forbered.py men används inte på startsidan.
- 2026-10-29: inzoomning på hålet och hålen i raden som växer fram ett i taget.
- 2026-10-30 (Eric): ny entré överst. Första försöket (helbild, versalrad, två knappar) fälldes i smakgranskningen som
  standardmall; ersatt av glaskulan. Banöversikten flyttad till avsnitt 2.
- 2026-10-31 (Eric: hero som täcker hela skärmen, med effekt): glaskulan öppnas till helbild i stället för att stå kvar.

## Logga (Eric 2026-12-12)
- Startsidan: hela sigillet i originalfärg (mörk-botten-versionen på en nattblå skiva), stort uppe till vänster
  över entrén (`.marke-sigill`, 92 px mobil, 128 px dator). Inget litet vitt sigill i entrén.
- Överallt annars i sidhuvudet: bara bägaren och bollen, utan ringen (`img/symbol-ljus-*.png`), eftersom ringens
  text inte går att läsa i liten storlek. Sidfoten behåller hela sigillet (96 px).
- Källfiler: `/mnt/project-files/glasriket/logo-fornyad/sigill/smaland/`.

## Läget 2026-12-11/12
- Allt innehåll från gamla glasriketsgk.se (97 sidor, 340 nyheter, arkivfiler) finns med; menyn ligger i
  `innehall/struktur.yaml` och följer den gamla strukturen med flit (äldre medlemmar hittar).
- Toppraden: banstatus, telefon och knappen "Större text"; brödtext 18 px.
- Alla sponsorloggor i en färg, ljusa på mörka plattor (`bygg.enfargslogga`).
- Hålkorten är nattblå plattor; `_frilagg` i `bygg.py` tar bort inbakad bakgrund i målade hålbilder.
- Seniorgolf är en egen stor ruta bland vägarna in på startsidan.
- Länken till de gamla hålfilmerna på YouTube är borttagen tills nya filmer finns.
- Profilfärger: Djupglas, Sand, Glöd, Skog (sponsorband).
