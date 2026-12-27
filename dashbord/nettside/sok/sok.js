/* Søket på okologiskitall.no/sok/.
   Søkeregisteret (sok.json, laget av dashbord/skript/lag_sok.py) hentes når siden åpnes, og selve søket
   skjer her i nettleseren. Treffene deles inn i statistikk, publikasjoner, nyheter og arrangementer.
   Søkeordene og valgt del ligger i adressen (?q=gulrot&vis=publikasjoner), så et søk kan deles som lenke.

   Slik regnes et treff:
   - Alle ordene i søket må finnes i posten (i tittel, navn, omtale eller opplysningene om den).
   - Bokstavene brettes før sammenligning: ø → o, å → a, æ → ae, og aksenter fjernes. «okologisk» finner
     «økologisk», og «gulrøtter» finner «gulrot».
   - Et ord teller mest når det står alene eller med en vanlig endelse («potet», «potetene»), mindre som
     del av et sammensatt ord («settepotet», «potetdyrking»). Treff i tittelen teller mer enn treff i omtalen.
   - Finnes ikke ordet slik det er skrevet, prøves det uten endelsen («poteter» → «potet»). */
(function () {
  'use strict';

  function alle(velger, rot) { return Array.prototype.slice.call((rot || document).querySelectorAll(velger)); }
  function snu(s) { return s.split('').reverse().join(''); }

  // Kontaktadressen settes sammen i nettleseren, så den ikke står i klartekst i HTML-koden.
  alle('.oko-epost[data-a][data-b]').forEach(function (el) {
    var adresse = snu(el.getAttribute('data-a')) + String.fromCharCode(64) + snu(el.getAttribute('data-b'));
    var lenke = document.createElement('a');
    lenke.className = 'oko-lenke';
    lenke.href = 'mai' + 'lto:' + adresse;
    lenke.textContent = adresse;
    el.textContent = '';
    el.appendChild(lenke);
  });

  var rot = document.getElementById('sok');
  if (!rot) return;
  var $ = function (id) { return document.getElementById(id); };
  var felt = $('sok-q');
  var grupperEl = $('sok-grupper');
  var statusEl = $('sok-status');
  var treffEl = $('sok-treff');
  var startEl = $('sok-start');
  var forslagEl = $('sok-forslag');

  var GRUPPER = [
    { id: 'statistikk', navn: 'Statistikk', alle: 'i statistikken' },
    { id: 'publikasjoner', navn: 'Publikasjoner', alle: 'blant publikasjonene' },
    { id: 'nyheter', navn: 'Nyheter', alle: 'blant nyhetene' },
    { id: 'arrangementer', navn: 'Arrangementer', alle: 'blant arrangementene' }
  ];
  var FORSLAG = ['gulrot', 'melk', 'tilskudd', 'Trøndelag', 'omlegging', 'jordhelse'];
  var FORST = 5;        // treff per del når alle delene vises
  var STEG = 30;        // treff om gangen når én del er valgt
  var MAKS_TEKST = 300; // lengre tekster vises som et utdrag rundt første treff
  var SLAG = { fane: 'Fane', nokkeltall: 'Nøkkeltall', figur: 'Figur', tekst: 'Tekst' };

  var IKON_UT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" ' +
    'stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 17 17 7"/><path d="M8 7h9v9"/></svg>';
  var IKON_KALENDER = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" ' +
    'stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="16" rx="2"/>' +
    '<path d="M3 10h18"/><path d="M8 3v4"/><path d="M16 3v4"/></svg>';

  var tilstand = { q: '', vis: '' };
  var poster = null;     // registeret, når det er hentet
  var feilet = false;
  var grense = STEG;

  // ---------- bretting av bokstaver og oppdeling i ord ----------
  var ERSTATT = { 'æ': 'ae', 'ø': 'o', 'å': 'a', 'ð': 'd', 'þ': 'th', 'ß': 'ss', 'œ': 'oe', 'đ': 'd', 'ł': 'l', 'ı': 'i' };
  var AKSENTER = /[\u0300-\u036f]/g;
  function brettTegn(c) {
    c = c.toLowerCase();
    if (c.charCodeAt(0) < 128) return c;
    var e = ERSTATT[c];
    if (e !== undefined) return e;
    return c.normalize ? c.normalize('NFD').replace(AKSENTER, '') : c;
  }
  /* Gir teksten brettet, og for hvert tegn i den brettede teksten hvor i den opprinnelige teksten det kom fra
     (æ blir to tegn, aksenter blir borte), så treffene kan merkes i teksten slik den er skrevet. */
  function brett(s, medKart) {
    var ut = '';
    var kart = medKart ? [] : null;
    for (var i = 0; i < s.length; i++) {
      var e = brettTegn(s.charAt(i));
      ut += e;
      if (kart) for (var j = 0; j < e.length; j++) kart.push(i);
    }
    return kart ? { t: ut, kart: kart } : ut;
  }
  var ORD, SKILLE;
  try {
    ORD = new RegExp('[\\p{L}\\p{N}]+', 'gu');
    SKILLE = new RegExp('[^\\p{L}\\p{N}]+', 'u');
  } catch (e) {   // eldre nettlesere uten \p{…}
    ORD = /[a-z0-9\u00c0-\u024f]+/g;
    SKILLE = /[^a-z0-9\u00c0-\u024f]+/;
  }
  function ordene(brettet) { return brettet.split(SKILLE).filter(Boolean); }

  // Språkene en publikasjon kan være på (samme liste som SPRAAK i lag_bibliotek.py). Norsk vises uten merke.
  var SPRAK_NAVN = { en: 'engelsk', sv: 'svensk', da: 'dansk', fi: 'finsk', is: 'islandsk', de: 'tysk',
                     nl: 'nederlandsk', fr: 'fransk' };

  // Vanlige endelser. «potetene» regnes som ordet «potet»; «potetdyrking» er et sammensatt ord.
  var ENDELSE = /^(e|en|et|er|ene|a|ar|ane|s|r|n|t|ne|es|ens|ets|enes|ers|ns)$/;
  var AV_MED = ['ene', 'ane', 'er', 'ar', 'en', 'et', 'a', 'e', 's'];
  function stamme(w) {
    if (w.length < 5 || /\d/.test(w)) return '';
    for (var i = 0; i < AV_MED.length; i++) {
      var e = AV_MED[i];
      if (w.length - e.length >= 3 && w.slice(-e.length) === e) {
        var s = w.slice(0, -e.length);
        // «gulrøtter» → «gulrott» → «gulrot»
        if (s.length > 4 && s.charAt(s.length - 1) === s.charAt(s.length - 2)) s = s.slice(0, -1);
        return s;
      }
    }
    return '';
  }

  /* Hvor godt ordet w passer med ordet o i teksten:
       1     samme ord, med eller uten endelse («bær», «bærene»)
       0,6   siste ledd i et sammensatt ord («jordbær» – et slags bær)
       0,35  første ledd i et sammensatt ord («bærbusk», men også «bærekraft»)
       0,25  inne i et lengre ord
     Tallene er valgt slik at ordet alene i omtalen teller mer enn ordet som første ledd i en tittel.
     Returnerer også hvor i o treffet står, til merkingen. */
  function passer(o, w) {
    var n = w.length;
    if (o.length < n) return null;
    if (o === w) return { k: 1, fra: 0 };
    if (n < 2) return null;                      // ett tegn må stå alene («5» skal ikke treffe «59»)
    var i = o.indexOf(w);
    if (i < 0) return null;
    if (i === 0) return { k: ENDELSE.test(o.slice(n)) ? 1 : 0.35, fra: 0 };
    if (n < 4) return null;                      // korte ord («egg») skal ikke treffe inne i «omlegging»
    var siste = o.lastIndexOf(w);
    var rest = o.slice(siste + n);
    if (!rest || ENDELSE.test(rest)) return { k: 0.6, fra: siste };   // «kumelk», «kumelken»
    return n >= 5 ? { k: 0.25, fra: i } : null;
  }
  function kvalitet(ord, w) {
    var best = 0;
    for (var j = 0; j < ord.length; j++) {
      var p = passer(ord[j], w);
      if (p && p.k > best) { best = p.k; if (best === 1) break; }
    }
    return best;
  }

  // ---------- registeret ----------
  function tekstfelter(p) {
    var f = [[p.tittel, 4]];
    if (p.oversatt) f.push([p.oversatt, 3.5]);
    if (p.gruppe === 'statistikk') {
      // Navnet på fanen er ikke med for kortene: «marked» skal gi fanen Marked, ikke alle figurene i den.
      // Fanens egen tekst er bare en liste over figurene, og de har sine egne poster.
      if (p.navn) f.push([p.navn.join(' · '), 3.5]);
      if (p.tekst && p.slag !== 'fane') f.push([p.tekst, 1.5]);
      if (p.kilder) f.push([p.kilder.join(' · '), 1.5]);
      if (p.mer) f.push([p.mer, 0.75]);
    } else if (p.gruppe === 'publikasjoner') {
      f.push([p.tekst, 1.5]);
      f.push([[p.forfattere, p.utgiver, p.aar].filter(Boolean).join(' · '), 2]);
      f.push([[p.kategori, p.underkategori].concat(p.tema || []).join(' · '), 1.5]);
      f.push([p.vert, 0.75]);
    } else if (p.gruppe === 'nyheter') {
      f.push([p.tekst, 1.5]);
      f.push([[p.kilde, p.avsender, p.omrade, p.tema, p.naar].join(' · '), 1.5]);
    } else {
      if (p.tekst) f.push([p.tekst, 1.5]);
      f.push([[p.arrangor, p.sted, p.format, p.omrade, p.naar, p.avsender].join(' · '), 2]);
    }
    return f.map(function (x) {
      var t = brett(String(x[0] || ''));
      return { t: t, ord: ordene(t), v: x[1] };
    });
  }

  function idag() {
    try {
      return new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Oslo', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
    } catch (e) {
      var d = new Date();
      return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
    }
  }

  function taImot(data) {
    var dagens = idag();
    poster = (data.poster || []).filter(function (p) {
      // Arrangementer som er holdt, tas bort her også – siden bygges ikke på nytt hver dag.
      return p && p.tittel && !(p.gruppe === 'arrangementer' && p.til < dagens);
    });
    poster.forEach(function (p, i) { p._nr = i; p._f = tekstfelter(p); });
  }

  // ---------- søket ----------
  function lesSporsmaal(q) {
    var brettet = brett(q);
    var ord = ordene(brettet).slice(0, 8).map(function (w) { return { w: w, s: stamme(w) }; });
    return { ord: ord, frase: ord.length > 1 ? ord.map(function (o) { return o.w; }).join(' ') : '' };
  }

  function poengForOrd(p, w) {
    var best = 0;
    for (var i = 0; i < p._f.length; i++) {
      var f = p._f[i];
      if (f.t.indexOf(w) < 0) continue;
      var k = kvalitet(f.ord, w) * f.v;
      if (k > best) best = k;
    }
    return best;
  }

  function poeng(p, sp) {
    var sum = 0;
    for (var i = 0; i < sp.ord.length; i++) {
      var o = sp.ord[i];
      var k = poengForOrd(p, o.w);
      if (o.s) k = Math.max(k, 0.9 * poengForOrd(p, o.s));
      if (!k) return 0;
      sum += k;
    }
    if (sp.frase) {   // ordene står samlet, i samme rekkefølge
      for (var j = 0; j < p._f.length; j++) {
        if (p._f[j].ord.join(' ').indexOf(sp.frase) >= 0) { sum += 1.5 * p._f[j].v; break; }
      }
    }
    return sum;
  }

  function finn(q) {
    var sp = lesSporsmaal(q);
    var treff = {};
    GRUPPER.forEach(function (g) { treff[g.id] = []; });
    if (!sp.ord.length) return { treff: treff, antall: 0, sp: sp };
    var antall = 0;
    poster.forEach(function (p) {
      var k = poeng(p, sp);
      if (k > 0 && treff[p.gruppe]) { p._k = k; treff[p.gruppe].push(p); antall++; }
    });
    GRUPPER.forEach(function (g) {
      // Like gode treff står i rekkefølgen fra registeret: fanene i statistikken, nyeste publikasjon og
      // nyhet først, første arrangement først.
      treff[g.id].sort(function (a, b) { return b._k - a._k || a._nr - b._nr; });
    });
    return { treff: treff, antall: antall, sp: sp };
  }

  // ---------- merking av treff i teksten ----------
  /* Finner hvor i teksten søkeordene står. Samme regler som i søket, så det som merkes, er det som ga treffet. */
  function omraader(tekst, sp) {
    var b = brett(tekst, true);
    var funn = [];
    var m;
    ORD.lastIndex = 0;
    while ((m = ORD.exec(b.t))) {
      for (var i = 0; i < sp.ord.length; i++) {
        var o = sp.ord[i];
        var p = passer(m[0], o.w);
        var lengde = o.w.length;
        if (!p && o.s) { p = passer(m[0], o.s); lengde = o.s.length; }
        if (p) {
          var fra = b.kart[m.index + p.fra];
          var til = b.kart[m.index + p.fra + lengde - 1] + 1;
          funn.push([fra, til]);
          break;
        }
      }
    }
    return funn;
  }

  /* Legger teksten inn i elementet, med treffene i <mark>. Lange tekster kortes til et utdrag rundt første treff. */
  function fyll(el, tekst, sp, kort) {
    tekst = String(tekst);
    var funn = sp ? omraader(tekst, sp) : [];
    var start = 0;
    var slutt = tekst.length;
    if (kort && tekst.length > MAKS_TEKST) {
      var midt = funn.length ? funn[0][0] : 0;
      start = Math.max(0, midt - 80);
      if (start > 0) { var s = tekst.indexOf(' ', start); start = s >= 0 && s < midt ? s + 1 : start; }
      slutt = Math.min(tekst.length, start + MAKS_TEKST);
      if (slutt < tekst.length) { var e = tekst.lastIndexOf(' ', slutt); if (e > start + 100) slutt = e; }
    }
    var pos = start;
    if (start > 0) el.appendChild(document.createTextNode('… '));
    funn.forEach(function (f) {
      if (f[1] <= pos || f[0] >= slutt) return;
      var fra = Math.max(f[0], pos);
      var til = Math.min(f[1], slutt);
      if (fra > pos) el.appendChild(document.createTextNode(tekst.slice(pos, fra)));
      var merke = document.createElement('mark');
      merke.textContent = tekst.slice(fra, til);
      el.appendChild(merke);
      pos = til;
    });
    if (pos < slutt) el.appendChild(document.createTextNode(tekst.slice(pos, slutt)));
    if (slutt < tekst.length) el.appendChild(document.createTextNode(' …'));
    return el;
  }

  function lag(tag, klasse, tekst, sp, kort) {
    var el = document.createElement(tag);
    if (klasse) el.className = klasse;
    if (tekst != null) fyll(el, tekst, sp, kort);
    return el;
  }
  /* En linje satt sammen av flere opplysninger med « · » mellom; tomme hoppes over. */
  function linje(klasse, deler, sp) {
    var el = document.createElement('p');
    el.className = klasse;
    deler.filter(function (d) { return d != null && d !== ''; }).forEach(function (d, i) {
      if (i) el.appendChild(document.createTextNode(' · '));
      if (typeof d === 'string') fyll(el, d, sp); else el.appendChild(d);
    });
    return el.childNodes.length ? el : null;
  }
  function tittel(p, sp, href, ut) {
    var h = document.createElement('h3');
    h.className = 'sok-tittel';
    var a = document.createElement('a');
    a.href = href;
    if (ut) { a.target = '_blank'; a.rel = 'noopener'; }
    if (p.sprak) a.lang = p.sprak;
    fyll(a, p.tittel, sp);
    if (ut) { a.insertAdjacentHTML('beforeend', IKON_UT); }
    h.appendChild(a);
    return h;
  }
  function harTreff(tekst, sp) { return omraader(String(tekst || ''), sp).length > 0; }

  // ---------- ett treff ----------
  function post(p, sp) {
    var li = document.createElement('li');
    li.className = 'sok-post';
    function legg(el) { if (el) li.appendChild(el); }

    if (p.gruppe === 'statistikk') {
      legg(linje('sok-type', ['Statistikk' + (p.slag === 'fane' ? '' : ' › ' + p.fane)], sp));
      legg(tittel(p, sp, '../' + p.url, false));
      var vis = p.tekst || p.mer;
      if (vis) legg(lag('p', 'sok-tekst', vis, sp, true));
      if (p.navn) {
        var navn = p.navn.filter(function (n) { return harTreff(n, sp); });
        if (navn.length) legg(lag('p', 'sok-navn', 'I tallene: ' + navn.slice(0, 8).join(', ') + (navn.length > 8 ? ' …' : ''), sp));
      }
      // Sto søkeordet bare i forklaringen av utregningen, vises den, så det går fram hvorfor dette er et treff.
      if (p.tekst && p.mer && !harTreff(p.tittel + ' ' + p.tekst + ' ' + (p.navn || []).join(' ') + ' ' + (p.kilder || []).join(' '), sp) && harTreff(p.mer, sp)) {
        legg(lag('p', 'sok-navn', 'Om utregningen: ' + p.mer, sp, true));
      }
      legg(linje('sok-meta', [SLAG[p.slag], p.kilder ? 'Kilde: ' + p.kilder.join(', ') : ''], sp));
    } else if (p.gruppe === 'publikasjoner') {
      legg(linje('sok-type', [p.kategori + ' › ' + p.underkategori], sp));
      legg(tittel(p, sp, p.url, true));
      legg(lag('p', 'sok-tekst', p.tekst, sp, true));
      var abo = null;
      if (p.abonnement) { abo = document.createElement('span'); abo.className = 'sok-abo'; abo.textContent = 'Krever abonnement'; }
      var bib = document.createElement('a');
      bib.href = '../publikasjoner/#' + encodeURIComponent(p.id);
      bib.textContent = 'Vis i biblioteket';
      legg(linje('sok-meta', [p.forfattere, p.utgiver, String(p.aar), SPRAK_NAVN[p.sprak] ? 'På ' + SPRAK_NAVN[p.sprak] : '', abo, p.vert,
                              p.tema ? 'Tema: ' + p.tema.join(', ') : '', bib], sp));
    } else if (p.gruppe === 'nyheter') {
      legg(linje('sok-type', [p.naar, p.omrade, p.kilde], sp));
      legg(tittel(p, sp, p.url, true));
      if (p.oversatt) legg(lag('p', 'sok-oversatt', 'På norsk: ' + p.oversatt, sp));
      legg(lag('p', 'sok-tekst', p.tekst, sp, true));
      legg(linje('sok-meta', [p.tema, 'Avsender: ' + p.avsender], sp));
    } else {
      var naar = document.createElement('p');
      naar.className = 'sok-naar';
      naar.insertAdjacentHTML('beforeend', IKON_KALENDER);
      naar.appendChild(lag('span', 'sok-dato', p.naar, sp));
      naar.appendChild(lag('span', '', p.sted, sp));
      legg(naar);
      legg(linje('sok-type', ['Arrangør: ' + p.arrangor, p.omrade], sp));
      legg(tittel(p, sp, p.url, true));
      if (p.oversatt) legg(lag('p', 'sok-oversatt', 'På norsk: ' + p.oversatt, sp));
      if (p.tekst) legg(lag('p', 'sok-tekst', p.tekst, sp, true));
      legg(linje('sok-meta', [p.format, 'Avsender: ' + p.avsender], sp));
    }
    return li;
  }

  // ---------- visningen ----------
  function tom(el) { while (el.firstChild) el.removeChild(el.firstChild); }

  function knapp(klasse, tekst, antall) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = klasse;
    var navn = document.createElement('span');
    navn.textContent = tekst;
    b.appendChild(navn);
    if (antall != null) {
      var n = document.createElement('span');
      n.className = 'sok-antall';
      n.textContent = antall;
      b.appendChild(n);
    }
    return b;
  }

  /* Menyen «Søk i»: Alle | Statistikk | Publikasjoner | Nyheter | Arrangementer. Uten søkeord vises bare
     navnene; med søkeord står antall treff bak hvert navn, og deler uten treff kan ikke velges. */
  function tegnGrupper(antall) {
    tom(grupperEl);
    [{ id: '', navn: 'Alle' }].concat(GRUPPER).forEach(function (g) {
      var n = antall ? antall[g.id] : null;
      var b = knapp('', g.navn, n);
      b.setAttribute('data-vis', g.id);
      b.setAttribute('aria-pressed', String(tilstand.vis === g.id));
      if (antall && !n && tilstand.vis !== g.id) b.disabled = true;
      b.addEventListener('click', function () { velg(g.id); });
      grupperEl.appendChild(b);
    });
    // På smal skjerm er menyen en rad som rulles sidelengs: sørg for at den valgte knappen synes.
    var valgt = grupperEl.querySelector('button[aria-pressed="true"]');
    if (valgt && grupperEl.scrollWidth > grupperEl.clientWidth) {
      var rad = grupperEl.getBoundingClientRect();
      var k = valgt.getBoundingClientRect();
      if (k.left < rad.left || k.right > rad.right) grupperEl.scrollLeft += k.left - rad.left - 16;
    }
  }

  function melding(tekst, visForslag) {
    tom(treffEl);
    statusEl.textContent = tekst;
    startEl.hidden = !visForslag;
  }

  function oppdater(beholdGrense) {
    if (!beholdGrense) grense = STEG;
    skrivAdresse();
    var q = tilstand.q;
    if (!q) { tegnGrupper(null); melding('', true); return; }
    if (feilet) { tegnGrupper(null); melding('Søket kunne ikke lastes. Prøv å laste siden på nytt.', false); return; }
    if (!poster) { tegnGrupper(null); melding('Henter søkeregisteret …', false); return; }
    var r = finn(q);
    if (!r.sp.ord.length || (r.sp.ord.length === 1 && r.sp.ord[0].w.length < 2)) {
      tegnGrupper(null);
      melding('Skriv minst to bokstaver eller tall.', true);
      return;
    }
    var antall = { '': r.antall };
    GRUPPER.forEach(function (g) { antall[g.id] = r.treff[g.id].length; });
    tegnGrupper(antall);
    if (!r.antall) {
      melding('Ingen treff på «' + q + '». Prøv et kortere eller mer generelt ord, eller sjekk stavemåten.', true);
      return;
    }
    var valgt = GRUPPER.filter(function (g) { return g.id === tilstand.vis; })[0];
    if (valgt && !antall[valgt.id]) {
      // Delen som er valgt, har ingen treff, men andre deler har det.
      melding('Ingen treff ' + valgt.alle + ' på «' + q + '».', false);
      var alleTreff = knapp('sok-flere', r.antall === 1 ? 'Vis det ene treffet' : 'Vis alle ' + r.antall + ' treff');
      alleTreff.addEventListener('click', function () { velg('', true); });
      treffEl.appendChild(alleTreff);
      return;
    }
    var n = valgt ? antall[valgt.id] : r.antall;
    melding((n === 1 ? '1 treff' : n + ' treff') + (valgt ? ' ' + valgt.alle : '') + ' på «' + q + '»', false);

    GRUPPER.forEach(function (g) {
      var liste = r.treff[g.id];
      if (!liste.length || (valgt && valgt.id !== g.id)) return;
      var vis = valgt ? grense : FORST;
      var del = document.createElement('section');
      del.className = 'sok-del';
      del.setAttribute('aria-labelledby', 'sok-del-' + g.id);
      var h = document.createElement('h2');
      h.id = 'sok-del-' + g.id;
      h.appendChild(document.createTextNode(g.navn + ' '));
      var tall = document.createElement('span');
      tall.className = 'sok-antall';
      tall.textContent = liste.length;
      h.appendChild(tall);
      del.appendChild(h);
      var ol = document.createElement('ol');
      ol.className = 'sok-liste';
      liste.slice(0, vis).forEach(function (p) { ol.appendChild(post(p, r.sp)); });
      del.appendChild(ol);
      var igjen = liste.length - vis;
      if (igjen > 0) {
        var flere;
        if (!valgt) {
          flere = knapp('sok-flere', 'Vis alle ' + liste.length + ' treff ' + g.alle);
          flere.addEventListener('click', function () { velg(g.id, true); });
        } else {
          flere = knapp('sok-flere', igjen <= STEG ? 'Vis de siste ' + igjen : 'Vis ' + STEG + ' til (' + igjen + ' igjen)');
          flere.addEventListener('click', function () {
            var forrige = grense;
            grense += STEG;
            oppdater(true);
            // flytt fokus til første nye treff, så tastaturbrukere fortsetter der listen ble utvidet
            var lenker = alle('.sok-tittel a', treffEl);
            if (lenker[forrige]) lenker[forrige].focus({ preventScroll: true });
          });
        }
        del.appendChild(flere);
      }
      treffEl.appendChild(del);
    });
  }

  function rolig() { return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches; }

  /* Velger hvilken del treffene vises fra. fraListen: valget ble gjort med en knapp i trefflisten. */
  function velg(gruppe, fraListen) {
    var iMenyen = grupperEl.contains(document.activeElement);
    tilstand.vis = gruppe;
    oppdater();
    // Knappene er laget på nytt: gi fokus tilbake, så tastaturbrukere ikke mister plassen.
    if (iMenyen) {
      var b = grupperEl.querySelector('button[aria-pressed="true"]');
      if (b) b.focus({ preventScroll: true });
    } else if (fraListen) {
      var forste = treffEl.querySelector('.sok-tittel a');
      if (forste) forste.focus({ preventScroll: true });
    }
    // Har man rullet forbi starten av treffene, rulles de fram igjen etter et nytt valg.
    if (statusEl.getBoundingClientRect().top < 0) statusEl.scrollIntoView({ block: 'start', behavior: rolig() ? 'auto' : 'smooth' });
  }

  // ---------- adressen ----------
  function lesAdresse() {
    var p;
    try { p = new URLSearchParams(window.location.search); } catch (e) { return; }
    tilstand.q = (p.get('q') || '').replace(/\s+/g, ' ').trim().slice(0, 100);
    var vis = p.get('vis') || '';
    tilstand.vis = GRUPPER.some(function (g) { return g.id === vis; }) ? vis : '';
  }
  function skrivAdresse() {
    var deler = [];
    if (tilstand.q) deler.push('q=' + encodeURIComponent(tilstand.q).replace(/%20/g, '+'));
    if (tilstand.q && tilstand.vis) deler.push('vis=' + tilstand.vis);
    try {
      window.history.replaceState(null, '', window.location.pathname + (deler.length ? '?' + deler.join('&') : ''));
    } catch (e) { /* adressen kan ikke endres her */ }
  }

  // ---------- hendelser ----------
  var venter = null;
  function lesFelt() { return felt.value.replace(/\s+/g, ' ').trim().slice(0, 100); }
  felt.addEventListener('input', function () {
    clearTimeout(venter);
    venter = setTimeout(function () {
      var q = lesFelt();
      if (q === tilstand.q) return;
      tilstand.q = q;
      oppdater();
    }, 150);
  });
  felt.form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    clearTimeout(venter);
    tilstand.q = lesFelt();
    oppdater();
    felt.blur();   // lukker tastaturet på mobil, så treffene synes
  });

  FORSLAG.forEach(function (ord) {
    var b = knapp('', ord);
    b.addEventListener('click', function () {
      felt.value = ord;
      tilstand.q = ord;
      tilstand.vis = '';
      oppdater();
    });
    forslagEl.appendChild(b);
  });

  lesAdresse();
  felt.value = tilstand.q;
  oppdater();
  if (!tilstand.q) { try { felt.focus({ preventScroll: true }); } catch (e) { /* eldre nettlesere */ } }

  fetch('sok.json', { cache: 'no-cache' })
    .then(function (svar) {
      if (!svar.ok) throw new Error('sok.json: HTTP ' + svar.status);
      return svar.json();
    })
    .then(function (data) { taImot(data); oppdater(); })
    .catch(function (e) {
      if (window.console) console.error('Søkeregisteret kunne ikke lastes', e);
      feilet = true;
      oppdater();
    });
})();
