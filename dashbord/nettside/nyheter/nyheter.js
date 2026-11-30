/* Nyhetssiden (okologiskitall.no/nyheter/): bytter mellom nyheter og arrangementer og filtrerer på
   område og tema. Alle sakene står i HTML-en (se lag_nyheter.py); skriptet bare viser og skjuler dem.
   Valgene ligger i adressen (?vis=arrangementer&omrade=europa&tema=marked), så et utvalg kan deles. */
(function () {
  'use strict';

  function alle(velger, rot) { return Array.prototype.slice.call((rot || document).querySelectorAll(velger)); }
  function snu(s) { return s.split('').reverse().join(''); }

  // Kontaktadressen settes sammen i nettleseren, så den ikke står i klartekst i HTML-koden.
  alle('.oko-epost[data-a][data-b]').forEach(function (el) {
    var adresse = snu(el.getAttribute('data-a')) + String.fromCharCode(64) + snu(el.getAttribute('data-b'));
    var emne = el.getAttribute('data-emne');
    var lenke = document.createElement('a');
    lenke.className = 'oko-lenke';
    lenke.href = 'mai' + 'lto:' + adresse + (emne ? '?subject=' + encodeURIComponent(emne) : '');
    lenke.textContent = adresse;
    el.textContent = '';
    el.appendChild(lenke);
  });

  var rot = document.getElementById('nyheter');
  if (!rot) return;

  var faner = alle('#nyh-faner [role="tab"]');
  var omradeKnapper = alle('#nyh-omrader button');
  var temaKnapper = alle('#nyh-temaer button');
  var paneler = {
    nyheter: document.getElementById('nyh-panel-nyheter'),
    arrangementer: document.getElementById('nyh-panel-arrangementer')
  };
  var temaBoks = document.getElementById('nyh-tema-boks');
  var arrBoks = document.getElementById('nyh-arr-boks');
  var status = document.getElementById('nyh-status');
  var tom = document.getElementById('nyh-tom');
  var poster = {
    nyheter: alle('#nyh-liste-nyheter > li'),
    arrangementer: alle('#nyh-liste-arrangementer > li[data-til]')
  };
  var valg = { vis: 'nyheter', omrade: '', tema: '' };

  // Arrangementer som er holdt, tas bort her også – siden bygges ikke på nytt hver dag.
  function idag() {
    try {
      return new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Oslo', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
    } catch (e) {
      var d = new Date();
      return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
    }
  }
  var dagens = idag();
  poster.arrangementer = poster.arrangementer.filter(function (li) {
    if (li.getAttribute('data-til') < dagens) { li.parentNode.removeChild(li); return false; }
    return true;
  });
  if (!poster.arrangementer.length && !document.querySelector('#nyh-liste-arrangementer > li')) {
    var ingen = document.createElement('li');
    ingen.className = 'nyh-post nyh-ingen';
    ingen.textContent = 'Ingen kommende arrangementer er lagt inn.';
    document.getElementById('nyh-liste-arrangementer').appendChild(ingen);
  }

  // ---------- besøkstelling (GoatCounter) ----------
  function tell(sti, tittel) {
    try {
      var gc = window.goatcounter;
      if (gc && typeof gc.count === 'function') gc.count({ path: sti, title: tittel, event: true });
    } catch (e) { /* telleren er ikke lastet */ }
  }

  function finnes(knapper, attributt, verdi) {
    return knapper.some(function (k) { return k.getAttribute(attributt) === verdi; });
  }

  function lesAdresse() {
    var p;
    try { p = new URLSearchParams(window.location.search); } catch (e) { return; }
    var vis = p.get('vis'), omrade = p.get('omrade') || '', tema = p.get('tema') || '';
    if (vis === 'arrangementer') valg.vis = 'arrangementer';
    if (finnes(omradeKnapper, 'data-omrade', omrade)) valg.omrade = omrade;
    if (valg.vis === 'nyheter' && finnes(temaKnapper, 'data-tema', tema)) valg.tema = tema;
  }

  function skrivAdresse() {
    var deler = [];
    if (valg.vis !== 'nyheter') deler.push('vis=' + valg.vis);
    if (valg.omrade) deler.push('omrade=' + valg.omrade);
    if (valg.tema) deler.push('tema=' + valg.tema);
    try {
      window.history.replaceState(null, '', window.location.pathname + (deler.length ? '?' + deler.join('&') : '') + window.location.hash);
    } catch (e) { /* adressen kan ikke endres her */ }
  }

  function passer(li, omrade, tema) {
    return (!omrade || li.getAttribute('data-omrade') === omrade) &&
           (!tema || li.getAttribute('data-tema') === tema);
  }

  function oppdater() {
    var erNyheter = valg.vis === 'nyheter';
    var liste = poster[valg.vis];

    faner.forEach(function (f) {
      var paa = f.getAttribute('data-vis') === valg.vis;
      f.setAttribute('aria-selected', paa ? 'true' : 'false');
      f.tabIndex = paa ? 0 : -1;
      f.querySelector('.nyh-antall').textContent = poster[f.getAttribute('data-vis')].length;
    });
    paneler.nyheter.hidden = !erNyheter;
    paneler.arrangementer.hidden = erNyheter;
    temaBoks.hidden = !erNyheter;
    arrBoks.hidden = erNyheter;

    omradeKnapper.forEach(function (k) {
      var o = k.getAttribute('data-omrade');
      var n = liste.filter(function (li) { return passer(li, o, ''); }).length;
      k.querySelector('.nyh-antall').textContent = n;
      k.setAttribute('aria-pressed', o === valg.omrade ? 'true' : 'false');
      k.classList.toggle('nyh-null', n === 0);
    });
    temaKnapper.forEach(function (k) {
      var t = k.getAttribute('data-tema');
      var n = poster.nyheter.filter(function (li) { return passer(li, valg.omrade, t); }).length;
      k.querySelector('.nyh-antall').textContent = n;
      k.setAttribute('aria-pressed', t === valg.tema ? 'true' : 'false');
      k.classList.toggle('nyh-null', n === 0);
    });

    var synlige = 0;
    liste.forEach(function (li) {
      var vis = passer(li, valg.omrade, erNyheter ? valg.tema : '');
      li.hidden = !vis;
      if (vis) synlige += 1;
    });
    if (erNyheter) {
      status.textContent = (synlige === 1 ? '1 sak' : synlige + ' saker') + ' · nyeste først';
    } else {
      status.textContent = (synlige === 1 ? '1 arrangement' : synlige + ' arrangementer') + ' · første dato øverst';
    }
    tom.hidden = synlige > 0 || (!erNyheter && !poster.arrangementer.length);
    skrivAdresse();
  }

  function velgFane(vis, fokus) {
    valg.vis = vis; valg.omrade = ''; valg.tema = '';
    oppdater();
    tell('nyh-fane-' + vis, 'Nyheter: ' + vis);
    if (fokus) faner.forEach(function (f) { if (f.getAttribute('data-vis') === vis) f.focus(); });
  }

  faner.forEach(function (f, i) {
    f.addEventListener('click', function () { velgFane(f.getAttribute('data-vis'), false); });
    f.addEventListener('keydown', function (ev) {
      var neste = ev.key === 'ArrowRight' ? i + 1 : ev.key === 'ArrowLeft' ? i - 1 : -99;
      if (neste === -99) return;
      ev.preventDefault();
      velgFane(faner[(neste + faner.length) % faner.length].getAttribute('data-vis'), true);
    });
  });
  omradeKnapper.forEach(function (k) {
    k.addEventListener('click', function () {
      valg.omrade = k.getAttribute('data-omrade');
      oppdater();
      tell('nyh-omrade-' + (valg.omrade || 'alle'), 'Nyheter: område ' + (valg.omrade || 'alle'));
    });
  });
  temaKnapper.forEach(function (k) {
    k.addEventListener('click', function () {
      valg.tema = k.getAttribute('data-tema');
      oppdater();
      tell('nyh-tema-' + (valg.tema || 'alle'), 'Nyheter: tema ' + (valg.tema || 'alle'));
    });
  });
  document.getElementById('nyh-nullstill').addEventListener('click', function () {
    valg.omrade = ''; valg.tema = '';
    oppdater();
  });
  rot.addEventListener('click', function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('.nyh-tittel a') : null;
    if (a) tell('nyh-apne', a.textContent.trim().slice(0, 80));
  });

  rot.classList.add('nyh-js');
  ['nyh-faner', 'nyh-omrader', 'nyh-side', 'nyh-status'].forEach(function (id) {
    document.getElementById(id).hidden = false;
  });
  lesAdresse();
  oppdater();
})();
