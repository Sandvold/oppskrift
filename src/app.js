(function () {
  'use strict';
  var KEY = 'oppskrift_favs_v1';
  var root = document.documentElement.dataset.root || './';
  var EN = document.documentElement.lang === 'en';
  function L(nb, en) { return EN ? en : nb; }
  // Språkvalg: lagres og overstyrer automatisk videresending
  document.addEventListener('click', function (e) { var a = e.target.closest('[data-lang]'); if (a) { try { localStorage.setItem('oppskrift_lang', a.dataset.lang); } catch (x) {} } });
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { return []; } }
  var favs = load();
  function save() { try { localStorage.setItem(KEY, JSON.stringify(favs)); } catch (e) {} refreshFavs(); }
  var toastT;
  function toast(msg) { var t = $('#toast'); if (!t) return; t.textContent = msg; t.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(function () { t.classList.remove('show'); }, 2400); }
  function refreshFavs() {
    var c = $('#favCount'); if (c) c.textContent = favs.length;
    var nav = $('#favNav'); if (nav) nav.classList.toggle('on', favs.length > 0);
    $$('[data-fav]').forEach(function (b) {
      var on = favs.indexOf(b.dataset.fav) > -1; b.setAttribute('aria-pressed', on);
      var l = $('.fav-label', b); if (l) l.textContent = on ? L('Lagret', 'Saved') : L('Lagre', 'Save');
    });
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-fav]'); if (!b) return;
    e.preventDefault(); var id = b.dataset.fav, i = favs.indexOf(id);
    if (i > -1) { favs.splice(i, 1); toast(L('Fjernet fra favoritter', 'Removed from favorites')); } else { favs.push(id); toast(L('Lagret i favoritter', 'Saved to favorites')); try { if (window.gtag) gtag('event', 'save_recipe', { recipe: id }); } catch (x) {} }
    save(); if ($('#grid')) applyFilters();
  });
  refreshFavs();

  // Tilfeldig middag
  var rb = $('#randomBtn');
  if (rb) rb.addEventListener('click', function () {
    var list = JSON.parse($('#recipe-index').textContent);
    var grid = $('#grid');
    if (grid) { var vis = $$('.card:not([hidden])', grid).map(function (c) { return c.dataset.slug; }); if (vis.length) list = list.filter(function (r) { return vis.indexOf(r.u.replace(/\.html$/, '')) > -1; }); }
    var pick = list[Math.floor(Math.random() * list.length)];
    var kb = document.body.classList.contains('kb'); var u = root + (kb ? 'kokebok/' : '') + pick.u; location.href = u;
  });
  // Favoritter-knapp i toppen
  var fn = $('#favNav');
  if (fn) fn.addEventListener('click', function () {
    if ($('#onlyFav')) { st.fav = !st.fav; applyFilters(); document.getElementById('oppskrifter').scrollIntoView({ behavior: 'smooth' }); }
    else location.href = root + '#favoritter';
  });

  // ---------- Forside: søk og filter ----------
  var st = { q: '', cat: 'all', quick: false, fav: false, sort: 'default' };
  var grid = $('#grid');
  function applyFilters() {
    if (!grid) return;
    var cards = $$('.card', grid), n = 0, q = st.q.trim().toLowerCase();
    cards.forEach(function (c) {
      var ok = (st.cat === 'all' || (' ' + c.dataset.cats + ' ').indexOf(' ' + st.cat + ' ') > -1) && (!st.quick || +c.dataset.min <= 30) && (!st.fav || favs.indexOf(c.dataset.slug) > -1) && (!q || c.dataset.search.indexOf(q) > -1);
      c.hidden = !ok; if (ok) n++;
    });
    var arr = cards.slice();
    if (st.sort === 'alpha') arr.sort(function (a, b) { return a.dataset.title.localeCompare(b.dataset.title, EN ? 'en' : 'nb'); });
    else if (st.sort === 'quickest') arr.sort(function (a, b) { return a.dataset.min - b.dataset.min; });
    else if (st.sort === 'oldest') arr.sort(function (a, b) { return b.dataset.ord - a.dataset.ord; });
    else arr.sort(function (a, b) { return a.dataset.ord - b.dataset.ord; });
    arr.forEach(function (c) { grid.appendChild(c); });
    $('#counter').textContent = L('Viser ' + n + ' av ' + cards.length + ' oppskrifter', 'Showing ' + n + ' of ' + cards.length + ' recipes');
    var any = st.q || st.cat !== 'all' || st.quick || st.fav;
    $('#reset').hidden = !any; $('#empty').hidden = n > 0;
    $('#quick').setAttribute('aria-pressed', st.quick); $('#onlyFav').setAttribute('aria-pressed', st.fav);
    $$('.pill').forEach(function (p) { p.classList.toggle('active', p.dataset.cat === st.cat); });
  }
  if (grid) {
    $('#q').addEventListener('input', function (e) { st.q = e.target.value; applyFilters(); });
    $('#quick').addEventListener('click', function () { st.quick = !st.quick; applyFilters(); });
    $('#onlyFav').addEventListener('click', function () { st.fav = !st.fav; applyFilters(); });
    $('#sort').addEventListener('change', function (e) { st.sort = e.target.value; applyFilters(); });
    $('#pills').addEventListener('click', function (e) { var p = e.target.closest('.pill'); if (p) { st.cat = p.dataset.cat; applyFilters(); } });
    function reset() { st = { q: '', cat: 'all', quick: false, fav: false, sort: 'default' }; $('#q').value = ''; $('#sort').value = 'default'; applyFilters(); }
    $('#reset').addEventListener('click', reset); $('#empty-reset').addEventListener('click', reset);
    if (location.hash === '#favoritter') { st.fav = true; }
    applyFilters();
  }

  // ---------- Oppskriftsside ----------
  var ings = $$('.ing-text');
  if (ings.length) {
    var slug = document.body.dataset.slug;
    function fmt(n) {
      if (Number.isInteger(n)) return String(n);
      var r = Math.round(n * 100) / 100;
      if (Math.abs(r - .25) < .01) return '1/4'; if (Math.abs(r - .5) < .01) return L('0,5', '0.5'); if (Math.abs(r - .75) < .01) return '3/4';
      if (Math.abs(r - .33) < .02) return '1/3'; if (Math.abs(r - .67) < .02) return '2/3'; if (Math.abs(r - 1.33) < .02) return '1 1/3';
      return String(Number(r.toFixed(1))).replace('.', L(',', '.'));
    }
    function scale(s, m) {
      if (m === 1) return s;
      var f = s.match(/^(\d+)\s*\/\s*(\d+)(.*)$/); if (f) return fmt(parseFloat(f[1]) / parseFloat(f[2]) * m) + f[3];
      var rg = s.match(/^(\d+(?:[.,]\d+)?)\s*[–-]\s*(\d+(?:[.,]\d+)?)(.*)$/);
      if (rg) return fmt(parseFloat(rg[1].replace(',', '.')) * m) + '–' + fmt(parseFloat(rg[2].replace(',', '.')) * m) + rg[3];
      var sg = s.match(/^(\d+(?:[.,]\d+)?)(.*)$/); if (sg) return fmt(parseFloat(sg[1].replace(',', '.')) * m) + sg[2];
      return s;
    }
    var mult = 1;
    $$('.scale button').forEach(function (b) {
      b.addEventListener('click', function () {
        mult = parseFloat(b.dataset.mult);
        $$('.scale button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
        ings.forEach(function (el) { el.textContent = scale(el.dataset.orig, mult); });
      });
    });
    $('#copyList').addEventListener('click', function () {
      var text = L('Handleliste: ', 'Shopping list: ') + $('h1').textContent + '\n' + ings.map(function (el) { return '• ' + el.textContent; }).join('\n');
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () { toast(L('Handleliste kopiert', 'Shopping list copied')); }, function () { toast(L('Kunne ikke kopiere', 'Could not copy')); });
      else toast(L('Kunne ikke kopiere', 'Could not copy'));
    });
    function toggleStep(s) { var d = s.classList.toggle('done'); s.setAttribute('aria-checked', d); var n = $('.num', s); n.textContent = d ? '✓' : n.dataset.n; }
    $$('.step').forEach(function (s) {
      var n = $('.num', s); n.dataset.n = n.textContent;
      s.addEventListener('click', function () { toggleStep(s); });
      s.addEventListener('keydown', function (e) { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); toggleStep(s); } });
    });
    var pr = $('#print'); if (pr) pr.addEventListener('click', function () { window.print(); });
    var wake = null;
    var ck = $('#cook'); if (ck) ck.addEventListener('click', async function () {
      var on = document.body.classList.toggle('cook'); this.setAttribute('aria-pressed', on);
      this.textContent = on ? L('☀ Kokkemodus på', '☀ Cook mode on') : L('☀ Kokkemodus', '☀ Cook mode');
      if (on) { toast(L('Kokkemodus: større skrift, skjermen blir på', 'Cook mode: larger text, screen stays on')); if (navigator.wakeLock) { try { wake = await navigator.wakeLock.request('screen'); } catch (e) {} } }
      else if (wake) { try { await wake.release(); } catch (e) {} wake = null; }
    });
  }
  // Samtykke (Consent Mode v2)
  var rs = $('#consentReset'); if (rs) rs.addEventListener('click', function () { try { localStorage.removeItem('oppskrift_consent_v1'); } catch (e) {} var c = $('#consent'); if (c) c.hidden = false; });
  var cb = $('#consent');
  if (cb) {
    var stored = null; try { stored = localStorage.getItem('oppskrift_consent_v1'); } catch (e) {}
    if (!stored) cb.hidden = false;
    function setConsent(v) {
      try { localStorage.setItem('oppskrift_consent_v1', v); } catch (e) {}
      if (window.gtag) gtag('consent', 'update', { ad_storage: v, analytics_storage: v, ad_user_data: v, ad_personalization: v });
      cb.hidden = true;
    }
    $('#consentYes').addEventListener('click', function () { setConsent('granted'); });
    $('#consentNo').addEventListener('click', function () { setConsent('denied'); });
  }

  // Fest: faner Meny / Preppeliste
  (function () {
    var btns = $$('[data-ftabbtn]'); if (!btns.length) return;
    function show(k) {
      btns.forEach(function (b) { var on = b.dataset.ftabbtn === k; b.classList.toggle('on', on); b.setAttribute('aria-selected', on); });
      $$('[data-ftab]').forEach(function (p) { p.hidden = p.dataset.ftab !== k; });
    }
    btns.forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.ftabbtn); if (history.replaceState) history.replaceState(null, '', b.dataset.ftabbtn === 'prep' ? '#preppeliste' : location.pathname + location.search); }); });
    if (location.hash === '#preppeliste') show('prep');
  })();
})();
