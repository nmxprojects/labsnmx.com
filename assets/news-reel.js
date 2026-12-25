/* news60 by nmx labs (v84-v85, 14 Dec 2026): on a phone the whole news page becomes a reader like the Inshorts app.
   v85: named news60 by nmx labs, in the red-orange news gradient (the same as the news notifications).
   - One story fills the screen: the picture on top with the NMX Labs pill, the headline, the 60 words, our take when it
     fits, the source, and the date and time (India).
   - Swipe up for the next story. Swipe left, or tap "Tap to know more", for the full story with the original post and the
     links; swipe right or Back to return. The address gets ?story=<id>, so a story can be shared.
   - The topic chips sit at the top. ☰ opens the site menu (v86; it used to switch to a list, which then stuck for the visit).
   - v86: on a phone the page is always this reader, however you arrive. The headphones read the news out in a woman's voice in
     Indian English, story after story, moving on by itself; Listen in a full story reads that story.
   Only on screens up to 720px wide; on bigger screens the page is the feed from /assets/news-cards.js.
   Built by scripts/build_news.py into /news/; nothing here changes what the page says. */
/* v131 (25 Dec 2026): two quick taps on a picture give the story a heart, like people already do on Instagram (said once, after the third story).
   After a first heart or share, one place to follow, once a visit, shared with assets/after.js so nobody is asked twice. After the last
   story there is an end: send news60 to a friend, follow, or start again. A heart count shows from five up. */
(function () {
  'use strict';
  var mq = window.matchMedia ? matchMedia('(max-width: 720px)') : null;
  var grid = document.getElementById('nbGrid');
  if (!grid || !mq || !grid.classList.contains('nb-feed')) return;
  try { sessionStorage.removeItem('nmx-news-view'); } catch (e) {}   // v86: the old list choice is gone for good
  var SP = function () { return window.NMXSpeak || null; }, listening = false, spoke = -1;

  /* v90 (14 Dec 2026): swipe left or right for the next or previous story, swipe up for the full story (down closes it);
     like and share on every story; and, between stories, a full-page card to turn on news alerts or get email, with a close
     button. Every card view, close, like and share goes to the visit log (window.nmxEvent) for the dashboard. */
  var root = null, track = null, sheet = null, chips = [], list = [], cur = -1, sheetOpen = false;
  var slides = [], pos = 0;                                      // what the track holds, in order: { k: 'story', i } or { k: 'card', n }
  var cards = function () { return (window.NMXNews && NMXNews.cards) || [].slice.call(grid.querySelectorAll('.nb-card')); };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function q(c, s) { return c.querySelector(s); }
  function text(el) { return el ? el.textContent.trim() : ''; }
  function tone(c) { return (/\bnb-card--([oyp])\b/.exec(c.className) || [])[1] || 'o'; }

  function whenText(c) {                                         // "9 Dec 2026, 9:32 pm" from the card's own time
    var t = q(c, '.nb-by time'); if (!t) return '';
    return text(t).replace(/^(\d+ \w{3})\w*/, '$1').replace(/\s*IST$/, '');
  }
  /* v93 (15 Dec 2026): a story with a photo runs from the very top (behind the topic bar) and fades into a ground taken from the
     bottom of its own picture, never a hard edge: a dark scene continues dark with white words, a light scene continues light
     with black words. The full story opens from a black rounded button. Pictures made for it are 4:5 with calm space below
     (data-tall on the card's picture); older wide ones fade the same way. No NMX take here: news60 is the news, from the source. */
  var TONES = {};
  function toneOf(img) {                                         // the colour at the bottom of the picture, and whether it is light
    var k = img.currentSrc || img.src; if (TONES[k]) return TONES[k];
    try {
      var c = document.createElement('canvas'); c.width = 20; c.height = 25; var g = c.getContext('2d');
      g.drawImage(img, 0, 0, 20, 25); var d = g.getImageData(2, 22, 16, 3).data, r = 0, gr = 0, b = 0, n = d.length / 4;   // the bottom edge
      for (var i = 0; i < d.length; i += 4) { r += d[i]; gr += d[i + 1]; b += d[i + 2]; }
      r /= n; gr /= n; b /= n; var L = (0.2126 * r + 0.7152 * gr + 0.0722 * b) / 255, light = L > 0.55, f;
      if (light && L < 0.7) { f = (0.7 - L) / (1 - L); r += (255 - r) * f; gr += (255 - gr) * f; b += (255 - b) * f; }   // the picture's own colour, only
      else if (!light && L > 0.24) { f = 0.24 / L; r *= f; gr *= f; b *= f; }                                         // nudged where words wouldn't read
      return (TONES[k] = { ground: 'rgb(' + [r, gr, b].map(Math.round).join(',') + ')', light: light });
    } catch (e) { return null; }
  }
  function tones() {
    [].forEach.call(track.querySelectorAll('.nr-photo .nr-pic>img'), function (img) {
      var card = img.closest('.nr-card'), go = function () { var t = toneOf(img); if (!t) return; card.style.setProperty('--nr-ground', t.ground); card.classList.toggle('nr-light', t.light); };
      if (img.complete && img.naturalWidth) go(); else img.addEventListener('load', go, { once: true });
    });
  }
  function slide(c) {
    var img = q(c, '.nb-media .nb-fig img'), tile = q(c, '.nb-media .nb-tile'), take = q(c, '.nb-take');
    var src = img ? (img.getAttribute('data-tall') || img.getAttribute('src')) : '', tall = !!(img && img.getAttribute('data-tall'));
    var pic = img ? '<img data-src="' + esc(src) + '" alt="' + esc(img.getAttribute('alt') || '') + '" decoding="async">' : (tile ? tile.outerHTML : '');
    return '<section class="nr-card nb-card--' + tone(c) + (img ? ' nr-photo' + (tall ? ' nr-tall' : '') : '') + '" data-id="' + esc(c.id) + '">' +
      '<div class="nr-pic">' + pic + '</div>' +                                                      // v93: no second news60 label
      '<div class="nr-txt"><h2>' + esc(text(q(c, 'h3'))) + '</h2>' +
      '<p class="nr-sum">' + esc(text(q(c, '.nb-sum'))) + '</p>' +
      '<p class="nr-meta">' + esc(c.getAttribute('data-src') || '') + ' / ' + esc(whenText(c)) + '</p></div>' +
      '<div class="nr-foot"><button type="button" class="nr-more"><b>Tap to read the full news</b></button>' + acts(c) + '</div></section>';   // v93: like and share beside it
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
    slides = []; var at = cardSpots(list.length);
    list.forEach(function (c, i) { slides.push({ k: 'story', i: i }); if (at.indexOf(i + 1) > -1) slides.push({ k: 'card', n: at.indexOf(i + 1) + 1 }); });
    if (list.length > 2) slides.push({ k: 'end' });                       // v131
    track.innerHTML = list.length ? slides.map(function (x) { return x.k === 'story' ? slide(list[x.i]) : x.k === 'end' ? endHTML() : cardHTML(x.n); }).join('') : '<p class="nr-empty">Nothing under that filter right now. Try <b>All</b>.</p>';
    fitAll(); castIn(); tones();   // v93
    var i = keepId ? list.findIndex(function (c) { return c.id === keepId; }) : 0;
    goStory(Math.max(0, i), true); lastPos = pos;
    list.forEach(function (c) { paintLike(c, track); }); likeCount(list[cur]);
  }
  function posOf(i) { for (var k = 0; k < slides.length; k++) if (slides[k].k === 'story' && slides[k].i === i) return k; return 0; }
  function goStory(i, instant) { go(posOf(i), instant); }
  function near(p) {                                             // v133: this picture first, then the three after it; the rest wait until they are close
    for (var k = p; k <= p + 3; k++) load(k, k === p); load(p - 1);
  }
  function load(k, first) { var s = track.children[k], im = s && s.querySelector('.nr-pic>img[data-src]'); if (!im) return; if (first) im.setAttribute('fetchpriority', 'high'); im.src = im.getAttribute('data-src'); im.removeAttribute('data-src'); }
  function go(p, instant) {
    var s = track.children[p]; if (!s) return; near(p);
    pos = p; cur = slides[p] && slides[p].k === 'story' ? slides[p].i : cur;
    track.scrollTo({ left: s.offsetLeft, behavior: instant ? 'auto' : 'smooth' });
  }
  var st = 0, lastPos = 0;
  function onScroll() {
    var w = track.clientWidth || 1; pos = Math.round(track.scrollLeft / w);
    var x = slides[pos]; if (x && x.k === 'story') cur = x.i; near(pos);
    clearTimeout(st); st = setTimeout(settled, 180);
  }
  function settled() {                                           // a swipe has come to rest on a slide
    var x = slides[pos], was = slides[lastPos];
    if (was && was.k === 'card' && lastPos !== pos) cardLeft(track.children[lastPos]);
    lastPos = pos;
    if (!x) return;
    if (x.k === 'end') { folOff(); stopListen(); ev('news_end', String(list.length)); return; }
    if (x.i === 3 && !rd('nmx-n60-tap') && !rd('nmx_liked_' + likeSlug(list[x.i]))) { wr('nmx-n60-tap', '1'); toast('Like a story? Tap its picture twice.'); }
    if (x.k === 'card') { cardSeen(track.children[pos]); if (listening) { var nx = slides[pos + 1]; if (nx) go(pos + 1); } return; }
    likeCount(list[x.i], track.children[pos]);
    if (listening && cur !== spoke) readCard(cur);                 // swiped while listening: read the new one
  }
  /* v86: listen. One story after another, in Indian English, moving on by itself */
  function cardText(c) { var t = q(c, '.nb-take'); return text(q(c, 'h3')) + '. ' + text(q(c, '.nb-sum')) + (t ? ' Our take: ' + t.textContent.replace(/^NMX take:\s*/, '') : ''); }
  function readCard(i) {
    var c = list[i]; if (!c || !SP()) return stopListen();
    spoke = i; markReading();
    SP().say(cardText(c), function () {
      if (!listening) return;
      if (i + 1 < list.length) { spoke = i + 1; goStory(i + 1); setTimeout(function () { if (listening) readCard(i + 1); }, 450); }
      else stopListen();
    });
  }
  function markReading() { [].forEach.call(track.querySelectorAll('.nr-card'), function (x) { x.classList.toggle('is-reading', listening && list[spoke] && x.getAttribute('data-id') === list[spoke].id); }); }
  function startListen() { if (!SP()) return; listening = true; var b = q(root, '.nr-listen'); if (b) { b.classList.add('is-on'); b.setAttribute('aria-pressed', 'true'); } readCard(cur < 0 ? 0 : cur); }
  function stopListen() { listening = false; spoke = -1; if (SP()) SP().stop(); var b = root && q(root, '.nr-listen'); if (b) { b.classList.remove('is-on'); b.setAttribute('aria-pressed', 'false'); } if (track) markReading(); }
  /* v86: ☰ opens the site's own menu; the reader steps aside until it closes */
  function openMenu() {
    var bg = document.getElementById('navBurger'); if (!bg) { location.href = '/'; return; }
    stopListen(); document.documentElement.classList.add('nr-menu-open'); bg.click();
    var mo = new MutationObserver(function () { if (bg.getAttribute('aria-expanded') !== 'true') { document.documentElement.classList.remove('nr-menu-open'); mo.disconnect(); } });
    mo.observe(bg, { attributes: true, attributeFilter: ['aria-expanded'] });
    setTimeout(function () { if (bg.getAttribute('aria-expanded') !== 'true') { document.documentElement.classList.remove('nr-menu-open'); mo.disconnect(); } }, 600);
  }
  function syncChips() {
    var on = grid.ownerDocument.querySelector('.nb-chip.is-on'), f = on ? on.getAttribute('data-filter') : 'all';
    chips.forEach(function (b) { b.classList.toggle('is-on', b.getAttribute('data-filter') === f); });
  }
  function setUrl(id) {
    try { var p = new URLSearchParams(location.search); if (id) p.set('story', id); else p.delete('story'); var s = p.toString(); history.replaceState(history.state, '', location.pathname + (s ? '?' + s : '')); } catch (e) {}
  }

  /* the full story slides up from the bottom (v90) */
  // v133: a story opened by the page's own address (a notification, a shared link) adds no step of its own, so one press on Back leaves the page.
  function openSheet(i, how) {
    var c = list[i]; if (!c || !window.NMXNews) return;
    sheet.setAttribute('data-tone', tone(c));
    stopListen();
    sheet.innerHTML = '<div class="nr-sbar"><button type="button" class="nr-back" aria-label="Back to the news">‹ Back</button><span>' + esc(c.getAttribute('data-src') || '') + '</span>' +
      '<span class="nr-sacts">' + acts(c, true) + (SP() ? '<button type="button" class="nr-slisten" aria-label="Listen to this story">Listen</button>' : '') + '</span></div>' + NMXNews.story(c);
    paintLike(c, sheet);
    var fi = sheet.querySelector('.nb-fig img[data-tall]');                                     // v94: the full story shows the picture's subject
    if (fi) { fi.src = fi.getAttribute('data-tall'); fi.classList.add('is-tall'); fi.removeAttribute('loading'); }
    sheet.hidden = false; sheet.scrollTop = 0; void sheet.offsetWidth; sheet.classList.add('is-on');
    if (!sheetOpen) { try { if (how === 'link') history.replaceState({ nr: 1 }, ''); else if (how !== 'address') history.pushState({ nr: 1 }, ''); } catch (e) {} }
    sheetOpen = true; setUrl(c.id);
    try { NMXNews.embeds(sheet); } catch (e) {}
  }
  function closeSheet(fromPop) {
    if (!sheetOpen) return; sheetOpen = false; sheet.classList.remove('is-on'); setUrl(''); if (SP()) SP().stop();
    setTimeout(function () { if (!sheetOpen) { sheet.hidden = true; sheet.innerHTML = ''; } }, 320);
    if (!fromPop) { try { if (history.state && history.state.nr) history.back(); } catch (e) {} }
  }

  function swipe(el, fn) {                                       // which way a quick swipe went: left, right, up or down
    var x0 = 0, y0 = 0, t0 = 0, on = false, top0 = 0;
    el.addEventListener('touchstart', function (e) { var t = e.touches[0]; x0 = t.clientX; y0 = t.clientY; t0 = Date.now(); on = e.touches.length === 1; top0 = el.scrollTop; }, { passive: true });
    el.addEventListener('touchend', function (e) {
      if (!on) return; on = false; var t = e.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0;
      if (e.target.closest && e.target.closest('input, textarea, select')) return;
      if (Date.now() - t0 > 900) return;
      if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.6) fn(dx < 0 ? 'left' : 'right', top0);
      else if (Math.abs(dy) > 60 && Math.abs(dy) > Math.abs(dx) * 1.4) fn(dy < 0 ? 'up' : 'down', top0);
    }, { passive: true });
  }

  /* ---------------------------------------------------------------- v90: like and share */
  var HEART = 'M12 20.6s-7.6-4.6-9.4-9.3C1.4 8.1 3.4 4.6 6.9 4.6c2.1 0 3.6 1.2 5.1 3 1.5-1.8 3-3 5.1-3 3.5 0 5.5 3.5 4.3 6.7-1.8 4.7-9.4 9.3-9.4 9.3z';
  function ev(t, d) { try { if (typeof window.nmxEvent === 'function') window.nmxEvent(t, d); } catch (e) {} }
  function rd(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function wr(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, String(v)); } catch (e) {} }
  function likeSlug(c) { return ('news-' + String(c.id || '')).toLowerCase().replace(/[^a-z0-9-]+/g, '-').slice(0, 120); }   // the likes backend takes [a-z0-9-]
  function anon() { var a = rd('nmx_anon_id'); if (!a) { a = 'a' + Math.random().toString(36).slice(2) + Date.now().toString(36); wr('nmx_anon_id', a); } return a; }
  function backend() { var cfg = window.NMX_CFG || {}, u = String(cfg.BACKEND_URL || ''); return u && (typeof window.NMX_backendReady !== 'function' || window.NMX_backendReady()) ? u : ''; }
  function acts(c, small) {
    return '<span class="nr-acts' + (small ? ' nr-acts--s' : '') + '"><button type="button" class="nr-like" data-like="' + esc(c.id) + '" aria-pressed="false" aria-label="Like this story">' +
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + HEART + '"/></svg><span class="nr-likes"></span></button>' +
      '<button type="button" class="nr-share" data-share="' + esc(c.id) + '" aria-label="Share this story"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3M7 8l5-5 5 5M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg></button></span>';
  }
  function paintLike(c, scope) {
    var k = likeSlug(c), on = rd('nmx_liked_' + k) === '1', n = rd('nmx_like_count_' + k);
    [].forEach.call((scope || root).querySelectorAll('[data-like="' + (window.CSS && CSS.escape ? CSS.escape(c.id) : c.id) + '"]'), function (b) {
      b.classList.toggle('is-on', on); b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', on ? 'You liked this story' : 'Like this story');
      var el = b.querySelector('.nr-likes'); if (el) el.textContent = n && +n > 4 ? (+n > 999 ? (Math.round(+n / 100) / 10) + 'k' : n) : '';
    });
  }
  var asked = {};
  function likeCount(c, scope) {                                  // the count, once per story per visit; the cached one paints first
    if (!c) return; paintLike(c, scope); var k = likeSlug(c), b = backend(); if (!b || asked[k]) return; asked[k] = 1;
    fetch(b + '?action=likes&slug=' + encodeURIComponent(k), { cache: 'no-store' }).then(function (r) { return r.json(); })
      .then(function (d) { if (d && d.ok && d.likes != null) { wr('nmx_like_count_' + k, d.likes); paintLike(c); } }).catch(function () {});
  }
  function toggleLike(c, btn) {
    var k = likeSlug(c), on = rd('nmx_liked_' + k) !== '1', n = Math.max(0, (+rd('nmx_like_count_' + k) || 0) + (on ? 1 : -1));
    wr('nmx_liked_' + k, on ? '1' : null); wr('nmx_like_count_' + k, n); paintLike(c);
    if (on && btn) { btn.classList.remove('is-pop'); void btn.offsetWidth; btn.classList.add('is-pop'); if (navigator.vibrate) { try { navigator.vibrate(12); } catch (e) {} } }
    if (on) { ev('heart', '/news/' + c.id + '/'); setTimeout(function () { follow('heart'); }, 900); }
    var b = backend(); if (!b) return;
    fetch(b, { method: 'POST', body: new URLSearchParams({ action: on ? 'like' : 'unlike', slug: k, id: anon(), v: (window.NMX_CFG || {}).BACKEND_VERSION || '' }) })
      .then(function (r) { return r.json(); }).then(function (d) { if (d && d.ok && d.likes != null) { wr('nmx_like_count_' + k, d.likes); paintLike(c); } }).catch(function () {});
  }
  function toast(msg) {
    var t = q(root, '.nr-toast'); if (!t) { t = document.createElement('div'); t.className = 'nr-toast'; t.setAttribute('role', 'status'); root.appendChild(t); }
    t.textContent = msg; t.classList.add('is-on'); clearTimeout(t._h); t._h = setTimeout(function () { t.classList.remove('is-on'); }, 2200);
  }
  function share(c) {
    var url = location.origin + '/news/?story=' + encodeURIComponent(c.id) + '&utm_source=phone&utm_medium=social&utm_campaign=share', title = text(q(c, 'h3'));
    var data = { title: title + ' | news60 by nmx labs', text: title, url: url };
    if (navigator.share) { navigator.share(data).then(function () { ev('share', 'device|/news/' + c.id + '/'); follow('share'); }).catch(function () {}); return; }
    var done = function () { toast('Link copied. Paste it anywhere.'); ev('share', 'copy|/news/' + c.id + '/'); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () { prompt('Copy this link:', url); });
    else prompt('Copy this link:', url);
  }
  /* v131: two quick taps on the picture */
  var tapAt = 0, tapOn = null;
  function picTap(e) {
    var s = e.target.closest('.nr-card'); if (!s || s.classList.contains('nr-ad') || !e.target.closest('.nr-pic')) return false;
    var now = Date.now(), twice = tapOn === s && now - tapAt < 340, c; tapOn = s; tapAt = twice ? 0 : now; if (!twice) return true;
    c = byId(s.getAttribute('data-id')); if (!c) return true;
    var h = document.createElement('span'); h.className = 'nr-big'; h.setAttribute('aria-hidden', 'true'); h.innerHTML = '<svg viewBox="0 0 24 24"><path d="' + HEART + '"/></svg>'; s.appendChild(h); setTimeout(function () { h.remove(); }, 900);
    if (rd('nmx_liked_' + likeSlug(c)) !== '1') toggleLike(c, q(s, '.nr-like'));                  // a second pair of taps never takes a heart back
    return true;
  }
  /* v131: one place to follow, once a visit; the same memory as assets/after.js */
  var PLACES = [['instagram', 'We post these on Instagram too', 'Follow', 'https://www.instagram.com/_nmxlabs/'], ['youtube', 'Prefer to watch? We’re on YouTube', 'Subscribe', 'https://www.youtube.com/channel/UC-Y-8OmJ7tm285GW8VNRBwQ?sub_confirmation=1']], folT = 0;
  function mem() { try { return JSON.parse(rd('nmx-after') || '{}') || {}; } catch (e) { return {}; } }
  function folOff() { var f = root && q(root, '.nr-fol'); clearTimeout(folT); if (f) f.remove(); }
  function follow(why) {
    var st = mem(), g; try { if (sessionStorage.getItem('nmx-after')) return; } catch (e) {}
    if (!root || sheetOpen || Date.now() - (st.no || 0) < 30 * DAY) return;
    g = PLACES.filter(function (x) { return !st[x[0]]; })[0]; if (!g) return;
    st[g[0]] = Date.now(); wr('nmx-after', JSON.stringify(st)); try { sessionStorage.setItem('nmx-after', '1'); } catch (e) {} ev('follow_shown', g[0] + '|' + why + '|news60');
    folOff(); var f = document.createElement('div'); f.className = 'nr-fol'; f.setAttribute('role', 'status');
    f.innerHTML = '<span class="nr-lg" style="--l:url(/assets/icons/brand/' + g[0] + '.svg)" aria-hidden="true"></span><b>' + g[1] + '</b><a href="' + g[3] + '" target="_blank" rel="noopener" data-fol="' + g[0] + '">' + g[2] + '</a><button type="button" data-folno aria-label="No thanks">✕</button>';
    root.appendChild(f); void f.offsetWidth; f.classList.add('is-on'); folT = setTimeout(folOff, 12000);
  }
  function folClick(e) {
    var a = e.target.closest('[data-fol]'); if (a) { ev('follow_tap', a.getAttribute('data-fol') + '|news60|/news/'); setTimeout(folOff, 400); return true; }
    if (e.target.closest('[data-folno]')) { var st = mem(); st.no = Date.now(); wr('nmx-after', JSON.stringify(st)); ev('follow_no', 'news60'); folOff(); return true; }
    if (e.target.closest('[data-n60wa]')) { ev('share', 'whatsapp|/news/'); return true; }
    if (e.target.closest('[data-n60top]')) { goStory(0); return true; }
    return false;
  }
  /* v131: the end of the stories */
  function endHTML() {
    var url = location.origin + '/news/?utm_source=whatsapp&utm_medium=social&utm_campaign=share';
    return '<section class="nr-card nr-ad nr-end" aria-label="The end of the news"><div class="nr-ad-txt"><h2>That’s all the news for now.</h2><p class="nr-ad-sub">We add new stories through the day.</p>' +
      '<a class="nr-ad-go nr-end-wa" data-n60wa target="_blank" rel="noopener" href="https://wa.me/?text=' + esc(encodeURIComponent('news60: the day’s AI, brand and marketing news, a minute a story\n' + url)) + '"><span class="nr-lg" style="--l:url(/assets/icons/brand/whatsapp.svg)" aria-hidden="true"></span>Send news60 to a friend</a>' +
      '<div class="nr-end-row"><a href="https://www.instagram.com/_nmxlabs/" target="_blank" rel="noopener" data-fol="instagram"><span class="nr-lg" style="--l:url(/assets/icons/brand/instagram.svg)" aria-hidden="true"></span>Instagram</a>' +
      '<a href="https://www.youtube.com/channel/UC-Y-8OmJ7tm285GW8VNRBwQ?sub_confirmation=1" target="_blank" rel="noopener" data-fol="youtube"><span class="nr-lg" style="--l:url(/assets/icons/brand/youtube.svg)" aria-hidden="true"></span>YouTube</a></div>' +
      '<a class="nr-end-blog" href="/blog/">Read something longer</a><button type="button" class="nr-ad-later" data-n60top>Back to the first story</button></div></section>';
  }
  function byId(id) { for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i]; return null; }
  function actClick(e) {
    var lb = e.target.closest('[data-like]'), sb = e.target.closest('[data-share]');
    if (lb) { var c = byId(lb.getAttribute('data-like')); if (c) toggleLike(c, lb); e.stopPropagation(); return true; }
    if (sb) { var c2 = byId(sb.getAttribute('data-share')); if (c2) share(c2); e.stopPropagation(); return true; }
    return false;
  }

  /* ---------------------------------------------------------------- v90: the full-page card between stories */
  // After the 5th story, and after the 15th if they did nothing the first time. Not when they already get both email and
  // news alerts; not for 3 days after they close it; at most twice a day. Swiping past it is fine: it just moves on.
  var DAY = 864e5;
  function pushAvail() {
    var E = window.NMX_ENGAGE, st = E && E.pushState && E.pushState();
    return !!(E && E.pushOn && E.follow && 'Notification' in window && 'serviceWorker' in navigator && 'PushManager' in window && Notification.permission === 'default' && !(st && st.endpoint));
  }
  function mailAvail() { return !(window.NMX_SIGNUP && NMX_SIGNUP.subscribed()); }
  function cardSpots(n) {
    if (!pushAvail() && !mailAvail()) return [];
    if (Date.now() - (+rd('nmx-n60-closed') || 0) < 3 * DAY) return [];
    var seen = []; try { seen = JSON.parse(rd('nmx-n60-seen') || '[]') || []; } catch (e) {}
    var today = seen.filter(function (t) { return Date.now() - t < DAY; }).length;
    var at = [];
    if (today < 2 && n > 6) at.push(5);
    if (today < 1 && n > 16) at.push(15);
    return at;
  }
  function cardHTML(n) {
    var L = window.NMX_SIGNUP && NMX_SIGNUP.line ? NMX_SIGNUP.line('news') : { h: 'The next big story, before your feed has it.', s: 'One email when there’s news worth your time. Unsubscribe in one tap.', b: 'Count me in', fb: 1 };
    var push = pushAvail(), mail = mailAvail();   // both are checked again when the card comes on screen (the scripts may still be loading)
    return '<section class="nr-card nr-ad" data-card="' + n + '"' + (L.fb ? ' data-fb="1"' : '') + ' aria-label="Get news60 by nmx labs">' +
      '<div class="nr-ad-art"><span class="nr-pill" aria-hidden="true"><b>news60</b> by nmx labs</span><img class="nr-ad-cast" alt="" aria-hidden="true" hidden></div>' +
      '<button type="button" class="nr-ad-x" data-adx aria-label="Close">✕</button>' +
      '<div class="nr-ad-txt"><p class="nr-ad-kick">You’ve read ' + (n === 1 ? 'five' : 'fifteen') + ' stories. Nice.</p><h2>' + esc(L.h) + '</h2>' +
      '<p class="nr-ad-sub">' + esc(push && mail ? 'Pick one, or both. Switch off whenever you like.' : L.s) + '</p>' +
      ('<button type="button" class="nr-ad-go" data-adpush' + (push ? '' : ' hidden') + '><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9M10.3 21a1.9 1.9 0 0 0 3.4 0"/></svg>Turn on news alerts</button>') +
      ('<form class="nr-ad-f" novalidate' + (mail ? '' : ' hidden') + '><label class="nr-ad-sr" for="nrAdE' + n + '">Email address</label><input id="nrAdE' + n + '" type="email" name="email" autocomplete="email" inputmode="email" placeholder="Your email" required>' +
        '<button type="submit">' + esc(L.b || 'Count me in') + '</button></form>') +
      '<p class="nr-ad-note" role="status" aria-live="polite"></p>' +
      '<button type="button" class="nr-ad-later" data-adx>Not now, keep reading</button></div></section>';
  }
  function castIn() {                                              // the newsletter cast, peeking over the card
    if (!window.NMX_SIGNUP || !NMX_SIGNUP.cast || !track.querySelector('.nr-ad')) return;
    NMX_SIGNUP.cast().then(function (c) {
      if (!c || !c.length) return;
      [].forEach.call(track.querySelectorAll('.nr-ad-cast:not([src])'), function (img, k) { img.src = c[(Math.floor(Math.random() * c.length) + k) % c.length]; img.onload = function () { img.hidden = false; }; });
    }).catch(function () {});
  }
  function syncCard(el) {                                         // what this reader can still turn on, now that everything has loaded
    var pb = q(el, '[data-adpush]'), f = q(el, '.nr-ad-f'), push = pushAvail(), mail = mailAvail();
    if (pb && !el._acted) pb.hidden = !push; if (f && !el._acted) f.hidden = !mail;
    if (el.getAttribute('data-fb') && window.NMX_SIGNUP && NMX_SIGNUP.line) {
      var L = NMX_SIGNUP.line('news'); el.removeAttribute('data-fb');
      q(el, 'h2').textContent = L.h; if (f) q(f, 'button').textContent = L.b; if (!(push && mail)) q(el, '.nr-ad-sub').textContent = L.s;
    }
    if (push && mail) q(el, '.nr-ad-sub').textContent = 'Pick one, or both. Switch off whenever you like.';
    return push || mail;
  }
  function cardSeen(el) {
    if (!el || el._seen) return;
    var ci = q(el, '.nr-ad-cast'); if (ci && !ci.getAttribute('src')) castIn();   // the characters, if they weren't loaded yet
    if (!syncCard(el)) { var p = [].indexOf.call(track.children, el); slides.splice(p, 1); el.remove(); go(Math.min(p, slides.length - 1), true); lastPos = pos; return; }   // nothing left to offer
    el._seen = 1; el._t0 = Date.now();
    var seen = []; try { seen = JSON.parse(rd('nmx-n60-seen') || '[]') || []; } catch (e) {}
    seen.push(Date.now()); wr('nmx-n60-seen', JSON.stringify(seen.slice(-10)));
    ev('n60_card_shown', 'news60|after ' + (el.getAttribute('data-card') === '1' ? 5 : 15) + (pushAvail() ? '|push' : '') + (mailAvail() ? '|email' : ''));
  }
  function cardLeft(el) { if (el && el._seen && !el._acted && !el._left) { el._left = 1; ev('n60_card_skip', 'news60|' + Math.round((Date.now() - (el._t0 || Date.now())) / 1000) + 's'); } }
  function closeCard(el) {
    if (!el) return; el._acted = 1; wr('nmx-n60-closed', Date.now()); ev('n60_card_close', 'news60');
    var p = [].indexOf.call(track.children, el); slides.splice(p, 1); el.remove();
    [].slice.call(track.querySelectorAll('.nr-ad')).forEach(function (x) { var k = [].indexOf.call(track.children, x); slides.splice(k, 1); x.remove(); });   // closed means closed
    go(Math.min(p, slides.length - 1), true); lastPos = pos;
  }
  function cardClick(e) {
    var el = e.target.closest('.nr-ad'); if (!el) return false;
    if (e.target.closest('[data-adx]')) { closeCard(el); return true; }
    var pb = e.target.closest('[data-adpush]');
    if (pb) {
      el._acted = 1; var note = q(el, '.nr-ad-note');
      NMX_ENGAGE.follow('blog,youtube', 'news60');                 // logs prompt_yes, then push_subscribe or push_denied, with "news60"
      note.textContent = 'Tap Allow in your browser’s pop-up.'; pb.disabled = true;
      var n = 0, h = setInterval(function () {
        var st = NMX_ENGAGE.pushState && NMX_ENGAGE.pushState(), perm = window.Notification && Notification.permission;
        if (st && st.endpoint) { clearInterval(h); note.textContent = 'News alerts are on. The next big story comes to you.'; pb.remove(); }
        else if (perm === 'denied' || ++n > 30) { clearInterval(h); pb.disabled = false; note.textContent = perm === 'denied' ? 'Your browser blocked it. You can allow notifications in the site settings later.' : ''; }
      }, 700);
      return true;
    }
    return e.target.closest('form, input, button') ? true : false;
  }
  function cardSubmit(e) {
    var f = e.target; if (!f.classList || !f.classList.contains('nr-ad-f')) return;
    e.preventDefault();
    var el = f.closest('.nr-ad'), note = q(el, '.nr-ad-note'), btn = q(f, 'button'), email = String(f.email.value || '').trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { note.textContent = 'That email doesn’t look right. Try again?'; return; }
    el._acted = 1; btn.disabled = true; note.textContent = 'Signing you up…';
    (window.NMX_SIGNUP && NMX_SIGNUP.signup ? NMX_SIGNUP.signup(email, 'news60') : Promise.reject(new Error('signup'))).then(function (d) {
      f.remove(); note.textContent = d && d.already ? 'You’re already on the list. Nice.' : 'You’re in. Watch your inbox for a welcome note.';
    }).catch(function () { btn.disabled = false; note.textContent = 'That didn’t go through. Try again in a minute.'; });
  }

  function build() {
    if (root) return;
    var vars = ['--nb-card', '--nb-chip', '--nb-mute', '--nb-soft', '--nb-g-orange', '--nb-g-green', '--nb-g-pink'], cs = getComputedStyle(grid);
    root = document.createElement('div'); root.className = 'nr'; root.id = 'nmxReel'; root.setAttribute('role', 'region'); root.setAttribute('aria-label', 'news60 by nmx labs');
    vars.forEach(function (v) { root.style.setProperty(v, cs.getPropertyValue(v)); });
    var src = [].slice.call(document.querySelectorAll('.nb-chips .nb-chip'));
    root.innerHTML = '<header class="nr-top"><a class="nr-home" href="/" aria-label="news60 by nmx labs: the NMX Labs home page"><b>news60</b><span>by nmx labs</span></a>' +
      '<div class="nr-chips">' + src.map(function (b) { return '<button type="button" class="nr-chip" data-filter="' + esc(b.getAttribute('data-filter')) + '">' + esc((b.firstChild && b.firstChild.nodeType === 3 ? b.firstChild.textContent : b.textContent).replace(/\d+\s*$/, '').trim()) + '</button>'; }).join('') + '</div>' +
      (SP() ? '<button type="button" class="nr-btn nr-listen" aria-pressed="false" aria-label="Listen to the news"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><path d="M4 14h3v6H5a1 1 0 0 1-1-1zM20 14h-3v6h2a1 1 0 0 0 1-1z"/></svg></button>' : '') +
      '<button type="button" class="nr-btn nr-menu" aria-label="Open the site menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 7h14M5 12h14M5 17h14"/></svg></button></header>' +
      '<div class="nr-track" tabindex="-1"></div><aside class="nr-sheet nb-detail" hidden aria-label="The full story"></aside>';
    document.body.appendChild(root);
    track = q(root, '.nr-track'); sheet = q(root, '.nr-sheet'); chips = [].slice.call(root.querySelectorAll('.nr-chip'));
    document.documentElement.classList.add('nr-on');
    chips.forEach(function (b) {
      b.addEventListener('click', function () {
        stopListen(); var o = document.querySelector('.nb-chips .nb-chip[data-filter="' + b.getAttribute('data-filter') + '"]'); if (o) o.click();
        setTimeout(function () { syncChips(); fill(); }, 30);
      });
    });
    q(root, '.nr-menu').addEventListener('click', openMenu);
    var lb = q(root, '.nr-listen'); if (lb) lb.addEventListener('click', function () { if (listening) stopListen(); else startListen(); });
    track.addEventListener('scroll', onScroll, { passive: true });
    track.addEventListener('submit', cardSubmit);
    root.addEventListener('click', folClick);                                                        // v131
    track.addEventListener('click', function (e) {
      if (e.target.closest('a')) return;
      if (actClick(e)) return;
      if (e.target.closest('.nr-end')) return;
      if (cardClick(e)) return;
      if (picTap(e)) return;
      var s = e.target.closest('.nr-card'); if (!s) return;
      var x = slides[[].indexOf.call(track.children, s)];
      if (x && e.target.closest('.nr-more, .nr-txt')) openSheet(x.i);
    });
    swipe(track, function (d) {                                  // v90: up opens the full story; left and right scroll by themselves
      var x = slides[pos]; if (d === 'up' && x && x.k === 'story') openSheet(x.i);
    });
    swipe(sheet, function (d, top0) { if (d === 'down' && top0 <= 0) closeSheet(); });
    document.addEventListener('keydown', function (e) {         // keyboards: arrows move, up opens, Escape closes
      if (!root || (e.target.closest && e.target.closest('input, textarea'))) return;
      if (sheetOpen) { if (e.key === 'Escape') closeSheet(); return; }
      if (e.key === 'ArrowRight') { e.preventDefault(); go(Math.min(slides.length - 1, pos + 1)); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); go(Math.max(0, pos - 1)); }
      else if (e.key === 'ArrowUp' || e.key === 'Enter') { var x = slides[pos]; if (x && x.k === 'story') { e.preventDefault(); openSheet(x.i); } }
    });
    sheet.addEventListener('click', function (e) {
      if (actClick(e)) return;
      if (e.target.closest('.nr-back')) return closeSheet();
      var lb = e.target.closest('.nr-slisten'); if (!lb || !SP()) return;
      if (lb.classList.contains('is-on')) { SP().stop(); lb.classList.remove('is-on'); lb.textContent = 'Listen'; return; }
      lb.classList.add('is-on'); lb.textContent = 'Stop';
      SP().say(window.NMXStoryText ? NMXStoryText(sheet) : sheet.textContent, function () { lb.classList.remove('is-on'); lb.textContent = 'Listen'; });
    });
    window.addEventListener('popstate', onPop);
    window.addEventListener('hashchange', function () {                // a link to a story on this same page
      var id = decodeURIComponent(location.hash.slice(1)), i = list.findIndex(function (c) { return c.id === id; });
      if (i > -1) { goStory(i, true); cur = i; openSheet(i, 'link'); }
    });
    window.addEventListener('resize', onResize);
    syncChips();
    var m = /[?&]story=([^&#]+)/.exec(location.search), want = m ? decodeURIComponent(m[1]) : (location.hash ? decodeURIComponent(location.hash.slice(1)) : '');
    fill(want);
    if (want && list[cur] && list[cur].id === want) openSheet(cur, 'address');
  }
  function onPop() { if (sheetOpen) closeSheet(true); }
  var rt = 0; function onResize() { clearTimeout(rt); rt = setTimeout(function () { if (!root) return; var p = pos; fitAll(); go(p, true); }, 120); }
  function start() { if (mq.matches) build(); }
  function change() {
    if (mq.matches) { if (!root) build(); }
    else if (root) { stopListen(); window.removeEventListener('popstate', onPop); window.removeEventListener('resize', onResize); root.remove(); root = null; sheetOpen = false; document.documentElement.classList.remove('nr-on', 'nr-menu-open'); }
  }
  window.addEventListener('pagehide', function () { if (SP()) SP().stop(); });
  if (mq.addEventListener) mq.addEventListener('change', change); else if (mq.addListener) mq.addListener(change);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
