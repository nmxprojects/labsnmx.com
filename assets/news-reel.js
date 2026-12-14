/* news60 by nmx labs (v84-v85, 14 Dec 2026): on a phone the whole news page becomes a reader like the Inshorts app.
   v85: named news60 by nmx labs, in the red-orange news gradient (the same as the news notifications).
   - One story fills the screen: the picture on top with the NMX Labs pill, the headline, the 60 words, our take when it
     fits, the source, and the date and time (India).
   - Swipe up for the next story. Swipe left, or tap "Tap to know more", for the full story with the original post and the
     links; swipe right or Back to return. The address gets ?story=<id>, so a story can be shared.
   - The topic chips sit at the top. The list button switches to the plain list, and the choice is kept for the visit.
   Only on screens up to 720px wide; on bigger screens the page is the feed from /assets/news-cards.js.
   Built by scripts/build_news.py into /news/; nothing here changes what the page says. */
(function () {
  'use strict';
  var mq = window.matchMedia ? matchMedia('(max-width: 720px)') : null;
  var grid = document.getElementById('nbGrid');
  if (!grid || !mq || !grid.classList.contains('nb-feed')) return;
  var KEY = 'nmx-news-view';
  function get() { try { return sessionStorage.getItem(KEY) || ''; } catch (e) { return ''; } }
  function put(v) { try { sessionStorage.setItem(KEY, v); } catch (e) {} }
  if (/[?&]view=list\b/.test(location.search)) put('list');

  var root = null, track = null, sheet = null, chips = [], list = [], cur = -1, sheetOpen = false;
  var cards = function () { return (window.NMXNews && NMXNews.cards) || [].slice.call(grid.querySelectorAll('.nb-card')); };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function q(c, s) { return c.querySelector(s); }
  function text(el) { return el ? el.textContent.trim() : ''; }
  function tone(c) { return (/\bnb-card--([oyp])\b/.exec(c.className) || [])[1] || 'o'; }

  function whenText(c) {                                         // "9 Dec 2026, 9:32 pm" from the card's own time
    var t = q(c, '.nb-by time'); if (!t) return '';
    return text(t).replace(/^(\d+ \w{3})\w*/, '$1').replace(/\s*IST$/, '');
  }
  function slide(c) {
    var img = q(c, '.nb-media .nb-fig img'), tile = q(c, '.nb-media .nb-tile'), take = q(c, '.nb-take');
    var pic = img ? '<img src="' + esc(img.getAttribute('src')) + '" alt="' + esc(img.getAttribute('alt') || '') + '" decoding="async">' : (tile ? tile.outerHTML : '');
    return '<section class="nr-card nb-card--' + tone(c) + '" data-id="' + esc(c.id) + '">' +
      '<div class="nr-pic">' + pic + '<span class="nr-pill" aria-hidden="true"><b>news60</b> by nmx labs</span></div>' +
      '<div class="nr-txt"><h2>' + esc(text(q(c, 'h3'))) + '</h2>' +
      '<p class="nr-sum">' + esc(text(q(c, '.nb-sum'))) + '</p>' +
      (take ? '<p class="nr-take">' + take.innerHTML + '</p>' : '') +
      '<p class="nr-meta">swipe left for more at <b>' + esc(c.getAttribute('data-src') || '') + '</b> / ' + esc(whenText(c)) + '</p></div>' +
      '<button type="button" class="nr-more"' + (img ? ' style="--nr-bg:url(&quot;' + esc(img.getAttribute('src')) + '&quot;)"' : '') + '>' +
      '<b>Tap to know more</b><span>Tap to read the full story</span></button></section>';
  }
  function fitAll() {                                            // text that doesn't fit gets smaller, then the take steps aside
    [].forEach.call(track.querySelectorAll('.nr-card'), function (s) {
      var t = q(s, '.nr-txt'); if (!t) return;
      s.classList.remove('nr-s1', 'nr-s2', 'nr-notake');
      if (t.scrollHeight > t.clientHeight + 1) s.classList.add('nr-notake');
      if (t.scrollHeight > t.clientHeight + 1) s.classList.add('nr-s1');
      if (t.scrollHeight > t.clientHeight + 1) s.classList.add('nr-s2');
    });
  }
  function fill(keepId) {
    list = cards().filter(function (c) { return !c.hidden; });
    track.innerHTML = list.length ? list.map(slide).join('') : '<p class="nr-empty">Nothing under that filter right now. Try <b>All</b>.</p>';
    fitAll();
    var i = keepId ? list.findIndex(function (c) { return c.id === keepId; }) : 0;
    go(Math.max(0, i), true);
  }
  function go(i, instant) {
    var s = track.children[i]; if (!s) return;
    cur = i; track.scrollTo({ top: s.offsetTop, behavior: instant ? 'auto' : 'smooth' });
  }
  function onScroll() { var h = track.clientHeight || 1; cur = Math.round(track.scrollTop / h); }
  function syncChips() {
    var on = grid.ownerDocument.querySelector('.nb-chip.is-on'), f = on ? on.getAttribute('data-filter') : 'all';
    chips.forEach(function (b) { b.classList.toggle('is-on', b.getAttribute('data-filter') === f); });
  }
  function setUrl(id) {
    try { var p = new URLSearchParams(location.search); if (id) p.set('story', id); else p.delete('story'); var s = p.toString(); history.replaceState(history.state, '', location.pathname + (s ? '?' + s : '')); } catch (e) {}
  }

  /* the full story slides in from the right */
  function openSheet(i) {
    var c = list[i]; if (!c || !window.NMXNews) return;
    sheet.setAttribute('data-tone', tone(c));
    sheet.innerHTML = '<div class="nr-sbar"><button type="button" class="nr-back" aria-label="Back to the news">‹ Back</button><span>' + esc(c.getAttribute('data-src') || '') + '</span></div>' + NMXNews.story(c);
    sheet.hidden = false; sheet.scrollTop = 0; void sheet.offsetWidth; sheet.classList.add('is-on');
    if (!sheetOpen) { try { history.pushState({ nr: 1 }, ''); } catch (e) {} }
    sheetOpen = true; setUrl(c.id);
    try { NMXNews.embeds(sheet); } catch (e) {}
  }
  function closeSheet(fromPop) {
    if (!sheetOpen) return; sheetOpen = false; sheet.classList.remove('is-on'); setUrl('');
    setTimeout(function () { if (!sheetOpen) { sheet.hidden = true; sheet.innerHTML = ''; } }, 320);
    if (!fromPop) { try { if (history.state && history.state.nr) history.back(); } catch (e) {} }
  }

  function swipe(el, fn) {                                       // a sideways swipe; up and down stay scrolling
    var x0 = 0, y0 = 0, t0 = 0, on = false;
    el.addEventListener('touchstart', function (e) { var t = e.touches[0]; x0 = t.clientX; y0 = t.clientY; t0 = Date.now(); on = e.touches.length === 1; }, { passive: true });
    el.addEventListener('touchend', function (e) {
      if (!on) return; on = false; var t = e.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0;
      if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.6 && Date.now() - t0 < 800) fn(dx < 0 ? 'left' : 'right');
    }, { passive: true });
  }

  function build() {
    if (root) return;
    var vars = ['--nb-card', '--nb-chip', '--nb-mute', '--nb-soft', '--nb-g-orange', '--nb-g-green', '--nb-g-pink'], cs = getComputedStyle(grid);
    root = document.createElement('div'); root.className = 'nr'; root.id = 'nmxReel'; root.setAttribute('role', 'region'); root.setAttribute('aria-label', 'news60 by nmx labs');
    vars.forEach(function (v) { root.style.setProperty(v, cs.getPropertyValue(v)); });
    var src = [].slice.call(document.querySelectorAll('.nb-chips .nb-chip'));
    root.innerHTML = '<header class="nr-top"><a class="nr-home" href="/" aria-label="news60 by nmx labs: the NMX Labs home page"><b>news60</b><span>by nmx labs</span></a>' +
      '<div class="nr-chips">' + src.map(function (b) { return '<button type="button" class="nr-chip" data-filter="' + esc(b.getAttribute('data-filter')) + '">' + esc((b.firstChild && b.firstChild.nodeType === 3 ? b.firstChild.textContent : b.textContent).replace(/\d+\s*$/, '').trim()) + '</button>'; }).join('') + '</div>' +
      '<button type="button" class="nr-list" aria-label="Show the news as a list"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 7h14M5 12h14M5 17h14"/></svg></button></header>' +
      '<div class="nr-track" tabindex="-1"></div><aside class="nr-sheet nb-detail" hidden aria-label="The full story"></aside>';
    document.body.appendChild(root);
    track = q(root, '.nr-track'); sheet = q(root, '.nr-sheet'); chips = [].slice.call(root.querySelectorAll('.nr-chip'));
    document.documentElement.classList.add('nr-on');
    chips.forEach(function (b) {
      b.addEventListener('click', function () {
        var o = document.querySelector('.nb-chips .nb-chip[data-filter="' + b.getAttribute('data-filter') + '"]'); if (o) o.click();
        setTimeout(function () { syncChips(); fill(); }, 30);
      });
    });
    q(root, '.nr-list').addEventListener('click', function () { put('list'); destroy(); });
    track.addEventListener('scroll', onScroll, { passive: true });
    track.addEventListener('click', function (e) {
      if (e.target.closest('a')) return;
      var s = e.target.closest('.nr-card'); if (!s) return;
      if (e.target.closest('.nr-more, .nr-txt')) openSheet([].indexOf.call(track.children, s));
    });
    swipe(track, function (d) { if (d === 'left') openSheet(cur); });
    swipe(sheet, function (d) { if (d === 'right') closeSheet(); });
    sheet.addEventListener('click', function (e) { if (e.target.closest('.nr-back')) closeSheet(); });
    window.addEventListener('popstate', onPop);
    window.addEventListener('resize', onResize);
    syncChips();
    var m = /[?&]story=([^&#]+)/.exec(location.search), want = m ? decodeURIComponent(m[1]) : '';
    fill(want);
    if (want && list[cur] && list[cur].id === want) openSheet(cur);
  }
  function onPop() { if (sheetOpen) closeSheet(true); }
  var rt = 0; function onResize() { clearTimeout(rt); rt = setTimeout(function () { if (!root) return; var id = list[cur] && list[cur].id; fitAll(); go(Math.max(0, list.findIndex(function (c) { return c.id === id; })), true); }, 120); }
  function destroy() {
    if (!root) return;
    window.removeEventListener('popstate', onPop); window.removeEventListener('resize', onResize);
    root.remove(); root = null; sheetOpen = false; document.documentElement.classList.remove('nr-on'); setUrl('');
    addBack();
  }
  function addBack() {                                           // the list on a phone: one tap back to the reader
    if (document.getElementById('nrBack')) return;
    var b = document.createElement('button'); b.type = 'button'; b.id = 'nrBack'; b.className = 'nr-open'; b.textContent = 'Read one story at a time';
    b.addEventListener('click', function () { put(''); b.remove(); build(); });
    var chipsRow = document.querySelector('.nb-chips'); (chipsRow || grid).parentNode.insertBefore(b, chipsRow || grid);
  }
  function start() {
    if (!mq.matches) return;
    if (get() === 'list') { addBack(); return; }
    build();
  }
  function change() {
    if (mq.matches) { if (!root && get() !== 'list') build(); }
    else { if (root) { root.remove(); root = null; document.documentElement.classList.remove('nr-on'); } var b = document.getElementById('nrBack'); if (b) b.remove(); }
  }
  if (mq.addEventListener) mq.addEventListener('change', change); else if (mq.addListener) mq.addListener(change);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
