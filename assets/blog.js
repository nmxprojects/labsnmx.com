/* NMX Labs blog: Listen (browser text-to-speech), Quick summary toggle, "Keep reading" rail arrows. */
(function () {
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Quick summary ---------- */
  var sBtn = document.getElementById('summaryBtn');
  var sBox = document.getElementById('quickSummary');
  if (sBtn && sBox) {
    sBtn.addEventListener('click', function () {
      var open = sBox.hidden;
      sBox.hidden = !open;
      sBtn.setAttribute('aria-expanded', String(open));
    });
  }

  /* ---------- Keep reading rail ---------- */
  document.querySelectorAll('.rail').forEach(function (rail) {
    var track = rail.querySelector('.rail-track');
    var btns = rail.querySelectorAll('.rail-btn');
    if (!track || btns.length < 2) return;
    function update() {
      var max = track.scrollWidth - track.clientWidth - 2;
      btns[0].disabled = track.scrollLeft <= 2;
      btns[1].disabled = track.scrollLeft >= max;
    }
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        track.scrollBy({ left: track.clientWidth * 0.8 * Number(b.dataset.dir), behavior: reduceMotion ? 'auto' : 'smooth' });
      });
    });
    track.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
    update();
  });

  /* ---------- Listen ---------- */
  var synth = window.speechSynthesis;
  var lBtn = document.getElementById('listenBtn');
  var player = document.getElementById('player');
  var article = document.getElementById('article');
  if (!synth || !window.SpeechSynthesisUtterance || !lBtn || !player || !article) return;
  lBtn.hidden = false;
  synth.cancel(); // clear any queue left over from a previous page

  var toggle = document.getElementById('playerToggle');
  var stopBtn = document.getElementById('playerStop');
  var speedBtn = document.getElementById('playerSpeed');
  var bar = document.getElementById('playerProgress');
  var title = player.querySelector('.player-title');

  var speeds = [1, 1.25, 1.5, 0.85];
  var speedIdx = 0;
  var blocks = [];   // [{el, parts:[text]}]
  var idx = 0, part = 0, playing = false, token = 0, voice = null;

  function pickVoice() {
    var vs = synth.getVoices();
    if (!vs.length) return;
    var prefs = ['en-IN', 'en-GB', 'en-US', 'en'];
    for (var i = 0; i < prefs.length; i++) {
      for (var j = 0; j < vs.length; j++) {
        if (vs[j].lang && vs[j].lang.replace('_', '-').indexOf(prefs[i]) === 0) { voice = vs[j]; return; }
      }
    }
  }
  pickVoice();
  if ('onvoiceschanged' in synth) synth.addEventListener('voiceschanged', pickVoice);

  // Split long paragraphs into sentence groups: some browsers stop long utterances early.
  function split(text) {
    var sentences = text.match(/[^.!?]+[.!?]+["”’)]*\s*|[^.!?]+$/g) || [text];
    var out = [], cur = '';
    sentences.forEach(function (s) {
      if ((cur + s).length > 220 && cur) { out.push(cur.trim()); cur = ''; }
      cur += s;
    });
    if (cur.trim()) out.push(cur.trim());
    return out;
  }

  function collect() {
    blocks = [];
    var head = article.querySelector('.article-head');
    [head.querySelector('h1'), head.querySelector('.dek')].forEach(function (el) {
      if (el) blocks.push({ el: el, parts: split(el.textContent.trim()) });
    });
    article.querySelectorAll('.prose > h2, .prose > h3, .prose > p, .prose > ul > li, .prose > ol > li, .prose > blockquote').forEach(function (el) {
      var t = el.textContent.replace(/\s+/g, ' ').trim();
      if (t) blocks.push({ el: el, parts: split(t) });
    });
  }

  function mark() {
    article.querySelectorAll('.is-reading').forEach(function (e) { e.classList.remove('is-reading'); });
    var b = blocks[idx];
    if (!b) return;
    if (b.el.closest('.prose')) b.el.classList.add('is-reading');
    var r = b.el.getBoundingClientRect();
    if (r.top < 80 || r.bottom > window.innerHeight - 110) {
      b.el.scrollIntoView({ block: 'center', behavior: reduceMotion ? 'auto' : 'smooth' });
    }
    bar.style.width = Math.round((idx / blocks.length) * 100) + '%';
    title.textContent = 'Listening · ' + (idx + 1) + ' of ' + blocks.length;
  }

  function speak() {
    if (idx >= blocks.length) { finish(); return; }
    var my = ++token;
    if (part === 0) mark();
    var u = new SpeechSynthesisUtterance(blocks[idx].parts[part]);
    u.rate = speeds[speedIdx];
    if (voice) { u.voice = voice; u.lang = voice.lang; } else { u.lang = 'en-IN'; }
    u.onend = function () {
      if (my !== token || !playing) return;
      part++;
      if (part >= blocks[idx].parts.length) { part = 0; idx++; }
      speak();
    };
    u.onerror = function (e) {
      if (my !== token) return;
      if (e.error === 'interrupted' || e.error === 'canceled') return;
      part = 0; idx++; if (playing) speak();
    };
    synth.speak(u);
  }

  function setState(p) {
    playing = p;
    player.classList.toggle('paused', !p);
    toggle.setAttribute('aria-label', p ? 'Pause' : 'Resume');
    lBtn.setAttribute('aria-pressed', 'true');
    lBtn.querySelector('span').textContent = p ? 'Listening…' : 'Paused';
  }

  function start() {
    if (!blocks.length) collect();
    player.hidden = false;
    setState(true);
    synth.cancel();
    speak();
  }

  // Pause = cancel and remember the position; resume restarts the current sentence group.
  // (speechSynthesis.pause() is unreliable on Android Chrome.)
  function pause() { token++; synth.cancel(); setState(false); }

  function finish() {
    token++; synth.cancel(); playing = false; idx = 0; part = 0;
    player.hidden = true; player.classList.remove('paused');
    article.querySelectorAll('.is-reading').forEach(function (e) { e.classList.remove('is-reading'); });
    lBtn.setAttribute('aria-pressed', 'false');
    lBtn.querySelector('span').textContent = 'Listen';
    bar.style.width = '0';
  }

  lBtn.addEventListener('click', function () {
    if (player.hidden) start(); else if (playing) pause(); else { setState(true); speak(); }
  });
  toggle.addEventListener('click', function () { if (playing) pause(); else { setState(true); speak(); } });
  stopBtn.addEventListener('click', function () { finish(); lBtn.focus(); });
  speedBtn.addEventListener('click', function () {
    speedIdx = (speedIdx + 1) % speeds.length;
    speedBtn.textContent = speeds[speedIdx] + '×';
    if (playing) { token++; synth.cancel(); speak(); }
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !player.hidden) finish(); });
  window.addEventListener('pagehide', function () { synth.cancel(); });

  // Links from the AMP version land on #listen: point the reader at the button (browsers need a tap to start audio).
  if (location.hash === '#listen') {
    lBtn.scrollIntoView({ block: 'center' });
    lBtn.focus({ preventScroll: true });
  }
})();

/* v159 (30 Dec 2026): sources. One mark after a sentence; pressing it opens a small card with the sources behind it, taken from the list at the
   end of the post. Escape, the cross or a press beside it closes it. Without this script the mark jumps to that list. */
(function () {
  var box = null, by = null;
  function close(back) { if (!box) return; box.remove(); box = null; if (by) { by.setAttribute('aria-expanded', 'false'); if (back) by.focus(); by = null; } }
  function open(a) {
    var L = (a.getAttribute('data-n') || '').split(' ').map(function (n) { var li = document.getElementById('note-' + n), x = li && li.querySelector('a:not(.back)'); if (!li) return null; var c = li.cloneNode(true); c.querySelectorAll('.back').forEach(function (y) { y.remove(); }); return { t: c.textContent.replace(/^\s*\[?\d+\]?[.:]?\s*/, '').replace(/\s+/g, ' ').trim(), u: x ? x.href : '#note-' + n }; }).filter(Boolean); if (!L.length) return false;
    close(); by = a; a.setAttribute('aria-expanded', 'true'); box = document.createElement('div'); box.className = 'srcs'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', L.length === 1 ? 'Source' : 'Sources');
    var h = document.createElement('div'), s = document.createElement('span'), c = document.createElement('button'), ul = document.createElement('ul'); h.className = 'srcs-h'; s.textContent = L.length === 1 ? 'Where this comes from' : L.length + ' sources for this'; c.type = 'button'; c.setAttribute('aria-label', 'Close'); c.textContent = '×'; c.addEventListener('click', function () { close(true); }); h.append(s, c);
    L.forEach(function (x) { var li = document.createElement('li'), l = document.createElement('a'), m = /^([^:]{3,90}):\s+(.+)$/.exec(x.t), b = document.createElement('b'), t = document.createElement('span'); l.href = x.u; if (/^https?:/.test(l.getAttribute('href')) && l.host !== location.host) { l.target = '_blank'; l.rel = 'noopener'; } b.textContent = m ? m[1] : x.t; l.appendChild(b); if (m) { t.textContent = m[2].charAt(0).toUpperCase() + m[2].slice(1); l.appendChild(t); } li.appendChild(l); ul.appendChild(li); });
    box.append(h, ul); document.body.appendChild(box);
    if (getComputedStyle(box).position === 'absolute') { var r = a.getBoundingClientRect(), w = box.offsetWidth, H = box.offsetHeight, y = r.bottom + 10; if (y + H > innerHeight - 12 && r.top - H - 10 > 70) y = r.top - H - 10; box.style.left = Math.max(16, Math.min(r.left + r.width / 2 - w / 2, document.documentElement.clientWidth - w - 16)) + scrollX + 'px'; box.style.top = y + scrollY + 'px'; }
    c.focus({ preventScroll: true }); return true;
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('sup.fns > a'); if (a) { if (e.metaKey || e.ctrlKey || e.shiftKey) return; if (a === by) { e.preventDefault(); return close(true); } if (open(a)) e.preventDefault(); return; }
    if (box && !box.contains(e.target)) close();
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && box) close(true); });
  if (/^#note-\d+$/.test(location.hash) || !document.querySelector('sup.fns')) return;
  document.querySelectorAll('sup.fns > a').forEach(function (a) { a.setAttribute('aria-haspopup', 'dialog'); a.setAttribute('aria-expanded', 'false'); });
})();
