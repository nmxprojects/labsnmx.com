/* NMX Labs news page v60 (9 Dec 2026; v61 adds the topic colour to the open story's head): cards that move, and a story
   that opens beside the news.
   - Cards rise into view as you scroll, a soft light follows the pointer, and a press sinks a card a little.
   - A click on a card (or its ↗) opens the whole story on the left, Pinterest-style: picture, full text, the NMX take,
     the original post and the links, with previous and next. The rest of the news moves to the right and keeps
     scrolling while the story stays in view. The address gets ?story=<id>, so a story can be shared or bookmarked;
     Esc, ✕ or "All news" closes it, and the arrow keys move between stories. On a phone the story opens above the news.
   - Card text is trimmed to the space the card has, so no card grows past two rows of the grid.
   - Bars under the filter chips show how much of the news each filter holds.
   Built by scripts/build_news.py into /news/; nothing here changes what the page says. */
(function () {
  'use strict';
  var grid = document.getElementById('nbGrid'); if (!grid) return;
  var cards = [].slice.call(grid.querySelectorAll('.nb-card')), reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  grid.classList.add('nb-js');
  var wrap = document.createElement('div'), det = document.createElement('aside'), cur = null;   // the story opens in det, beside the grid
  wrap.className = 'nb-wrap'; wrap.id = 'nbWrap'; det.className = 'nb-detail'; det.id = 'nbDetail'; det.setAttribute('aria-label', 'The story'); det.hidden = true;
  grid.parentNode.insertBefore(wrap, grid); wrap.appendChild(det); wrap.appendChild(grid);
  // the original post's markup, kept before the platform's own script turns it into a live post
  cards.forEach(function (c) { var t = c.querySelector('template.nb-sxt'), f = c.querySelector('figure.sx'); if (t) c._sx = t.innerHTML; else if (f) c._sx = f.outerHTML; });   // v83: in the feed the post waits in a template

  /* 1. into view */
  var io = !reduce && 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -6% 0px' }) : null;
  cards.forEach(function (c, i) { c.style.setProperty('--d', (i % 8) * 55 + 'ms'); if (io) io.observe(c); else c.classList.add('is-in'); });
  setTimeout(function () { cards.forEach(function (c) { c.classList.add('is-in'); }); }, 2500);   // never leave a card invisible

  /* 2. a soft light follows the pointer */
  var raf = 0, last = null;
  grid.addEventListener('pointermove', function (e) {
    var c = e.target.closest && e.target.closest('.nb-card'); if (!c || e.pointerType === 'touch') return;
    last = [c, e.clientX, e.clientY];
    if (raf) return;
    raf = requestAnimationFrame(function () {
      raf = 0; var k = last[0], r = k.getBoundingClientRect();
      k.style.setProperty('--gx', ((last[1] - r.left) / r.width * 100).toFixed(1) + '%');
      k.style.setProperty('--gy', ((last[2] - r.top) / r.height * 100).toFixed(1) + '%');
      k.classList.add('is-hot');
    });
  });
  grid.addEventListener('pointerout', function (e) {
    var c = e.target.closest && e.target.closest('.nb-card'); if (!c || (e.relatedTarget && c.contains(e.relatedTarget))) return;
    c.style.removeProperty('--gx'); c.style.removeProperty('--gy'); c.classList.remove('is-hot', 'is-press');
  });
  grid.addEventListener('pointerdown', function (e) { var c = e.target.closest && e.target.closest('.nb-card'); if (c && !e.target.closest('a,button,iframe,.sx,.nb-pside')) c.classList.add('is-press'); });
  document.addEventListener('pointerup', function () { cards.forEach(function (c) { c.classList.remove('is-press'); }); });

  /* 3. text fits its card */
  var feed = grid.classList.contains('nb-feed');                       // v83: feed cards grow to fit their text, so nothing to trim
  function fit() {
    if (feed) { cards.forEach(function (c) { var s = c.querySelector('.nb-sum'); if (s) { s.style.removeProperty('--lines'); s.style.display = ''; } }); return; }
    cards.forEach(function (c) {
      if (c.hidden) return;
      var b = c.querySelector('.nb-body'), s = c.querySelector('.nb-sum'); if (!b || !s) return;
      s.style.display = '';
      if (window.innerWidth <= 620) { s.style.removeProperty('--lines'); return; }
      s.style.setProperty('--lines', 99);
      var lh = parseFloat(getComputedStyle(s).lineHeight) || 20, over = b.scrollHeight - b.clientHeight;
      var have = s.getBoundingClientRect().height - Math.max(0, over), n = Math.floor((have + 1) / lh);
      if (n < 1) { s.style.display = 'none'; return; }                    // no room for a whole line: hide it, never cut it
      s.style.setProperty('--lines', n);
    });
  }
  var ft = 0; function refit() { clearTimeout(ft); ft = setTimeout(fit, 80); }
  window.addEventListener('resize', refit);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(refit);
  window.addEventListener('load', refit); refit();

  /* 4. the story beside the news */
  function shown() { return cards.filter(function (c) { return !c.hidden; }); }
  function navTop() { var n = document.querySelector('.site-nav'); return (n ? Math.round(n.getBoundingClientRect().height) : 76) + 14; }
  function dark() { var t = document.documentElement.getAttribute('data-theme'); return t === 'dark' || (t !== 'light' && window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches); }
  function setUrl(id) {
    try {
      var p = new URLSearchParams(location.search); if (id) p.set('story', id); else p.delete('story');
      var qs = p.toString(); history.replaceState(null, '', location.pathname + (qs ? '?' + qs : ''));
    } catch (e) {}
  }
  function near(d) { var i = cards.indexOf(cur); for (var k = i + d; i > -1 && k >= 0 && k < cards.length; k += d) if (!cards[k].hidden) return cards[k]; return null; }   // even when a filter hides this story
  function barHTML() {
    var list = shown(), i = list.indexOf(cur);
    return '<button type="button" class="nb-d-back" data-d="close">← All news</button><span class="nb-d-pos">' + (i > -1 ? (i + 1) + ' of ' + list.length : list.length + ' in this filter') + '</span>' +
      '<button type="button" data-d="prev" aria-label="Previous story"' + (near(-1) ? '' : ' disabled') + '>‹</button>' +
      '<button type="button" data-d="next" aria-label="Next story"' + (near(1) ? '' : ' disabled') + '>›</button>' +
      (window.NMXSpeak ? '<button type="button" data-d="listen" class="nb-d-listen" aria-label="Listen to this story">Listen</button>' : '') +   // v86
      '<button type="button" data-d="close" aria-label="Close the story">✕</button>';
  }
  function storyHTML(c) {
    var q = function (s) { return c.querySelector(s); }, more = q('.nb-more'), h = '<div class="nb-d-bar">' + barHTML() + '</div>';
    h += '<div class="nb-d-head">' + (q('.nb-meta') ? '<p class="nb-meta">' + q('.nb-meta').innerHTML + '</p>' : '') + '<h2 tabindex="-1">' + (q('h3') ? q('h3').innerHTML : '') + '</h2>' + (q('.nb-by') ? '<p class="nb-by">' + q('.nb-by').innerHTML + '</p>' : '') + '</div>';
    if (q('.nb-fig')) h += q('.nb-fig').outerHTML;
    h += '<div class="nb-d-body">';
    if (more) h += more.innerHTML;
    else { if (q('.nb-sum')) h += '<p>' + q('.nb-sum').innerHTML + '</p>'; if (q('.nb-take')) h += q('.nb-take').outerHTML; }
    if (c._sx) h += c._sx;
    if (q('.nb-links')) h += '<p class="nb-links">' + q('.nb-links').innerHTML + '</p>';
    return h + '</div>';
  }
  window.NMXNews = { story: function (c) { var h = storyHTML(c); return h.replace(/^<div class="nb-d-bar">[\s\S]*?<\/div>/, ''); }, cards: cards, embeds: function (el) { var keep = det; det = el; try { embeds(); } finally { det = keep; } } };   // v84: for /assets/news-reel.js
  function storyText(el) {                                              // v86: what the voice reads: headline, the story, our take
    var q = function (x) { return [].slice.call(el.querySelectorAll(x)); }, h = el.querySelector('h2');
    var body = q('.nb-d-body > p:not(.nb-links):not(.nb-deeplink)').map(function (p) { return p.textContent.replace(/^NMX take:\s*/, 'Our take: '); });
    return [(h ? h.textContent : '')].concat(body).join('. ').replace(/\.\s*\./g, '.');
  }
  window.NMXStoryText = storyText;
  function addScript(src) { if (document.querySelector('script[src="' + src + '"]')) return; var s = document.createElement('script'); s.async = true; s.src = src; document.body.appendChild(s); }
  function embeds() {                                                    // the original post, live in the story
    var f = det.querySelector('figure.sx'); if (!f) return;
    var k = f.getAttribute('data-sx');
    if (k === 'x') { var bq = f.querySelector('blockquote.twitter-tweet'); if (bq && dark()) bq.setAttribute('data-theme', 'dark'); if (window.twttr && twttr.widgets) try { twttr.widgets.load(f); } catch (e) {} else addScript('https://platform.twitter.com/widgets.js'); }
    if (k === 'instagram') { if (window.instgrm && instgrm.Embeds) try { instgrm.Embeds.process(); } catch (e) {} else addScript('https://www.instagram.com/embed.js'); }
  }
  function morph(fn) {                                                   // the cards glide to their new places where the browser can
    if (reduce || !document.startViewTransition) { fn(); return; }
    var named = [], vh = window.innerHeight;
    shown().forEach(function (c) { var r = c.getBoundingClientRect(); if (r.bottom > -300 && r.top < vh + 300) { c.style.viewTransitionName = 'nb-' + c.id.replace(/[^\w-]/g, ''); named.push(c); } });
    try {
      var t = document.startViewTransition(fn);
      t.finished.then(clean, clean);
    } catch (e) { fn(); clean(); }
    function clean() { named.forEach(function (c) { c.style.viewTransitionName = ''; }); refit(); }
  }
  function open(c, o) {
    if (!c) return; o = o || {}; if (window.NMXSpeak && cur !== c) NMXSpeak.stop();   // v86: a new story stops the voice
    if (cur === c && !o.force) return;
    var first = !wrap.classList.contains('is-split');
    var go = function () {
      if (cur) cur.classList.remove('is-sel');
      cur = c; c.classList.add('is-sel');
      det.style.setProperty('--hue', getComputedStyle(c).getPropertyValue('--hue'));
      det.setAttribute('data-tone', (/\bnb-card--([oyp])\b/.exec(c.className) || [])[1] || '');   // v61: the story's head in its topic's colour
      det.innerHTML = storyHTML(c); det.hidden = false; det.scrollTop = 0;
      wrap.style.setProperty('--nb-top', navTop() + 'px');
      wrap.classList.add('is-split');
    };
    if (first && !o.instant) morph(go); else go();
    setUrl(c.id);
    if (!reduce) { det.classList.remove('is-anim'); void det.offsetWidth; det.classList.add('is-anim'); }
    embeds(); refit(); setTimeout(refit, 420);                              // again once the cards have settled in their new columns
    var stacked = window.innerWidth <= 900, how = o.instant || reduce ? 'auto' : 'smooth';
    setTimeout(function () {
      if (stacked) det.scrollIntoView({ block: 'start', behavior: how });
      else c.scrollIntoView({ block: 'nearest', behavior: how });
      var h2 = det.querySelector('h2'); if (h2 && !o.quiet) try { h2.focus({ preventScroll: true }); } catch (e) {}
    }, first && !o.instant && !reduce && document.startViewTransition ? 260 : 0);
  }
  function close() {
    if (!cur) return; var c = cur;
    var go = function () { wrap.classList.remove('is-split'); det.hidden = true; det.innerHTML = ''; c.classList.remove('is-sel'); cur = null; };
    morph(go); setUrl(''); refit();
    setTimeout(function () {
      c.scrollIntoView({ block: 'center', behavior: 'auto' });
      var b = c.querySelector('.nb-open'); if (b) try { b.focus({ preventScroll: true }); } catch (e) {}
    }, reduce || !document.startViewTransition ? 0 : 260);
  }
  function step(d) { var n = near(d); if (n) open(n, { nav: true }); }
  det.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-d]'); if (!b || b.disabled) return;
    var k = b.getAttribute('data-d');
    if (k === 'listen') {                                                  // v86: hear the story in Indian English
      if (b.classList.contains('is-on')) { NMXSpeak.stop(); b.classList.remove('is-on'); b.textContent = 'Listen'; return; }
      b.classList.add('is-on'); b.textContent = 'Stop';
      NMXSpeak.say(storyText(det), function () { b.classList.remove('is-on'); b.textContent = 'Listen'; });
      return;
    }
    if (window.NMXSpeak) NMXSpeak.stop();
    if (k === 'close') close(); else step(k === 'prev' ? -1 : 1);
  });
  document.addEventListener('keydown', function (e) {
    if (!cur) return;
    if (e.key === 'Escape') { close(); return; }
    var t = e.target; if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); step(e.key === 'ArrowLeft' ? -1 : 1); }
  });
  // a filter can change what "previous" and "next" mean
  new MutationObserver(function () { refit(); if (cur) { var bar = det.querySelector('.nb-d-bar'); if (bar) bar.innerHTML = barHTML(); } })
    .observe(grid, { attributes: true, subtree: true, attributeFilter: ['hidden'] });
  cards.forEach(function (c) {
    if (!c.querySelector('.nb-meta')) return;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'nb-open'; b.setAttribute('aria-label', 'Open the story: ' + (c.getAttribute('data-title') || ''));
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 16L16 8M9.5 8H16v6.5"/></svg>';
    c.appendChild(b);
  });
  /* v97 (15 Dec 2026): on a computer the news is a normal news page. A card opens the story's own page (/news/<id>/), which has
     the full story with the other news as small headline boxes beside it, and next and previous. The story-style panel on this
     page is gone. Phones keep news60. */
  function desk() { return window.innerWidth > 720; }
  function layout() {
    var vis = cards.filter(function (c) { return !c.hidden; });
    cards.forEach(function (c) { c.classList.remove('nbd-lead', 'nbd-mini'); });
    if (!desk()) return;
    vis.slice(0, 1).forEach(function (c) { c.classList.add('nbd-lead'); });
    vis.slice(1, 4).forEach(function (c) { c.classList.add('nbd-mini'); });
  }
  layout(); window.addEventListener('resize', layout);
  new MutationObserver(layout).observe(grid, { attributes: true, subtree: true, attributeFilter: ['hidden'] });
  grid.addEventListener('click', function (e) {
    var c = e.target.closest && e.target.closest('.nb-card'); if (!c) return;
    if (desk() && c.id) {
      if (e.target.closest('.nb-readmore')) return;                        // a real link to the story page
      if (!e.target.closest('a,button:not(.nb-open),iframe,.sx,.nb-pside,figcaption') && !String(window.getSelection && getSelection()).length) { location.href = '/news/' + c.id + '/'; return; }
      if (e.target.closest('.nb-open')) { location.href = '/news/' + c.id + '/'; return; }
    }
    if (e.target.closest('.nb-open')) { open(c); return; }
    if (e.target.closest('.nb-readmore')) { e.preventDefault(); open(c); return; }   // v81: Read the full story
    if (e.target.closest('a,button,iframe,.sx,.nb-pside,figcaption')) return;
    if (String(window.getSelection && getSelection()).length) return;      // selecting text, not opening
    open(c);
  });
  // a shared link (?story=…) or a link from the ticker (#…) opens its story
  var want = ''; try { want = new URLSearchParams(location.search).get('story') || ''; } catch (e) {}
  if (!want && location.hash) want = decodeURIComponent(location.hash.slice(1));
  var c0 = want ? document.getElementById(want) : null;
  if (c0 && desk() && /^[a-z0-9-]+$/.test(want)) { location.replace('/news/' + want + '/'); return; }   // v97: a computer gets the story's page
  if (c0 && grid.contains(c0) && c0.classList.contains('nb-card')) {
    if (c0.hidden) { var all = document.querySelector('.nb-chip[data-filter="all"]'); if (all) all.click(); }
    open(c0, { instant: true, quiet: true });
  }

  /* 5. bars under the filter chips */
  var chips = [].slice.call(document.querySelectorAll('.nb-chip')), total = 0;
  chips.forEach(function (b) { if (b.getAttribute('data-filter') === 'all') total = Number((b.querySelector('span') || {}).textContent) || 0; });
  if (total) chips.forEach(function (b, i) {
    var n = Number((b.querySelector('span') || {}).textContent) || 0, bar = document.createElement('i');
    bar.className = 'nb-bar'; bar.setAttribute('aria-hidden', 'true'); bar.innerHTML = '<b></b>'; b.appendChild(bar);
    setTimeout(function () { bar.firstChild.style.width = Math.max(4, Math.round(n / total * 100)) + '%'; }, reduce ? 0 : 250 + i * 90);
  });
})();

/* v86: hear the news. A woman's voice in Indian English (en-IN) from the reader's own phone or computer: Veena on iPhone and Mac,
   Heera or Neerja on Windows and Edge, the en-IN Google voice on Android. Nothing is sent anywhere. window.NMXSpeak.say(text, onend). */
(function () {
  'use strict';
  var sy = window.speechSynthesis; if (!sy || !window.SpeechSynthesisUtterance) return;
  var voice = null, run = 0;
  var FEMALE = /(neerja|heera|veena|kalpana|swara|isha|aditi|raveena|priya|ananya|female|woman|en-in-x-(ena|ahp|cxx))/i, MALE = /(rishi|ravi|prabhat|hemant|kumar|male|en-in-x-(end|ene))/i;
  function pick() {
    var vs = sy.getVoices() || [], ind = vs.filter(function (v) { return /^en[-_]IN$/i.test(v.lang) || /english.*india|india.*english/i.test(v.name); });
    voice = ind.filter(function (v) { return FEMALE.test(v.name + ' ' + v.voiceURI); })[0] || ind.filter(function (v) { return !MALE.test(v.name + ' ' + v.voiceURI); })[0] || ind[0] || null;
  }
  pick(); if (sy.addEventListener) sy.addEventListener('voiceschanged', pick); else sy.onvoiceschanged = pick;
  function parts(t) {                                             // short pieces: some browsers stop a long one after about 15 seconds
    t = String(t || '').replace(/\s+/g, ' ').replace(/₹\s?/g, 'rupees ').trim();
    var out = [], m = t.match(/[^.!?]+[.!?]+["”’)]*\s*|[^.!?]+$/g) || [t];
    m.forEach(function (x) { x = x.trim(); while (x.length > 220) { var k = x.lastIndexOf(',', 220); if (k < 80) k = x.lastIndexOf(' ', 220); out.push(x.slice(0, k + 1)); x = x.slice(k + 1).trim(); } if (x) out.push(x); });
    return out;
  }
  function say(text, onend) {
    stop(); var my = ++run, list = parts(text), i = 0;
    var next = function () {
      if (my !== run) return;
      if (i >= list.length) { if (onend) onend(); return; }
      var u = new SpeechSynthesisUtterance(list[i++]); u.lang = 'en-IN'; if (voice) u.voice = voice; u.rate = 1; u.pitch = 1.05;
      u.onend = next; u.onerror = function (e) { if (my === run && e && e.error !== 'interrupted' && e.error !== 'canceled') next(); };
      sy.speak(u);
    };
    if (sy.paused) sy.resume();
    next();
  }
  function stop() { run++; try { sy.cancel(); } catch (e) {} }
  window.NMXSpeak = { say: say, stop: stop, speaking: function () { return sy.speaking; }, voiceName: function () { return voice ? voice.name : ''; } };
})();
