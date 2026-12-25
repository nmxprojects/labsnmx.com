/* Videos on the homepage (v130): fans the covers out around the one in front and plays them from the glass bar: previous, play,
   pause, next, seek, sound. YouTube's own player (youtube-nocookie) loads only after a press on play and stays in place from one
   video to the next. Without this file the covers are a plain row of links to YouTube. */
(function () {
  'use strict';
  var D = document, box = D.querySelector('.vs'), flow = box && box.querySelector('.vs-flow'), els = flow ? [].slice.call(flow.querySelectorAll('.vs-c')) : [], n = els.length;
  if (!n) return;
  var $ = function (s) { return box.querySelector(s); }, calm = window.matchMedia('(prefers-reduced-motion: reduce)'), phone = window.matchMedia('(max-width:760px)');
  var prev = $('.vs-prev'), playB = $('.vs-play'), next = $('.vs-next'), snd = $('.vs-snd'), seek = $('.vs-seek'), thumb = $('.vs-th'), ttl = $('.vs-tx b'), sub = $('.vs-tx span'), ytL = $('.vs-yt'), amb = $('.vs-amb'), say = $('.vs-say');

  /* "2 days ago", the way YouTube says it */
  function ago(t) {
    var s = (Date.now() - t) / 1000, u = [['year', 31536000], ['month', 2592000], ['week', 604800], ['day', 86400], ['hour', 3600], ['minute', 60]];
    for (var i = 0; i < u.length; i++) { var k = Math.floor(s / u[i][1]); if (k >= 1) return k + ' ' + u[i][0] + (k > 1 ? 's' : '') + ' ago'; }
    return 'just now';
  }
  [].forEach.call(box.querySelectorAll('time[datetime]'), function (x) { var t = Date.parse(x.getAttribute('datetime')); if (!isNaN(t)) { x.title = x.textContent; x.textContent = ago(t); } });

  var V = els.map(function (li) {
    var a = li.querySelector('a'), img = li.querySelector('img');
    a.draggable = false; img.draggable = false;
    /* our own small copy first; if it isn't there, YouTube's tall frame, then its wide one */
    var l = [li.classList.contains('w') ? 'maxresdefault' : 'oar2', 'hqdefault'], k = 0;
    function other() { while (k < l.length) { var u = 'https://i.ytimg.com/vi/' + a.dataset.yt + '/' + l[k++] + '.jpg'; if (u !== img.src) { img.src = u; return; } } }
    function look() { if (img.naturalWidth && img.naturalWidth <= 130) other(); else if (V && V[cur] && V[cur].img === img) paint(); }
    img.addEventListener('load', look); img.addEventListener('error', other); if (img.complete && img.currentSrc) { if (!img.naturalWidth) other(); }
    return { li: li, a: a, id: a.dataset.yt, wide: li.classList.contains('w'), t: li.querySelector('.vs-t').textContent, m: li.querySelector('.vs-m'), img: img };
  });

  /* ---- the fan */
  var pos = 0, to = 0, vel = 0, cur = 0, raf = 0, last = 0, G = {}, probe = D.createElement('i');
  probe.style.cssText = 'position:absolute;visibility:hidden;width:var(--pw)'; probe.setAttribute('aria-hidden', 'true'); flow.appendChild(probe);
  function mod(i) { return ((i % n) + n) % n; }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function at(list, a) { var i = Math.min(Math.floor(a), list.length - 2); return i < 0 ? list[0] : lerp(list[i], list[i + 1], Math.min(1, a - i)); }

  function measure() {
    var S = flow.clientWidth, pw = probe.offsetWidth, pad = phone.matches ? 18 : 20, cap = els[0].querySelector('.vs-cap').offsetHeight, fw = pw + pad, h = fw / 2, half = S / 2, sides = Math.min(S / fw > 3.2 ? 3 : 2, Math.floor((n - 1) / 2));
    var tall = pw * 16 / 9, ww = Math.min(S - (phone.matches ? 46 : 150), pw * 2.6, 680);
    G = { S: S, pw: pw, tall: tall, pad: pad, ww: ww, wh: ww * 9 / 16, cap: cap, sides: sides, persp: fw * 3.7, rot: [0, 36, 38, 39, 39], scale: [1, .9, .81, .73, .66] };
    /* where each cover's outer edge sits, counted from the middle */
    var edge = sides >= 3 ? [h, h * 2.12, h * 2.98, h * 3.68, h * 4] : S < 540 ? [h, Math.min(h * 1.46, half - 6), Math.min(h * 1.74, half + 16), half + 40, half + 60] : [h, Math.min(h * 2, h + (half - 14 - h) * .62), Math.min(h * 2.62, half - 14), Math.min(h * 3, half + 20), half + 60];
    if (sides >= 3 && edge[3] > half - 14) { var k = (half - 14 - h) / (edge[3] - h); edge = edge.map(function (e) { return h + (e - h) * k; }); }
    G.x = edge.map(function (e, i) { return i ? e - h * G.scale[i] * Math.cos(G.rot[i] * Math.PI / 180) * 1.06 : 0; });
  }

  function draw() {
    var push = 0, ds = V.map(function (v, i) { var d = mod(i - pos); if (d > n / 2) d -= n; return d; });
    ds.forEach(function (d, i) { if (V[i].wide && Math.abs(d) < 1) push += (1 - Math.abs(d)) * (G.ww - G.pw) / 2; });
    V.forEach(function (v, i) {
      var d = ds[i], a = Math.abs(d), s = d < 0 ? -1 : 1, li = v.li, st = li.style, out = G.sides + 1;
      if (a >= out) { if (v.on !== 0) { st.visibility = 'hidden'; v.on = 0; } return; }
      if (v.on !== 1) { st.visibility = 'visible'; v.on = 1; }
      if (v.wide) { var k = Math.min(1, a); li.style.setProperty('--w', lerp(G.ww, G.pw, k) + 'px'); li.style.setProperty('--h', lerp(G.wh, G.tall, k) + 'px'); }
      var x = s * (at(G.x, a) + push * Math.min(1, a));
      st.transform = 'translate(-50%,-50%) translate3d(' + x.toFixed(2) + 'px,0,0)' + (a > .002 ? ' perspective(' + G.persp.toFixed(0) + 'px) rotateY(' + (-s * at(G.rot, a)).toFixed(3) + 'deg) scale(' + at(G.scale, a).toFixed(4) + ')' : '');
      st.zIndex = 200 - Math.round(a * 20); st.opacity = a > G.sides ? Math.max(0, 1 - (a - G.sides) * 1.6).toFixed(3) : 1;
      li.classList.toggle('near', a < .6);                          /* real glass only on the one in front: it isn't tilted */
    });
  }

  /* a soft spring to the chosen cover */
  function tick(t) {
    var dt = Math.min(.12, (t - last) / 1000 || .016), k = Math.ceil(dt / .017), w = 11.5; last = t;      /* small steps, so a slow phone shows fewer pictures of the glide, not a slower one */
    for (var i = 0; i < k; i++) { vel += ((to - pos) * w * w - vel * 2 * w) * dt / k; pos += vel * dt / k; }
    if (Math.abs(to - pos) < .0015 && Math.abs(vel) < .02) { pos = to; vel = 0; raf = 0; draw(); landed(); return; }
    draw(); raf = requestAnimationFrame(tick);
  }
  function glide() { if (calm.matches || D.hidden) { pos = to; vel = 0; if (raf) cancelAnimationFrame(raf); raf = 0; draw(); landed(); return; } if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } }

  function paint() {
    var v = V[cur], src = v.img.currentSrc || v.img.src;
    els.forEach(function (li, i) { li.classList.toggle('c', i === cur); V[i].a.tabIndex = i === cur ? 0 : -1; if (i === cur) V[i].a.removeAttribute('aria-hidden'); else V[i].a.setAttribute('aria-hidden', 'true'); });
    ttl.textContent = v.t; ttl.title = v.t; if (thumb.src !== src) thumb.src = src; ytL.href = v.a.href; line();
    var o = amb.querySelector('i.in'); if (!o || o.dataset.k !== v.id) { var i = D.createElement('i'); i.dataset.k = v.id; i.style.backgroundImage = 'url("' + src + '")'; amb.appendChild(i); void i.offsetWidth; i.className = 'in'; if (o) { o.className = ''; setTimeout(function () { o.remove(); }, 1200); } }
  }
  function go(step, quiet) {
    var c = mod(cur + step); to += step; if (c === cur && !step) { glide(); return; }
    cur = c; leave(); paint(); glide(); if (!quiet) say.textContent = V[cur].t;
  }
  function pick(i) { after = false; var d = mod(i - cur); if (d > n / 2) d -= n; go(d); }

  /* ---- YouTube's player, over the front cover */
  var P = null, ready = false, want = false, id = '', state = -1, screen = null, tap = 0, guard = 0, clock = 0, muted = false, sliding = false, held = false, dead = false, at0 = 0, turn = 0, after = false, skips = 0;
  function flag() { var on = want && (state === 1 || state === 3); box.classList.toggle('playing', on && !sliding || want && sliding); box.classList.toggle('wait', want && !dead && state !== 1); playB.setAttribute('aria-label', want ? 'Pause' : 'Play'); box.classList.toggle('muted', muted); snd.setAttribute('aria-label', muted ? 'Turn sound on' : 'Turn sound off'); snd.setAttribute('aria-pressed', String(!muted)); }
  function clockTxt(s) { s = Math.max(0, Math.round(s || 0)); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }
  function line(msg) {
    if (msg) { sub.innerHTML = msg; return; }
    var v = V[cur]; if (P && ready && id === v.id && dur() > 0) { sub.textContent = clockTxt(now()) + ' / ' + clockTxt(dur()); return; }
    sub.innerHTML = v.m.innerHTML;
  }
  function now() { try { return P.getCurrentTime() || 0; } catch (e) { return 0; } }
  function dur() { try { return P.getDuration() || 0; } catch (e) { return 0; } }
  /* what gets watched here, for the dashboard (yt-sync.js keeps the count) */
  var eye = null; function E() { return eye || (eye = window.NMX_VIEW ? window.NMX_VIEW('home') : null) || { start: Object, tick: Object, hold: Object, rest: Object, out: Object, seen: Object }; }
  function bar() { var d = dur(), k = d && id === V[cur].id ? Math.min(1, now() / d) : 0; if (!held) { seek.value = Math.round(k * 1000); seek.style.setProperty('--at', k.toFixed(4)); } seek.disabled = !(d && id === V[cur].id); seek.setAttribute('aria-valuetext', clockTxt(now()) + ' of ' + clockTxt(d)); line(); if (state === 1 && d && id === V[cur].id) E().tick(now(), d); }
  function run(on) { clearInterval(clock); if (on) clock = setInterval(bar, 250); }
  function fit() { if (!screen) return; var v = V[cur], w = v.wide ? G.ww : G.pw, h = v.wide ? G.wh : G.tall; screen.style.width = w + 'px'; screen.style.height = h + 'px'; screen.style.transform = 'translate(-50%,calc(-50% - ' + G.cap / 2 + 'px + ' + G.pad / 4 + 'px))'; }
  function leave() { sliding = true; E().rest(); if (screen) screen.classList.remove('on'); run(false); seek.value = 0; seek.style.setProperty('--at', 0); seek.disabled = true; if (P && ready) { try { P.pauseVideo(); } catch (e) {} } state = -1; flag(); }
  function landed() { sliding = false; fit(); if (want) start(); else flag(); }

  function api(ok, no) {
    if (window.YT && window.YT.Player) return ok();
    var was = window.onYouTubeIframeAPIReady; window.onYouTubeIframeAPIReady = function () { if (was) try { was(); } catch (e) {} ok(); };
    if (D.getElementById('ytApi')) return; var s = D.createElement('script'); s.id = 'ytApi'; s.src = 'https://www.youtube.com/iframe_api'; s.async = true; s.onerror = function () { s.remove(); no(); }; D.head.appendChild(s);
  }
  function fail() {
    if (after && ready && skips < 3) { skips++; go(1, true); return; }              /* it came up by itself and can't be played (taken down, say): on to the next */
    after = false; want = false; clearTimeout(guard); run(false); if (!ready) { turn++; if (screen) screen.remove(); screen = P = null; } else if (screen) screen.classList.remove('on'); flag(); line('It didn’t start here. <a href="' + V[cur].a.href + '" target="_blank" rel="noopener">Watch on YouTube</a>'); }
  /* a phone may refuse to start with sound until the video itself is tapped: then it starts without, and the sound button turns it on */
  function watch(ms, then) { clearTimeout(guard); guard = setTimeout(function () { if (want && state !== 1 && !sliding) then(); }, ms); }
  function quiet() { if (!P || !ready) return; if (state === 3) return watch(2500, quiet); muted = true; try { P.mute(); P.playVideo(); } catch (e) {} flag(); watch(3500, function () { if (screen) screen.classList.add('on'); box.classList.remove('wait'); }); }
  function start() {
    var v = V[cur]; want = true; flag(); fit();
    if (P && ready) {
      at0 = performance.now(); if (id !== v.id) { id = v.id; state = -1; P.loadVideoById(v.id); } else P.playVideo();
      watch(2200, quiet); return;
    }
    if (P) return;                                                              /* still being made: it starts by itself */
    screen = D.createElement('div'); screen.className = 'vs-screen'; var hold = D.createElement('div'); screen.appendChild(hold); flow.appendChild(screen); fit(); id = v.id; P = {}; var mine = ++turn;
    watch(12000, fail);
    api(function () {
      if (mine !== turn) return;
      P = new window.YT.Player(hold, { host: 'https://www.youtube-nocookie.com', width: '100%', height: '100%', videoId: id, playerVars: { autoplay: 1, controls: 0, playsinline: 1, rel: 0, iv_load_policy: 3, fs: 0, origin: location.origin },
        events: {
          onReady: function () { ready = true; if (V[cur].id !== id) { if (want && !sliding) start(); return; } if (!want) { P.pauseVideo(); return; } P.playVideo(); watch(2200, quiet); },
          onStateChange: function (e) { heard(e.data); },
          onAutoplayBlocked: function () { if (want && state !== 1) quiet(); },
          onError: function () { fail(); }
        } });
    }, function () { if (mine === turn) fail(); });
  }
  function heard(s) {
    if (sliding || id !== V[cur].id) { if (s === 1 && P && ready) P.pauseVideo(); return; }
    state = s;
    if (s === 1) E().start(id, after ? 'next' : 'tap'); else if (s === 3) E().hold(); else if (s === 0) { E().tick(1, 1); E().rest(); } else if (s === 2) E().rest();
    if (s === 1) { want = true; after = false; skips = 0; clearTimeout(guard); screen.classList.add('on'); run(true); bar(); }
    if (s === 2) { if (performance.now() - at0 < 900 || held) return; want = false; run(false); bar(); }        /* the last video's own pause can arrive late */
    if (s === 0) { run(false); want = true; after = true; go(1, true); return; }                /* the next one follows, like in any player */
    flag();
  }
  function stop() { want = false; E().rest(); clearTimeout(guard); if (P && ready) try { P.pauseVideo(); } catch (e) {} state = state === 1 || state === 3 ? 2 : state; run(false); flag(); }
  function toggle() { if (want) stop(); else if (sliding) { want = true; flag(); } else start(); }

  /* ---- the bar */
  prev.addEventListener('click', function () { after = false; go(-1); }); next.addEventListener('click', function () { after = false; go(1); }); playB.addEventListener('click', function () { after = false; toggle(); });
  snd.addEventListener('click', function () { muted = !muted; if (P && ready) try { if (muted) P.mute(); else { P.unMute(); if (P.getVolume() < 5) P.setVolume(100); if (want) P.playVideo(); } } catch (e) {} flag(); });
  seek.addEventListener('input', function () { held = true; var k = seek.value / 1000; seek.style.setProperty('--at', k); if (P && ready) P.seekTo(k * dur(), false); });
  seek.addEventListener('change', function () { var k = seek.value / 1000; held = false; if (P && ready) P.seekTo(k * dur(), true); bar(); });
  box.addEventListener('keydown', function (e) { if (e.target === seek || e.altKey || e.ctrlKey || e.metaKey) return; if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); var f = flow.contains(D.activeElement); go(e.key === 'ArrowRight' ? 1 : -1); if (f) V[cur].a.focus({ preventScroll: true }); } });

  /* ---- hands: drag or swipe the covers, press one to bring it to the front, press the front one to play it */
  var g = null, moved = false;
  flow.addEventListener('pointerdown', function (e) { if (e.button || e.target.closest('.vs-screen')) return; g = { x: e.clientX, y: e.clientY, p: pos, t: performance.now(), lx: e.clientX, v: 0, id: e.pointerId, on: false }; moved = false; });
  flow.addEventListener('pointermove', function (e) {
    if (!g || e.pointerId !== g.id) return; var dx = e.clientX - g.x;
    if (!g.on) { if (Math.abs(dx) < 7) return; g.on = moved = true; if (raf) { cancelAnimationFrame(raf); raf = 0; } g.p = pos; g.x = e.clientX; dx = 0; try { flow.setPointerCapture(g.id); } catch (_) {} leave(); }
    var t = performance.now(); if (t > g.t) { g.v = .6 * g.v + .4 * (e.clientX - g.lx) / (t - g.t); g.lx = e.clientX; g.t = t; }
    pos = g.p - dx / (G.pw * .82); draw(); var c = mod(Math.round(pos)); if (c !== cur) { cur = c; paint(); }
  });
  function drop() {
    if (!g) return; var was = g; g = null; if (!was.on) return;
    var aim = Math.round(pos - Math.max(-1.4, Math.min(1.4, (performance.now() - was.t < 90 ? was.v : 0) * .9))); to = aim; vel = -was.v * 1000 / (G.pw * .82) * .5; cur = mod(aim); paint(); say.textContent = V[cur].t; glide();
  }
  flow.addEventListener('pointerup', drop); flow.addEventListener('pointercancel', drop);
  flow.addEventListener('click', function (e) {
    var a = e.target.closest('.vs-c a'); if (!a) return; if (moved) { e.preventDefault(); moved = false; return; }
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); var i = els.indexOf(a.parentNode); if (i === cur) toggle(); else pick(i);
  }, true);
  var wx = 0, wt = 0; flow.addEventListener('wheel', function (e) { if (Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return; e.preventDefault(); var t = performance.now(); if (t - wt > 260) wx = 0; if (t < tap) { wt = t; return; } wt = t; wx += e.deltaX; if (Math.abs(wx) > 46) { go(wx > 0 ? 1 : -1); wx = 0; tap = t + 260; } }, { passive: false });

  /* it stops when it's scrolled out of sight */
  if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { if (!e[0].isIntersecting && want) stop(); }, { threshold: .08 }).observe(flow);
  var rw = 0; function resize() { if (flow.clientWidth === rw) return; rw = flow.clientWidth; measure(); draw(); fit(); }
  window.addEventListener('resize', resize); if (window.ResizeObserver) new ResizeObserver(resize).observe(flow);

  ytL.addEventListener('click', function () { E().out(V[cur].id); });
  window.addEventListener('load', function () { E().seen(flow); });

  box.classList.add('js'); measure(); rw = flow.clientWidth; draw(); paint(); flag();

  /* ---- in step with the channel (v130): a video taken down on YouTube leaves the row on the spot, a renamed one gets its new title (assets/yt-sync.js asks) */
  function takeOff(k) {
    if (n < 2 || k < 0) return; var was = V[cur], mine = k === cur; if (mine) { var on = want; stop(); leave(); want = on && ready; }
    els[k].remove(); els.splice(k, 1); V.splice(k, 1); n--; if (raf) { cancelAnimationFrame(raf); raf = 0; } vel = 0;
    cur = mine ? mod(k) : V.indexOf(was); pos = to = cur; V.forEach(function (v) { v.on = -1; }); measure(); draw(); paint(); if (mine) landed(); else { sliding = false; fit(); }
  }
  window.addEventListener('nmx-yt', function (e) {
    var j = e.detail || {}, t = j.titles || {};
    (j.gone || []).forEach(function (x) { takeOff(V.map(function (v) { return v.id; }).indexOf(x)); });
    V.forEach(function (v) { if (t[v.id] && t[v.id] !== v.t) { v.t = t[v.id]; v.li.querySelector('.vs-t').textContent = v.t; } }); if (V[cur]) ttl.textContent = ttl.title = V[cur].t;
  });
})();
