(function () {
  'use strict';
  var KEY = 'oppskrift_favs_v1';
  var root = document.documentElement.dataset.root || './';
  // Gamle Blogger-parametere (?m=1 / ?m=0) fjernes fra adressen
  try { if (/[?&]m=[01](&|$)/.test(location.search) && history.replaceState) history.replaceState(null, '', location.pathname + location.search.replace(/([?&])m=[01]&?/, '$1').replace(/[?&]$/, '') + location.hash); } catch (e) {}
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
    var idx = $('#recipe-index'); if (!idx) return;
    var list = JSON.parse(idx.textContent);
    if (!list || !list.length) return;
    var grid = $('#grid');
    if (grid) { var vis = $$('.card:not([hidden])', grid).map(function (c) { return c.dataset.slug; }); if (vis.length) list = list.filter(function (r) { return vis.indexOf(r.s || r.u.replace(/\.html$/, '')) > -1; }); }
    var pick = list[Math.floor(Math.random() * list.length)];
    var kb = document.body.classList.contains('kb'); var u = root + (kb && !pick.f ? 'kokebok/' : '') + pick.u; location.href = u;
  });
  // Favoritter-knapp i toppen
  var fn = $('#favNav');
  if (fn) fn.addEventListener('click', function () {
    if ($('#onlyFav')) { st.fav = !st.fav; applyFilters(); document.getElementById('oppskrifter').scrollIntoView({ behavior: 'smooth' }); }
    else location.href = root + '#favoritter';
  });

  // ---------- Forside: søk og filter ----------
  var st = { q: '', cat: 'all', quick: false, fav: false, barn: false, sort: 'default' };
  var grid = $('#grid');
  function applyFilters() {
    if (!grid) return;
    var cards = $$('.card', grid), n = 0, q = st.q.trim().toLowerCase();
    cards.forEach(function (c) {
      var ok = (st.cat === 'all' || (' ' + c.dataset.cats + ' ').indexOf(' ' + st.cat + ' ') > -1) && (!st.quick || +c.dataset.min <= 30) && (!st.fav || favs.indexOf(c.dataset.slug) > -1) && (!st.barn || c.dataset.barn === '1') && (!q || c.dataset.search.indexOf(q) > -1);
      c.hidden = !ok; if (ok) n++;
    });
    var arr = cards.slice();
    if (st.sort === 'alpha') arr.sort(function (a, b) { return a.dataset.title.localeCompare(b.dataset.title, EN ? 'en' : 'nb'); });
    else if (st.sort === 'quickest') arr.sort(function (a, b) { return a.dataset.min - b.dataset.min; });
    else if (st.sort === 'oldest') arr.sort(function (a, b) { return b.dataset.ord - a.dataset.ord; });
    else arr.sort(function (a, b) { return a.dataset.ord - b.dataset.ord; });
    arr.forEach(function (c) { grid.appendChild(c); });
    $('#counter').textContent = L('Viser ' + n + ' av ' + cards.length + ' oppskrifter', 'Showing ' + n + ' of ' + cards.length + ' recipes');
    var any = st.q || st.cat !== 'all' || st.quick || st.fav || st.barn;
    $('#reset').hidden = !any; $('#empty').hidden = n > 0;
    $('#quick').setAttribute('aria-pressed', st.quick); $('#onlyFav').setAttribute('aria-pressed', st.fav);
    var ob = $('#onlyBarn'); if (ob) ob.setAttribute('aria-pressed', st.barn);
    $$('.pill').forEach(function (p) { p.classList.toggle('active', p.dataset.cat === st.cat); });
  }
  if (grid) {
    $('#q').addEventListener('input', function (e) { st.q = e.target.value; applyFilters(); });
    $('#quick').addEventListener('click', function () { st.quick = !st.quick; applyFilters(); });
    var ob = $('#onlyBarn'); if (ob) ob.addEventListener('click', function () { st.barn = !st.barn; applyFilters(); });
    $('#onlyFav').addEventListener('click', function () { st.fav = !st.fav; applyFilters(); });
    $('#sort').addEventListener('change', function (e) { st.sort = e.target.value; applyFilters(); });
    $('#pills').addEventListener('click', function (e) { var p = e.target.closest('.pill'); if (p) { st.cat = p.dataset.cat; applyFilters(); } });
    function reset() { st = { q: '', cat: 'all', quick: false, fav: false, barn: false, sort: 'default' }; $('#q').value = ''; $('#sort').value = 'default'; applyFilters(); }
    $('#reset').addEventListener('click', reset); $('#empty-reset').addEventListener('click', reset);
    if (location.hash === '#favoritter') { st.fav = true; }
    if (location.hash === '#barn') { st.barn = true; }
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
    var sh = $('#shareBtn');
    if (sh) sh.addEventListener('click', function () {
      var can = $('link[rel="canonical"]');
      var u = (can && can.href) || location.href;
      var h1 = $('h1');
      var title = (h1 && h1.textContent.trim()) || document.title;
      var done = function () { try { if (window.gtag) gtag('event', 'share_recipe', { recipe: slug || u }); } catch (x) {} };
      if (navigator.share) {
        navigator.share({ title: title, url: u }).then(done).catch(function () {});
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(u).then(function () { toast(L('Lenke kopiert', 'Link copied')); done(); }, function () { toast(L('Kunne ikke kopiere lenke', 'Could not copy link')); });
      } else {
        toast(L('Kunne ikke kopiere lenke', 'Could not copy link'));
      }
    });
    // Stjernevurdering (1-5 stjerner, klar for ekstern API via data-api)
    var rbox = $('.rating-box');
    if (rbox) (function () {
      var RKEY = 'oppskrift_ratings_v1';
      var rslug = rbox.dataset.ratingSlug || slug;
      var api = rbox.dataset.api || '';
      var key = rbox.dataset.key || '';
      var avg = parseFloat(rbox.dataset.avg) || 0;
      var count = parseInt(rbox.dataset.count, 10) || 0;
      var btns = $$('.star-btn', rbox);
      var meta = $('#ratingMeta', rbox);
      function loadR() { try { return JSON.parse(localStorage.getItem(RKEY) || '{}'); } catch (e) { return {}; } }
      function saveR(o) { try { localStorage.setItem(RKEY, JSON.stringify(o)); } catch (e) {} }
      var mine = loadR()[rslug] || 0;
      function paint(val) {
        btns.forEach(function (b) {
          var s = +b.dataset.star;
          b.classList.toggle('on', s <= val);
          b.setAttribute('aria-pressed', s === mine ? 'true' : 'false');
        });
      }
      function renderMeta() {
        var displayAvg = count > 0 ? avg : mine;
        paint(mine || Math.round(displayAvg));
        if (count > 0) {
          var a = (Math.round(avg * 10) / 10).toFixed(1).replace('.', L(',', '.'));
          var word = count === 1 ? L('stemme', 'rating') : L('stemmer', 'ratings');
          meta.textContent = a + ' / 5 (' + count + ' ' + word + ')' + (mine ? L(' · Din stemme: ' + mine, ' · Your rating: ' + mine) : '');
        } else if (mine) {
          meta.textContent = L('Din vurdering: ' + mine + ' av 5 stjerner', 'Your rating: ' + mine + ' out of 5 stars');
        }
      }
      function rpc(fn, body) {
        var hdr = { 'Content-Type': 'application/json' };
        if (key) hdr.apikey = key;
        return fetch(api + '/' + fn, { method: 'POST', headers: hdr, body: JSON.stringify(body) })
          .then(function (r) { return r.ok ? r.json() : null; });
      }
      renderMeta();
      if (api) {
        rpc('oppskrift_get_ratings', { p_slug: rslug })
          .then(function (d) { if (d && typeof d.count === 'number') { avg = +d.avg || 0; count = d.count; renderMeta(); } })
          .catch(function () {});
      }
      btns.forEach(function (b) {
        b.addEventListener('mouseenter', function () { paint(+b.dataset.star); });
        b.addEventListener('focus', function () { paint(+b.dataset.star); });
        b.addEventListener('click', function () {
          var val = +b.dataset.star, prev = mine;
          mine = val;
          var all = loadR(); all[rslug] = val; saveR(all);
          if (!api && count > 0) {
            if (prev) avg = ((avg * count) - prev + val) / count;
            else { avg = ((avg * count) + val) / (count + 1); count += 1; }
          }
          renderMeta();
          toast(L('Takk for vurderingen (' + val + '/5)!', 'Thanks for rating (' + val + '/5)!'));
          try { if (window.gtag) gtag('event', 'rate_recipe', { recipe: rslug, value: val }); } catch (x) {}
          if (api) {
            rpc('oppskrift_rate_recipe', { p_slug: rslug, p_rating: val, p_prev: prev || null })
              .then(function (d) { if (d && typeof d.count === 'number') { avg = +d.avg || 0; count = d.count; renderMeta(); } })
              .catch(function () {});
          }
        });
      });
      var grp = $('.stars', rbox);
      if (grp) {
        grp.addEventListener('mouseleave', function () { renderMeta(); });
        grp.addEventListener('focusout', function (e) { if (!grp.contains(e.relatedTarget)) renderMeta(); });
      }
    })();
    var wake = null;
    var ck = $('#cook'); if (ck) ck.addEventListener('click', async function () {
      var on = document.body.classList.toggle('cook'); this.setAttribute('aria-pressed', on);
      this.textContent = on ? L('☀ Kokkemodus på', '☀ Cook mode on') : L('☀ Kokkemodus', '☀ Cook mode');
      if (on) { toast(L('Kokkemodus: større skrift, skjermen blir på', 'Cook mode: larger text, screen stays on')); if (navigator.wakeLock) { try { wake = await navigator.wakeLock.request('screen'); } catch (e) {} } }
      else if (wake) { try { await wake.release(); } catch (e) {} wake = null; }
    });
  }
  // Samtykke: tilbakekall via Googles sertifiserte CMP (AdSense «Personvern og meldinger»)
  var rs = $('#consentReset');
  if (rs) rs.addEventListener('click', function () {
    if (window.googlefc && typeof window.googlefc.showRevocationMessage === 'function') {
      window.googlefc.showRevocationMessage();
    } else if (window.googlefc && window.googlefc.callbackQueue) {
      window.googlefc.callbackQueue.push(function () {
        if (window.googlefc && typeof window.googlefc.showRevocationMessage === 'function') window.googlefc.showRevocationMessage();
      });
    } else {
      toast(L('Samtykkevalg styres via Google-banneren eller nettleserinnstillingene dine.', 'Consent choices are managed via the Google banner or your browser settings.'));
    }
  });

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

  // ---------- Barnekokebok: filter på /barn/ ----------
  var bgrid = $('#barnGrid');
  if (bgrid) (function () {
    var bst = { q: '', lv: 'all', noOvn: false, noPlate: false, noKniv: false, quick: false };
    function applyBarn() {
      var cards = $$('.barn-card', bgrid), n = 0, q = bst.q.trim().toLowerCase();
      cards.forEach(function (c) {
        var h = ' ' + (c.dataset.help || '') + ' ';
        var ok = (bst.lv === 'all' || c.dataset.level === bst.lv) &&
          (!bst.noOvn || h.indexOf(' ovn ') === -1) &&
          (!bst.noPlate || h.indexOf(' plate ') === -1) &&
          (!bst.noKniv || h.indexOf(' kniv ') === -1) &&
          (!bst.quick || +c.dataset.min <= 30) &&
          (!q || (c.dataset.search || '').indexOf(q) > -1);
        c.hidden = !ok; if (ok) n++;
      });
      $('#bCounter').textContent = L('Viser ' + n + ' av ' + cards.length + ' barneoppskrifter', 'Showing ' + n + ' of ' + cards.length + ' kids recipes');
      var any = bst.q || bst.lv !== 'all' || bst.noOvn || bst.noPlate || bst.noKniv || bst.quick;
      $('#bReset').hidden = !any; $('#bEmpty').hidden = n > 0;
      $$('[data-blv]').forEach(function (p) { p.classList.toggle('active', p.dataset.blv === bst.lv); });
      $$('[data-bfilt]').forEach(function (b) {
        var k = b.dataset.bfilt;
        var on = (k === 'no-ovn' && bst.noOvn) || (k === 'no-plate' && bst.noPlate) || (k === 'no-kniv' && bst.noKniv) || (k === 'quick' && bst.quick);
        b.setAttribute('aria-pressed', on);
      });
    }
    $('#bq').addEventListener('input', function (e) { bst.q = e.target.value; applyBarn(); });
    $$('[data-bfilt]').forEach(function (b) {
      b.addEventListener('click', function () {
        var k = b.dataset.bfilt;
        if (k === 'no-ovn') bst.noOvn = !bst.noOvn;
        else if (k === 'no-plate') bst.noPlate = !bst.noPlate;
        else if (k === 'no-kniv') bst.noKniv = !bst.noKniv;
        else if (k === 'quick') bst.quick = !bst.quick;
        applyBarn();
      });
    });
    $('#bPills').addEventListener('click', function (e) { var p = e.target.closest('[data-blv]'); if (p) { bst.lv = p.dataset.blv; applyBarn(); } });
    function bReset() { bst = { q: '', lv: 'all', noOvn: false, noPlate: false, noKniv: false, quick: false }; $('#bq').value = ''; applyBarn(); }
    $('#bReset').addEventListener('click', bReset);
    $('#bEmptyReset').addEventListener('click', bReset);
    applyBarn();
  })();

  // ---------- Barnekokebok: interaktiv 1-steg-om-gangen-visning + timer ----------
  var km = $('#kidModal'), bstepsEl = $('#barn-steps');
  if (km && bstepsEl) (function () {
    var steps = JSON.parse(bstepsEl.textContent || '[]');
    var idx = 0, wake = null, iv = null, rem = 0, tot = 0, running = false, endAt = 0;
    function fmtClock(s) {
      var m = Math.floor(s / 60), sc = s % 60;
      return (m < 10 ? '0' : '') + m + ':' + (sc < 10 ? '0' : '') + sc;
    }
    function beep() {
      try {
        var Ctx = window.AudioContext || window.webkitAudioContext; if (!Ctx) return;
        var ctx = new Ctx();
        [0, 0.22, 0.44].forEach(function (t0) {
          var o = ctx.createOscillator(), g = ctx.createGain();
          o.type = 'sine'; o.frequency.value = 880;
          g.gain.setValueAtTime(0.18, ctx.currentTime + t0);
          g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + t0 + 0.18);
          o.connect(g); g.connect(ctx.destination);
          o.start(ctx.currentTime + t0); o.stop(ctx.currentTime + t0 + 0.19);
        });
      } catch (e) {}
    }
    function stopTimer() { if (iv) { clearInterval(iv); iv = null; } if (running && endAt) rem = Math.max(0, Math.ceil((endAt - Date.now()) / 1000)); running = false; endAt = 0; $('#kmTimerToggle').textContent = L('Start timer', 'Start timer'); }
    function tick() {
      // Teller mot et sluttidspunkt, så timeren ikke går for sakte når skjermen låses eller fanen er i bakgrunnen
      rem = Math.max(0, Math.ceil((endAt - Date.now()) / 1000));
      $('#kmClock').textContent = fmtClock(rem);
      if (rem <= 0) { stopTimer(); $('#kmClock').textContent = '00:00'; beep(); toast(L('Tiden er ute! 🔔', 'Time is up! 🔔')); }
    }
    document.addEventListener('visibilitychange', function () { if (running && !document.hidden) tick(); });
    function renderStep() {
      stopTimer();
      var done = idx >= steps.length;
      var pct = Math.min(100, Math.round(((done ? steps.length : idx + 1) / steps.length) * 100));
      $('#kmProg').style.width = pct + '%';
      $('#kmPrev').disabled = idx === 0;
      var ki = $('#kmImg');
      if (done) {
        $('#kmCount').textContent = L('Ferdig!', 'Done!');
        $('#kmNum').textContent = '🎉';
        if (ki) ki.hidden = true;
        $('#kmText').textContent = L('Hurra, du klarte det! Rydde litt på benken – og så god appetitt!', 'Hooray, you did it! Tidy up the counter and enjoy!');
        $('#kmTip').hidden = true;
        $('#kmTimerBox').hidden = true;
        $('#kmNext').textContent = L('Lukk visning', 'Close');
        return;
      }
      var s = steps[idx];
      $('#kmCount').textContent = L('Steg ' + s.n + ' av ' + steps.length, 'Step ' + s.n + ' of ' + steps.length);
      $('#kmNum').textContent = s.n;
      if (ki) {
        if (s.img) { ki.src = s.img; ki.hidden = false; }
        else { ki.hidden = true; ki.removeAttribute('src'); }
      }
      $('#kmText').textContent = s.text;
      if (s.tip) { $('#kmTip').textContent = '💡 ' + s.tip; $('#kmTip').hidden = false; }
      else { $('#kmTip').hidden = true; }
      if (s.timer) {
        tot = s.timer * 60; rem = tot;
        $('#kmClock').textContent = fmtClock(rem);
        $('#kmTimerBox').hidden = false;
      } else { $('#kmTimerBox').hidden = true; }
      $('#kmNext').textContent = (idx === steps.length - 1) ? L('Ferdig! 🎉', 'Finish! 🎉') : L('Neste steg →', 'Next step →');
    }
    async function openModal(startIdx) {
      idx = startIdx || 0;
      km.hidden = false; document.body.style.overflow = 'hidden';
      renderStep();
      if (navigator.wakeLock) { try { wake = await navigator.wakeLock.request('screen'); } catch (e) {} }
    }
    function closeModal() {
      stopTimer(); km.hidden = true; document.body.style.overflow = '';
      if (wake) { try { wake.release(); } catch (e) {} wake = null; }
    }
    $('#startKidsMode').addEventListener('click', function () { openModal(0); });
    var b2 = $('#startKidsMode2'); if (b2) b2.addEventListener('click', function () { openModal(0); });
    $('#kmClose').addEventListener('click', closeModal);
    $('#kmPrev').addEventListener('click', function () { if (idx > 0) { idx -= 1; renderStep(); } });
    $('#kmNext').addEventListener('click', function () { if (idx >= steps.length) closeModal(); else { idx += 1; renderStep(); } });
    $('#kmTimerToggle').addEventListener('click', function () {
      if (running) { stopTimer(); }
      else { if (rem <= 0) rem = tot; running = true; endAt = Date.now() + rem * 1000; $('#kmTimerToggle').textContent = L('Pause', 'Pause'); iv = setInterval(tick, 500); }
    });
    $('#kmTimerReset').addEventListener('click', function () { stopTimer(); rem = tot; $('#kmClock').textContent = fmtClock(rem); });
    document.addEventListener('keydown', function (e) {
      if (km.hidden) return;
      if (e.key === 'Escape') closeModal();
      else if (e.key === 'ArrowRight') $('#kmNext').click();
      else if (e.key === 'ArrowLeft' && idx > 0) $('#kmPrev').click();
    });
    // Klikk på timer-knapp direkte i listen åpner modusen på det steget og starter timeren
    $$('.barn-timer-btn').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        var li = btn.closest('.barn-step');
        var stepIdx = li ? Math.max(0, parseInt(li.id.replace('steg-', ''), 10) - 1) : 0;
        openModal(stepIdx);
        setTimeout(function () { if (!running && rem > 0) $('#kmTimerToggle').click(); }, 150);
      });
    });
  })();

  // Anonym, cookiefri besøksteller (lagrer kun dato + sti + kilde i Supabase)
  (function () {
    var html = document.documentElement, api = html.dataset.api, key = html.dataset.key;
    if (!api || location.protocol === 'file:' || /^(localhost|127\.0\.0\.1)$/.test(location.hostname)) return;
    if (/^\/stats(\/|$)/.test(location.pathname)) return;
    if (/bot|crawl|spider|slurp|lighthouse|headless|google|bing|yandex|duckduck|pinterest|facebookexternalhit|preview/i.test(navigator.userAgent)) return;
    try { if (localStorage.getItem('oppskrift_no_track') === '1') return; } catch (e) {}
    var ref = (document.referrer || '').toLowerCase(), src = 'direct';
    if (ref) {
      if (ref.indexOf('oppskrift.sandvold.as') > -1) src = 'internal';
      else if (ref.indexOf('google.') > -1) src = 'google';
      else if (ref.indexOf('pinterest.') > -1 || ref.indexOf('pin.it') > -1) src = 'pinterest';
      else if (ref.indexOf('bing.') > -1) src = 'bing';
      else if (ref.indexOf('duckduckgo.') > -1) src = 'duckduckgo';
      else if (ref.indexOf('facebook.') > -1 || ref.indexOf('fb.') > -1) src = 'facebook';
      else if (ref.indexOf('instagram.') > -1) src = 'instagram';
      else if (ref.indexOf('reddit.') > -1) src = 'reddit';
      else src = 'other';
    }
    var p = (location.pathname || '/').replace(/index\.html$/, '') || '/';
    var hdr = { 'Content-Type': 'application/json' }; if (key) hdr.apikey = key;
    try { fetch(api + '/oppskrift_track_view', { method: 'POST', headers: hdr, body: JSON.stringify({ p_path: p, p_source: src }), keepalive: true }); } catch (e) {}
  })();
})();
