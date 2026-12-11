// TACADA – höjdkurvor (en kulle per yta) och sponsorkalkylatorn.
(function () {
  function ritaKurvor(c, del) {
    if (del === undefined) del = 1;
    var r = c.getBoundingClientRect(), d = window.devicePixelRatio || 1;
    if (!r.width || !r.height) return;
    c.width = r.width * d; c.height = r.height * d;
    var g = c.getContext('2d'); g.scale(d, d);
    var p = (c.dataset.kulle || '0.8,0.3').split(',').map(Number);
    var cx = p[0] * r.width, cy = p[1] * r.height;
    var max = Math.hypot(r.width, r.height) * 0.75, n = 22, fro = cx * 0.013 + cy * 0.007;
    for (var i = 1; i <= n; i++) {
      var rad = max * i / n;
      // del 0-1: varje kurva ritas runt, de inre först.
      var andel = Math.max(0, Math.min(1, del * 1.8 - (i - 1) / n * .8));
      if (andel <= 0) continue;
      g.beginPath();
      for (var a = 0; a <= (Math.PI * 2 + 0.01) * andel; a += 0.04) {
        var w = 1 + 0.09 * Math.sin(3 * a + fro + i * 0.15) + 0.05 * Math.sin(5 * a - fro * 1.7 + i * 0.1) + 0.03 * Math.sin(9 * a + i * 0.3);
        var x = cx + Math.cos(a) * rad * w * 1.25, y = cy + Math.sin(a) * rad * w * 0.8;
        if (a === 0) g.moveTo(x, y); else g.lineTo(x, y);
      }
      g.strokeStyle = 'rgba(243,237,226,' + (0.3 * (1 - i / (n + 4))) + ')';
      g.lineWidth = 1.1; g.stroke();
    }
  }
  function allaKurvor() { document.querySelectorAll('canvas.topo').forEach(function (c) { ritaKurvor(c); }); }
  var stilla = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Höjdkurvorna ritas fram inifrån och ut första gången ytan syns.
  if (!stilla && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (poster) {
      poster.forEach(function (p) {
        if (!p.isIntersecting) return;
        io.unobserve(p.target);
        var c = p.target, t0 = performance.now();
        (function steg(nu) {
          var t = Math.min(1, (nu - t0) / 3600);
          ritaKurvor(c, t);
          if (t < 1) requestAnimationFrame(steg);
        })(t0);
      });
    }, { threshold: .35 });
    document.querySelectorAll('canvas.topo').forEach(function (c) { ritaKurvor(c, 0); io.observe(c); });
  } else allaKurvor();

  // Rubriker, kort och listor glider in när de kommer in i bild.
  if (!stilla && 'IntersectionObserver' in window) {
    document.documentElement.classList.add('js-rorelse');
    var sel = '.sek .rubrikgrupp, .sek .del, .sek .vinster li, .sek .stilar li, .sek .klubbstilar li, .band > div, .sek .panel, .sek .referens, .sek .lank-pil';
    var iSikt = new IntersectionObserver(function (poster) {
      poster.forEach(function (p) { if (p.isIntersecting) { p.target.classList.add("syns"); iSikt.unobserve(p.target); } });
    }, { threshold: .12, rootMargin: '0px 0px -6% 0px' });
    document.querySelectorAll(sel).forEach(function (el) {
      var syskon = [].indexOf.call(el.parentNode.children, el);
      el.classList.add('avsloj'); el.style.transitionDelay = Math.min(syskon, 5) * 90 + 'ms';
      iSikt.observe(el);
    });
  }
  var t; window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(allaKurvor, 150); });

  // Årstidskortet: byt årstid med knapparna, rulla själv tills någon trycker.
  document.querySelectorAll('[data-arstider]').forEach(function (ram) {
    var bilder = ram.querySelectorAll('img'), knappar = ram.parentNode.querySelectorAll('.arstidsval button'), nu = 0, tid = null;
    var visa = function (i) {
      nu = i;
      bilder.forEach(function (b, j) { b.classList.toggle('vald', j === i); });
      knappar.forEach(function (k, j) { k.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
    };
    knappar.forEach(function (k, j) { k.addEventListener('click', function () { clearInterval(tid); tid = null; visa(j); }); });
    if (!stilla && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (p) {
        if (p[0].isIntersecting && tid === null && !ram.dataset.rord) { ram.dataset.rord = 1; tid = setInterval(function () { visa((nu + 1) % bilder.length); }, 2600); }
      }, { threshold: .5 }).observe(ram);
      knappar.forEach(function (k) { k.addEventListener('click', function () { ram.dataset.rord = 1; }); });
    }
  });

  var hal = document.getElementById('kalk-hal'), pris = document.getElementById('kalk-pris');
  if (hal && pris) {
    var kr = function (v) { return v.toLocaleString('sv-SE').replace(/ /g, ' ') + ' kr'; };
    var visa = function () {
      document.getElementById('kalk-hal-ut').textContent = hal.value;
      document.getElementById('kalk-pris-ut').textContent = kr(+pris.value);
      document.getElementById('kalk-summa').textContent = kr(hal.value * pris.value);
    };
    hal.addEventListener('input', visa); pris.addEventListener('input', visa); visa();
  }

  // Footer takeover: sidan lyfts undan och sidfoten fyller skärmen. Bara när sidfoten får plats.
  var fot = document.querySelector('.fot'), boka = document.querySelector('.bokaknapp');
  if (fot) {
    var passa = function () {
      fot.classList.remove('takeover');
      if (fot.offsetHeight <= window.innerHeight) fot.classList.add('takeover');
      lyft();
    };
    var lyft = function () {
      // Mät mot sidans nederkant: sidfoten står still under sidan medan den lyfts undan.
      var botten = document.querySelector('main').getBoundingClientRect().bottom;
      var f = Math.max(0, Math.min(1, (window.innerHeight - botten) / Math.min(fot.offsetHeight, window.innerHeight)));
      fot.style.setProperty('--f', stilla ? 1 : f.toFixed(3));
      // Dölj den fasta knappen när före/efter-kortet (med egen knapp) eller sidfoten syns.
      var hj = document.querySelector('.foreefter'), rh = hj && hj.getBoundingClientRect(), iHjalte = rh && rh.top < window.innerHeight * .5 && rh.bottom > window.innerHeight * .5;
      if (boka) boka.classList.toggle('gomd', f > .25 || !!iHjalte);
    };
    addEventListener('scroll', lyft, { passive: true });
    addEventListener('resize', passa);
    passa();
  }
})();
