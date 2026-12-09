// Golfklubbarnas utmaningar: bollen längs de fem, självtestet och scorekortet.
// Svaren finns bara i webbläsaren och skickas ingenstans.
(function () {
  var stilla = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fem = document.getElementById('fem'), rail = document.querySelector('.utm-rail');
  var avsnitt = [].slice.call(document.querySelectorAll('.utm'));
  var punkter = rail ? rail.querySelectorAll('li') : [];
  var namn = { 2: 'Stämmer', 1: 'Delvis', 0: 'Inte hos oss' };
  var svar = {};

  // Bollen följer läsningen genom de fem, och numret i bakgrunden rör sig lite långsammare än texten.
  function rulla() {
    if (!fem || !rail) return;
    var r = fem.getBoundingClientRect(), h = innerHeight;
    var p = Math.max(0, Math.min(1, (h * 0.5 - r.top) / r.height));
    rail.classList.toggle('syns', r.top < h * 0.6 && r.bottom > h * 0.4);
    rail.style.setProperty('--p', (p * 100).toFixed(1) + '%');
    avsnitt.forEach(function (a, i) {
      var ar = a.getBoundingClientRect();
      if (punkter[i]) punkter[i].classList.toggle('nu', ar.top < h * 0.5 && ar.bottom > h * 0.5);
      if (!stilla) {
        var nr = a.querySelector('.utm-nr');
        if (nr && ar.bottom > 0 && ar.top < h) nr.style.setProperty('--px', ((ar.top - h / 2) * -0.12).toFixed(1) + 'px');
      }
    });
  }
  var ram = null;
  addEventListener('scroll', function () { if (!ram) ram = requestAnimationFrame(function () { ram = null; rulla(); }); }, { passive: true });
  addEventListener('resize', rulla); rulla();

  // Bilder, mobilen och inläggen sätts i rörelse när de syns.
  var figurer = document.querySelectorAll('.utm-bild');
  if ('IntersectionObserver' in window && !stilla) {
    var syn = new IntersectionObserver(function (poster) {
      poster.forEach(function (p) { if (p.isIntersecting) { p.target.classList.add('syns'); syn.unobserve(p.target); } });
    }, { threshold: 0.3 });
    figurer.forEach(function (f) { syn.observe(f); });
  } else figurer.forEach(function (f) { f.classList.add('syns'); });

  // Mobilens skärmhöjd styr hur långt hålsidan rullar.
  var sk = document.querySelector('.utm-mobil .skarm');
  var skH = function () { if (sk) sk.style.setProperty('--skarmh', sk.clientHeight + 'px'); };
  addEventListener('resize', skH); skH();

  // Självtestet
  var summa = document.querySelector('.utm-summa'), besv = document.querySelector('.besvarade'), mejl = document.getElementById('utm-mejl');
  function uppdatera(nytt) {
    var antal = 0, helt = 0, delvis = 0, rader = [];
    for (var i = 1; i <= 5; i++) {
      var rad = document.querySelector('[data-rad="' + i + '"]'), cell = rad.querySelector('.s'), v = svar[i];
      if (v === undefined) { cell.textContent = '–'; cell.removeAttribute('data-v'); continue; }
      antal++; if (v === 2) helt++; if (v === 1) delvis++;
      cell.textContent = namn[v]; cell.setAttribute('data-v', v);
      rader.push(rad.cells[1].textContent + ': ' + namn[v]);
      if (nytt === i) { rad.classList.remove('ny'); void rad.offsetWidth; rad.classList.add('ny'); }
      if (punkter[i - 1]) punkter[i - 1].classList.add('svarad');
    }
    besv.textContent = antal + ' av 5 besvarade';
    if (!antal) summa.textContent = 'Svara på de fem frågorna ovan, så fylls kortet i här.';
    else if (antal < 5) summa.textContent = 'Ni har svarat på ' + antal + ' av 5. Kortet fylls i allt eftersom.';
    else if (helt + delvis === 0) summa.textContent = 'Ni känner inte igen er i någon av de fem. Då har ni kommit långt. Vi visar gärna ändå vad era hål kan bli.';
    else summa.textContent = 'Ni känner igen er i ' + (helt + delvis) + ' av 5' + (delvis ? ', varav ' + delvis + ' delvis' : '') + '. Där kan vi göra skillnad redan nästa säsong.';
    mejl.href = 'mailto:fore@tacada.se?subject=' + encodeURIComponent('Vårt scorekort') + '&body=' +
      encodeURIComponent('Hej TACADA!\n\nSå här ser det ut hos oss:\n' + rader.join('\n') + '\n\nKlubb:\nNamn:\nTelefon:\n');
  }
  document.querySelectorAll('.utm-test').forEach(function (f) {
    var q = +f.dataset.fraga, knappar = f.querySelectorAll('button');
    knappar.forEach(function (b) {
      b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () {
        var v = +b.dataset.svar, av = svar[q] === v;
        if (av) delete svar[q]; else svar[q] = v;
        knappar.forEach(function (k) { k.setAttribute('aria-pressed', !av && k === b ? 'true' : 'false'); });
        if (av && punkter[q - 1]) punkter[q - 1].classList.remove('svarad');
        uppdatera(av ? 0 : q);
      });
    });
  });
  document.querySelector('.borjaom').addEventListener('click', function () {
    svar = {};
    document.querySelectorAll('.utm-test button').forEach(function (k) { k.setAttribute('aria-pressed', 'false'); });
    punkter.forEach && [].forEach.call(punkter, function (p) { p.classList.remove('svarad'); });
    uppdatera(0);
  });
  uppdatera(0);

  // Kopiera länken
  var kop = document.getElementById('utm-kopiera'), klar = document.querySelector('.utm-kopierad');
  if (kop) kop.addEventListener('click', function () {
    var url = kop.dataset.url;
    var ok = function () { klar.textContent = 'Länken är kopierad.'; };
    var reserv = function () { klar.textContent = url; };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(ok, reserv); else reserv();
  });
})();
