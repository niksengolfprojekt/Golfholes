// Glasrikets GK – liten och fristående. Inga kakor.
(function () {
  document.documentElement.classList.add('js');
  var lugn = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  // QR-koden på teeskylten pekar på /banan/hal-NN/?q=hNN. Med besöksräknaren påslagen
  // registreras ett "QR-besök" med egenskapen q = hNN, och ?q= tas bort ur adressfältet.
  // Klick på sponsorns länk blir "Sponsorklick" med egenskapen hal = hNN.
  // Samma namn som sponsorrapporten läser (golfholes/statistik.py).
  try {
    var q = new URLSearchParams(location.search).get('q');
    if (q && /^h(0[1-9]|1[0-8])$/.test(q) && typeof window.plausible === 'function') {
      window.plausible('QR-besök', { props: { q: q } });
      history.replaceState(null, '', location.pathname + location.hash);
    }
    document.addEventListener('click', function (h) {
      var a = h.target.closest && h.target.closest('a[data-hal]');
      if (a && typeof window.plausible === 'function') window.plausible('Sponsorklick', { props: { hal: a.dataset.hal } });
    });
  } catch (e) { /* äldre webbläsare: inget räknas, sidan fungerar ändå */ }

  // Mobilmenyn stängs när man väljer en länk eller trycker Esc
  var meny = document.querySelector('.mobilmeny');
  if (meny) {
    meny.addEventListener('click', function (h) { if (h.target.tagName === 'A') meny.open = false; });
    document.addEventListener('keydown', function (h) { if (h.key === 'Escape') meny.open = false; });
  }

  // Startsidan: sidhuvudet är genomskinligt över entrébilden och blir fast när man skrollat förbi den
  var entre = document.querySelector('[data-entre]'), huvud = document.querySelector('.huvud');
  if (entre) {
    var bild = entre.querySelector('.entre-bild'), rot = document.documentElement, intro = document.querySelector('[data-intro]');
    var klar = function () { entre.classList.add('klar'); };
    var kula = function () {
      // Sigillets kristallkula öppnas: hålet i den blå sidan börjar i kulan och växer till hela skärmen
      if (!rot.classList.contains('kula') || !intro || intro.dataset.igang) { klar(); return; }
      intro.dataset.igang = '1';
      try { sessionStorage.setItem('kula', '1'); } catch (x) {}
      var sigill = intro.querySelector('img'), r = sigill.getBoundingClientRect();
      var cx = r.left + r.width * 0.5, cy = r.top + r.height * 0.408, r0 = r.width * 0.137;
      var maxR = Math.hypot(Math.max(cx, innerWidth - cx), Math.max(cy, innerHeight - cy)) + 2;
      intro.style.setProperty('--x', cx + 'px'); intro.style.setProperty('--y', cy + 'px');
      var t0 = performance.now(), fyll = 650, paus = 450, vaxa = 1500;
      var lugnt = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
      var steg = function (nu) {
        var t = nu - t0, rad;
        if (t < fyll) rad = r0 * lugnt(t / fyll);
        else if (t < fyll + paus) rad = r0;
        else {
          if (!intro.classList.contains('oppnar')) { intro.classList.add('oppnar'); klar(); }
          rad = r0 + (maxR - r0) * lugnt(Math.min(1, (t - fyll - paus) / vaxa));
        }
        intro.style.setProperty('--r', rad + 'px');
        if (t < fyll + paus + vaxa) requestAnimationFrame(steg);
        else { intro.remove(); rot.classList.add('oppen'); }
      };
      requestAnimationFrame(steg);
    };
    var start = function () { setTimeout(kula, rot.classList.contains('kula') ? 900 : 0); };
    if (intro) intro.addEventListener('click', function () { t0skip(); });
    var t0skip = function () { if (intro && intro.parentNode) { intro.remove(); rot.classList.add('oppen'); try { sessionStorage.setItem('kula', '1'); } catch (x) {} klar(); } };
    if (bild && !bild.complete) { var en = false, g = function () { if (!en) { en = true; start(); } }; bild.addEventListener('load', g); bild.addEventListener('error', g); setTimeout(g, 2500); } else start();
  }
  if (entre && huvud) {
    var lage = function () { huvud.classList.toggle('pa-bild', entre.getBoundingClientRect().bottom > huvud.offsetHeight + 1); };
    lage();
    window.addEventListener('scroll', lage, { passive: true });
    // Bilden glider lite långsammare än sidan när man skrollar (djupkänsla)
    var glas = entre.querySelector('[data-entre-glas]');
    if (glas && !lugn) {
      var ram = 0;
      window.addEventListener('scroll', function () {
        if (ram) return;
        ram = requestAnimationFrame(function () { ram = 0; var y = Math.min(window.scrollY, entre.offsetHeight); glas.style.setProperty('--djup', (y * 0.35) + 'px'); });
      }, { passive: true });
    }
    window.addEventListener('resize', lage);
  }

  // Årstiden styr bilderna: kartan och hålbilderna visas som banan ser ut just nu, efter datum.
  // Vinter december–februari, vår mars–maj, sommar juni–augusti, höst september–november
  // (Eric 2026-12-12: alla fyra årstider, vinter nu). ?arstid=var (osv.) visar en annan årstid under besöket,
  // och knapparna på hålsidorna gör samma sak.
  var arstid = ['vinter', 'vinter', 'var', 'var', 'var', 'sommar', 'sommar', 'sommar', 'host', 'host', 'host', 'vinter'][new Date().getMonth()];
  try {
    var vald = new URLSearchParams(location.search).get('arstid');
    if (/^(var|sommar|host|vinter)$/.test(vald || '')) sessionStorage.setItem('arstid', vald);
    arstid = sessionStorage.getItem('arstid') || arstid;
  } catch (e) { /* utan lagring: dagens årstid */ }
  document.documentElement.dataset.arstid = arstid;
  if (arstid !== 'sommar') {
    document.querySelectorAll('img[data-arstid-' + arstid + ']').forEach(function (img) {
      var s = img.getAttribute('data-arstid-' + arstid);
      if (img.hasAttribute('srcset')) img.srcset = s;
      img.src = s.split(' ')[0];
    });
    document.querySelectorAll('[data-arstid-text]').forEach(function (p) {
      var t = p.getAttribute('data-text-' + arstid);
      if (t) p.textContent = t;
    });
  }

  // Startsidan: kartan visar årstidens bild (laddas bara den som behövs)
  var karta = document.querySelector('[data-karta]');
  if (karta) {
    karta.querySelectorAll('[data-lager]').forEach(function (img) {
      var ratt = img.dataset.lager === arstid;
      if (ratt && img.dataset.src) {
        img.srcset = img.dataset.srcset; img.src = img.dataset.src;
        delete img.dataset.src;
      }
      img.classList.toggle('aktiv', ratt);
    });
    // Siffrorna tänds en efter en, hål 1 till 18, första gången kartan syns
    if (!lugn && 'IntersectionObserver' in window) {
      var o = new IntersectionObserver(function (e) {
        if (e[0].isIntersecting) { karta.classList.add('runda'); o.disconnect(); }
      }, { threshold: 0.4 });
      o.observe(karta);
    }
    var ruta2 = document.querySelector('[data-karta-hal]');
    var sponsorruta = document.querySelector('[data-sponsorruta]');
    var sponsorsida = document.querySelector('a[href*="halsponsorer"]');
    var visa = function (pin) {
      if (pin.classList.contains('vald')) return;
      karta.querySelectorAll('.pin.vald').forEach(function (p) { p.classList.remove('vald'); });
      pin.classList.add('vald');
      pin.visadTid = Date.now();
      var d = pin.dataset, bild = pin.getAttribute('data-bild-' + arstid) || d.bild;
      ruta2.innerHTML = '<div class="karta-kort">' + (bild ? '<img src="' + bild + '" alt="" width="96" height="120">' : '<span></span>') +
        '<div><p class="karta-kort-nr">' + d.nr + '</p><p class="karta-kort-fakta">Par ' + d.par + ' · ' + d.langd + ' m</p>' +
        (d.rubrik ? '<p class="karta-kort-rubrik">' + d.rubrik + '</p>' : '') +
        '<a class="pil" href="' + pin.getAttribute('href') + '">Gå till hål ' + d.nr + '</a></div></div>';
      // Rutan för hålsponsorn: loggan om den finns, annars namnet, annars en ledig plats
      if (sponsorruta) {
        var namn = d.sponsor, inne;
        if (namn) {
          inne = d.sponsorLogga ? '<img src="' + d.sponsorLogga + '" alt="' + namn + '">' : '<span class="sponsorruta-namn">' + namn + '</span>';
          if (d.sponsorUrl) inne = '<a href="' + d.sponsorUrl + '" rel="noopener" data-hal="h' + ('0' + d.nr).slice(-2) + '">' + inne + '</a>';
          sponsorruta.innerHTML = '<p class="sponsorruta-text">' + namn + '-hålet</p><div class="sponsorruta-logga">' + inne + '</div>';
        } else {
          sponsorruta.innerHTML = '<p class="sponsorruta-text">Hålsponsor</p><div class="sponsorruta-logga sponsorruta-ledig">' +
            '<a class="pil" href="' + (sponsorsida ? sponsorsida.getAttribute('href') : '/halsponsorer/') + '">Ge ert företag hål ' + d.nr + '</a></div>';
        }
        sponsorruta.hidden = false;
      }
    };
    // Inzoomning: tryck på ett hål så glider kartan in mot det; "Visa hela banan" eller Esc zoomar ut
    var ut = karta.querySelector('[data-karta-ut]');
    var zooma = function (pin) {
      if (!karta.querySelector('[data-karta-zoom]')) return;
      var x = parseFloat(pin.style.left), y = parseFloat(pin.style.top), s = window.innerWidth < 900 ? 2 : 2.2;
      var klamp = function (v, p) { return Math.max(-(100 - p) * (s - 1), Math.min(p * (s - 1), v)); };
      karta.style.setProperty('--zx', x + '%'); karta.style.setProperty('--zy', y + '%');
      karta.style.setProperty('--tx', klamp(50 - x, x) + '%'); karta.style.setProperty('--ty', klamp(50 - y, y) + '%');
      karta.style.setProperty('--s', s);
      karta.classList.add('zoomad');
      if (ut) ut.hidden = false;
    };
    var zoomaUt = function () {
      karta.classList.remove('zoomad');
      if (ut) ut.hidden = true;
    };
    if (ut) ut.addEventListener('click', zoomaUt);
    document.addEventListener('keydown', function (k) { if (k.key === 'Escape' && karta.classList.contains('zoomad')) zoomaUt(); });
    karta.querySelectorAll('.pin').forEach(function (pin) {
      pin.addEventListener('mouseenter', function () { if (matchMedia('(hover: hover)').matches) visa(pin); });
      pin.addEventListener('focus', function () { visa(pin); });
      pin.addEventListener('click', function (h) {
        // Första trycket visar hålet bredvid kartan, andra trycket går till hålets sida.
        // (Ett tryck på mobilen ger fokus och klick samtidigt – därför tidsgränsen.)
        if (!pin.classList.contains('vald') || Date.now() - pin.visadTid < 500 || !karta.classList.contains('zoomad') || pin !== karta.zoomPin) {
          h.preventDefault(); visa(pin); zooma(pin); karta.zoomPin = pin;
          if (window.innerWidth < 900) ruta2.scrollIntoView({ behavior: lugn ? 'auto' : 'smooth', block: 'nearest' });
        }
      });
    });
  }

  // Hål för hål: varje hålbild i raden får sin tur när raden kommer in i bild
  document.querySelectorAll('[data-hal-rad] li').forEach(function (li, i) { li.style.setProperty('--i', i); });

  // Delar som glider in när de kommer in i bild
  var delar = document.querySelectorAll('[data-visa]');
  if (!lugn && 'IntersectionObserver' in window) {
    var obs = new IntersectionObserver(function (e) {
      e.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('syns'); obs.unobserve(x.target); } });
    }, { rootMargin: '0px 0px -10% 0px' });
    delar.forEach(function (d) { obs.observe(d); });
  } else {
    delar.forEach(function (d) { d.classList.add('syns'); });
  }
})();

// Större text: knappen i topp-raden. Valet sparas i webbläsaren (inga kakor).
(function () {
  var rot = document.documentElement;
  document.querySelectorAll('[data-textstorlek]').forEach(function (k) {
    var satt = function () {
      var stor = rot.classList.contains('stor-text');
      k.setAttribute('aria-pressed', stor ? 'true' : 'false');
      k.textContent = stor ? 'Vanlig text' : 'Större text';
    };
    satt();
    k.addEventListener('click', function () {
      rot.classList.toggle('stor-text');
      try { localStorage.setItem('textstorlek', rot.classList.contains('stor-text') ? 'stor' : 'vanlig'); } catch (x) {}
      satt();
    });
  });

  // Hålsidan: knappar Vår/Sommar/Höst/Vinter. Den nya årstiden växer fram genom bilden (ljusa partier
  // först); formen står still eftersom det är samma hål. Lugnt läge eller utan WebGL: vanlig övertoning/direkt byte.
  var scen = document.querySelector('.arstid-scen'), val = document.querySelector('.arstidsval');
  if (scen && val) {
    var bild = scen.querySelector('img'), nu = document.documentElement.dataset.arstid || 'sommar', igang = false;
    var knappar = [].slice.call(val.querySelectorAll('button'));
    var markera = function () { knappar.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.val === nu)); }); };
    var adress = function (a) {   // minsta bilden som räcker för skärmen
      var lista = (bild.getAttribute('data-arstid-' + a) || '').split(',').map(function (x) {
        var d = x.trim().split(' '); return { u: d[0], w: parseInt(d[1], 10) || 0 };
      }).filter(function (x) { return x.u; }).sort(function (x, y) { return x.w - y.w; });
      var behov = bild.clientWidth * Math.min(window.devicePixelRatio || 1, 2);
      for (var i = 0; i < lista.length; i++) if (lista[i].w >= behov) return lista[i].u;
      return lista.length ? lista[lista.length - 1].u : null;
    };
    var satt = function (a) {
      var s = bild.getAttribute('data-arstid-' + a);
      if (bild.hasAttribute('srcset')) bild.srcset = s;
      bild.src = s.split(' ')[0];
    };
    var ladda = function (u) {
      return new Promise(function (ok, fel) { var im = new Image(); im.onload = function () { ok(im); }; im.onerror = fel; im.src = u; });
    };
    var morfa = function (fran, till, klar) {
      var c = document.createElement('canvas'), gl;
      c.className = 'arstid-duk'; c.setAttribute('aria-hidden', 'true');
      try { gl = c.getContext('webgl', { premultipliedAlpha: true, alpha: true }); } catch (x) { gl = null; }
      if (!gl) return false;
      var V = 'attribute vec2 p;varying vec2 uv;void main(){uv=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
      var F = 'precision highp float;uniform sampler2D a,b;uniform float t;varying vec2 uv;' +
        'vec3 pm(vec3 x){return mod(((x*34.)+1.)*x,289.);}' +
        'float sn(vec2 v){const vec4 C=vec4(.211324865405187,.366025403784439,-.577350269189626,.024390243902439);vec2 i=floor(v+dot(v,C.yy));vec2 x0=v-i+dot(i,C.xx);vec2 i1=(x0.x>x0.y)?vec2(1.,0.):vec2(0.,1.);vec4 x12=x0.xyxy+C.xxzz;x12.xy-=i1;i=mod(i,289.);vec3 p=pm(pm(i.y+vec3(0.,i1.y,1.))+i.x+vec3(0.,i1.x,1.));vec3 m=max(.5-vec3(dot(x0,x0),dot(x12.xy,x12.xy),dot(x12.zw,x12.zw)),0.);m=m*m;m=m*m;vec3 x=2.*fract(p*C.www)-1.;vec3 h=abs(x)-.5;vec3 ox=floor(x+.5);vec3 a0=x-ox;m*=1.79284291400159-.85373472095314*(a0*a0+h*h);vec3 g;g.x=a0.x*x0.x+h.x*x0.y;g.yz=a0.yz*x12.xz+h.yz*x12.yw;return 130.*dot(m,g);}' +
        'float fbm(vec2 v){float s=0.,am=.5;for(int i=0;i<5;i++){s+=am*sn(v);v*=2.;am*=.5;}return s;}' +
        'void main(){float ed=.14,sc=3.2;vec4 A=texture2D(a,uv),B=texture2D(b,uv);' +
        'float adj=t*(1.+2.*ed)-ed;float n=fbm(uv*vec2(sc*.4,sc)+vec2(0.,t*.6))*.5+.5;' +
        'n=smoothstep(0.,2.,(1.-length(B.rgb)*.6)+n);float m=1.-smoothstep(adj-ed,adj+ed,n);vec4 C=mix(A,B,m);' +
        'float glow=(1.-abs(m*2.-1.))*step(.001,t)*step(t,.999);' +
        'gl_FragColor=vec4((C.rgb+vec3(.85,.72,.45)*glow*.10)*C.a,C.a);}';
      var sh = function (typ, kod) { var o = gl.createShader(typ); gl.shaderSource(o, kod); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw 0; return o; };
      var pr;
      try { pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, V)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, F)); gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw 0; } catch (x) { return false; }
      gl.useProgram(pr);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
      var lp = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(lp); gl.vertexAttribPointer(lp, 2, gl.FLOAT, false, 0, 0);
      gl.uniform1i(gl.getUniformLocation(pr, 'a'), 0); gl.uniform1i(gl.getUniformLocation(pr, 'b'), 1);
      var ut = gl.getUniformLocation(pr, 't');
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
      [fran, till].forEach(function (im, i) {
        var x = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      });
      var d = Math.min(window.devicePixelRatio || 1, 2), r = bild.getBoundingClientRect(), s = scen.getBoundingClientRect();
      c.style.left = (r.left - s.left) + 'px'; c.style.top = (r.top - s.top) + 'px';
      c.style.width = r.width + 'px'; c.style.height = r.height + 'px';
      c.width = Math.round(r.width * d); c.height = Math.round(r.height * d);
      gl.viewport(0, 0, c.width, c.height);
      var rita = function (t) { gl.uniform1f(ut, t); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
      rita(0); scen.appendChild(c); bild.style.visibility = 'hidden';
      var start = performance.now(), TID = 1700;
      var mjuk = function (x) { return x < .5 ? 16 * x * x * x * x * x : 1 - Math.pow(-2 * x + 2, 5) / 2; };
      var steg = function () {
        var e = Math.min((performance.now() - start) / TID, 1); rita(mjuk(e));
        if (e < 1) return requestAnimationFrame(steg);
        klar(); bild.style.visibility = '';
        var lose = gl.getExtension('WEBGL_lose_context');
        requestAnimationFrame(function () { c.remove(); if (lose) lose.loseContext(); });
      };
      requestAnimationFrame(steg);
      return true;
    };
    var ga = function (a) {
      if (a === nu || igang || !bild.getAttribute('data-arstid-' + a)) return;
      var fore = nu; nu = a; markera();
      try { sessionStorage.setItem('arstid', a); } catch (x) {}
      var u1 = adress(fore), u2 = adress(a);
      var stilla = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (stilla || !u1 || !u2) return satt(a);
      igang = true;
      Promise.all([ladda(u1), ladda(u2)]).then(function (bilder) {
        var klar = function () { satt(a); igang = false; };
        if (!morfa(bilder[0], bilder[1], klar)) {   // utan WebGL: mjuk övertoning
          bild.style.transition = 'opacity .35s'; bild.style.opacity = 0;
          setTimeout(function () { klar(); bild.style.opacity = 1; }, 350);
        }
      }, function () { satt(a); igang = false; });
    };
    knappar.forEach(function (b) { b.addEventListener('click', function () { ga(b.dataset.val); }); });
    markera(); val.hidden = false;
  }
})();
