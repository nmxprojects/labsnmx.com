/* NMX Labs, v144, v145, v148, v149: the card comes on screen when the preview is over (assets/keys.js draws it in 3D, learn-pass.js makes it), and
   /learn/ has two rooms, the lessons and the premium courses. One is open at a time; every old address still finds its place. */
(function () {
  'use strict';
  var D = document, W = window, H = D.documentElement, $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); }, move = H.classList.contains('mo');
  function ev(t, d) { try { if (W.nmxEvent) W.nmxEvent(t, d || ''); } catch (e) {} }

  /* ---------------- the pass */
  var G = $$('.psc');
  G.forEach(function (g) {
    if (!move || !W.IntersectionObserver) { g.classList.add('in'); return; }
    new IntersectionObserver(function (e, o) { if (!e[0].isIntersecting) return; o.disconnect(); g.classList.add('in'); ev('pass_seen', location.pathname + (g.classList.contains('psc--p') ? '|premium' : '|studio')); }, { threshold: .22 }).observe(g);
    /* with a mouse or a trackpad the last bit goes by itself, once: the pass fills the screen. Never against somebody who scrolls up */
    if (!matchMedia('(hover:hover) and (pointer:fine)').matches) return; var last = scrollY, done = false, id = 0;
    addEventListener('scroll', function () {
      var down = scrollY > last; last = scrollY; if (done || !down || !g.offsetHeight) return; clearTimeout(id);
      id = setTimeout(function () { var t = g.getBoundingClientRect().top, top = (parseFloat(getComputedStyle(g).scrollMarginTop) || 0) + (parseFloat(getComputedStyle(H).scrollPaddingTop) || 0); if (t < innerHeight * .72 && t > top + 30) { done = true; g.scrollIntoView({ behavior: 'smooth', block: 'start' }); } else if (t <= top + 30) done = true; }, 110);
    }, { passive: true });
  });

  // v168: a button that leads into the lesson leads to the pass while the lesson is closed
  D.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('main a[href^="#"]'), t, g; if (!a || a.hash.length < 2 || !H.classList.contains('nopass')) return; t = D.getElementById(a.hash.slice(1)); g = $('.psc--s'); if (!t || !g || !g.offsetHeight || t.getClientRects().length) return; e.preventDefault(); g.scrollIntoView({ behavior: move ? 'smooth' : 'auto', block: 'start' }); });

  /* ---------------- the passes: three.js comes only when one is near, and only where it can run; everywhere else the picture stays */
  var KEYS = $$('[data-key3]'), lib = null, who = '', c_ = navigator.connection || {}, can = !(c_.saveData || /(^|-)2g$/.test(c_.effectiveType || '') || (navigator.deviceMemory && navigator.deviceMemory < 2));
  if (can) try { can = !!(W.WebGL2RenderingContext && D.createElement('canvas').getContext('webgl2')); } catch (e) { can = false; }
  function own() { try { return JSON.parse(localStorage.getItem('nmx-studio-pass') || 'null'); } catch (e) { return null; } }
  function load() { return lib || (lib = new Promise(function (ok, no) { if (W.NMXKey) return ok(); var s = D.createElement('script'); s.src = '/assets/keys.js?v=150'; s.onload = ok; s.onerror = no; D.body.appendChild(s); })); }
  function mount(el) {
    if (el._w) return el._w; if (!can) return Promise.reject(); var p = own(), kind = el.getAttribute('data-key3');
    return el._w = load().then(function () { return W.NMXKey.mount(el, kind, { zone: el.closest('.psc-v,.myk,.pp-h') || el, name: who || (p && (p.f || p.n)) || '', share: function () { W.NMXRoom.share(); } }); }).then(function (k) { el._k = k; el.classList.add('is3d'); $$('[data-ky-save],[data-pp-save]').forEach(function (b) { b.hidden = false; }); return k; });
  }
  if (KEYS.length && W.IntersectionObserver) { var io = new IntersectionObserver(function (L) { L.forEach(function (x) { if (x.isIntersecting) { io.unobserve(x.target); mount(x.target).catch(function () {}); } }); }, { rootMargin: '600px 0px' }); var watch = function () { KEYS.forEach(function (k) { io.observe(k); }); }; if (D.readyState === 'complete') setTimeout(watch, 50); else addEventListener('load', function () { setTimeout(watch, 50); }); }
  addEventListener('nmx-pass', function (e) { var d = e.detail || {}; if (d.type === 'typing') { who = d.name || ''; KEYS.forEach(function (k) { if (k._k) k._k.name(who); }); } });
  /* v149: sharing the pass. The window itself comes only when somebody asks for it (assets/pass-share.js) */
  var SH = null; function shareLib() { return SH || (SH = new Promise(function (ok, no) { var l = D.createElement('link'), s = D.createElement('script'), n = 0, up = function () { if (++n === 2) ok(); }; l.rel = 'stylesheet'; l.href = '/assets/pass-share.css?v=150'; l.onload = up; l.onerror = up; s.src = '/assets/pass-share.js?v=150'; s.onload = up; s.onerror = function () { SH = null; no(); }; D.head.appendChild(l); D.body.appendChild(s); })); }
  function form_() { return $$('[data-pass-form]').filter(function (f) { return f.offsetHeight; })[0]; }
  W.NMXRoom = {
    lib: load,
    share: function () {
      var p = own(); if (p && p.t) return shareLib().then(function () { W.NMXShare.open(); }, function () {});
      try { sessionStorage.setItem('nmx-then', 'share'); } catch (e) {} var f = form_(); if (!f) { location.href = '/learn/premium-pass/#earn'; return Promise.resolve(); }            // no pass yet: that comes first, and then the window opens by itself
      f.scrollIntoView({ behavior: move ? 'smooth' : 'auto', block: 'center' }); var i = $('input:not([type=checkbox])', f); setTimeout(function () { if (i) i.focus({ preventScroll: true }); }, move ? 650 : 0); return Promise.resolve();
    },
    turn: function (g) { var k = $('[data-key3]', g); if (!k || !k._k || !k.offsetHeight) return Promise.resolve(); if (innerWidth < 900) k.scrollIntoView({ block: 'center', behavior: move ? 'smooth' : 'auto' }); return k._k.turn(); },
    /* the card as a picture, to keep or to post. It is drawn on this device and goes nowhere by itself */
    save: function (kind, b) {
      var was = b.textContent; b.disabled = true; b.textContent = 'One moment…'; var el = KEYS.filter(function (k) { return k.getAttribute('data-key3') === kind; })[0], p = own() || {};
      return (el ? mount(el) : load().then(function () { var x = D.createElement('div'); x.style.cssText = 'position:absolute;left:-9999px;width:400px;height:304px'; D.body.appendChild(x); KEYS.push(x); x.setAttribute('data-key3', kind); return W.NMXKey.mount(x, kind, { still: 1, name: p.f || p.n || '' }).then(function (k) { x._k = k; x._w = Promise.resolve(k); return k; }); })).then(function (k) {
        if (p.f || p.n) k.name(p.f || p.n); return new Promise(function (ok) { setTimeout(function () { k.picture().toBlob(ok, 'image/png'); }, 160); });
      }).then(function (blob) {
        var name = 'nmx-labs-' + (kind === 'house' ? 'workshop' : 'premium') + '-pass.png', f = null; try { f = new File([blob], name, { type: 'image/png' }); } catch (e) {} ev('key_picture', kind); b.disabled = false; b.textContent = was;
        if (f && navigator.canShare && navigator.canShare({ files: [f] }) && matchMedia('(pointer:coarse)').matches) return navigator.share({ files: [f] }).catch(function () {}); var a = D.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; D.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 6000);
      }).catch(function () { b.disabled = false; b.textContent = 'That didn’t work here'; });
    }
  };
  /* somebody who has just made a pass at a door of the premium courses wants to go on: the window with their pass opens */
  addEventListener('nmx-pass', function (e) { var x = e.detail || {}, then = ''; if (x.type !== 'lessons' || !x.by) return; try { then = sessionStorage.getItem('nmx-then'); sessionStorage.removeItem('nmx-then'); } catch (z) {} if (then !== 'share' && !/^(prem-hub|course|premium)$/.test(x.by)) return; var p = own(); if (p && p.t && p.q === 0) setTimeout(function () { W.NMXRoom.share(); }, 500); });
  /* v148: every finished lesson is a mark on the grey pass; the fifth one turns it blue */
  var WORDS = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten'];
  function dots(n, need) { var o = ''; for (var i = 0; i < need; i++) o += '<i' + (i < n ? ' class="on"' : '') + '></i>'; return '<span class="stp-d" aria-hidden="true">' + o + '</span>'; }
  W.NMXRoom.marks = function (n, need) { $$('[data-stamps]').forEach(function (e) { e.hidden = false; e.innerHTML = dots(n, need) + '<span>' + Math.min(n, need) + ' of ' + need + ' lessons</span>'; }); };
  W.NMXRoom.stamp = function (n, need) {
    var left = need - n; if (left <= 0 || $('.blu')) return; var t = $('.stm') || D.createElement('div'); t.className = 'stm'; t.setAttribute('role', 'status'); t.innerHTML = '<b>' + (WORDS[n] || n) + (n === 1 ? ' lesson' : ' lessons') + ' done</b>' + dots(n, need) + '<span>' + (WORDS[left] || left) + ' more, and your pass turns blue.</span><button type="button" aria-label="Close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>'; D.body.appendChild(t);
    var last = $$('i.on', t).pop(); if (last) last.classList.add('new'); $('button', t).onclick = function () { t.remove(); }; clearTimeout(t._o); t._o = setTimeout(function () { t.remove(); }, 9000); ev('card_mark', String(n));
  };
  W.NMXRoom.blue = function (name, how) {
    if ($('.blu')) return; var d = D.createElement('dialog'), old = $('.stm'); if (old) old.remove(); d.className = 'blu'; d.setAttribute('aria-labelledby', 'blu-h'); d.innerHTML = '<div class="blu-k" data-key3="house"><img src="/assets/keys/house.webp?v=150" alt="" width="1000" height="760"></div><h2 id="blu-h">Your pass has turned blue</h2><p>' + (how === 'share' ? 'Your shared pass has brought somebody in.' : 'You’ve finished five lessons.') + ' All ten premium courses are open for you now.</p><div class="blu-b"><a class="btn" href="/learn/#premium">Go to the courses</a><button type="button" class="btn btn--ghost">Stay here</button></div>'; D.body.appendChild(d); ev('card_blue', location.pathname);
    var k = $('.blu-k', d); function shut() { d.close(); d.remove(); } $('button', d).onclick = shut; $('a', d).onclick = function () { if (/^\/learn\/?$/.test(location.pathname)) shut(); }; d.addEventListener('cancel', function () { d.remove(); }); if (d.showModal) d.showModal(); else d.setAttribute('open', '');
    if (!can) { $('img', k).src = '/assets/keys/master.webp?v=150'; return; } load().then(function () { return W.NMXKey.mount(k, 'house', { zone: d, name: name || '' }); }).then(function (c) { k.classList.add('is3d'); setTimeout(function () { c.become('master'); }, 1500); }).catch(function () { $('img', k).src = '/assets/keys/master.webp?v=150'; });
  };
  D.addEventListener('click', function (e) { var s = e.target.closest('[data-share]'); if (s) { e.preventDefault(); W.NMXRoom.share(); return; } var b = e.target.closest('[data-ky-save],[data-pp-save]'); if (b) W.NMXRoom.save(b.getAttribute('data-pp-save') || (H.classList.contains('noprem') ? 'house' : 'master'), b); });
  /* your own key at the top of the lessons: the better one, if there is one */
  var KY = $('[data-ky]'); function mine() { if (!KY) return; var p = own(), pr = p && p.t && p.q !== 0, v = $('[data-key3]', KY); $('[data-ky-h]', KY).textContent = 'Your ' + (pr ? 'Premium' : 'Workshop') + ' pass' + (p && p.n ? ', ' + p.n : ''); if (!pr) return; $('[data-ky-t]', KY).textContent = 'It opens every lesson, every shop and all the premium courses. On another phone or computer, type the same email address and the code we send you.'; var m = $('[data-ky-m]', KY); m.textContent = 'Go to the courses'; m.setAttribute('href', '#premium-room'); m.setAttribute('data-rm-a', 'premium'); if (!v._w && v.getAttribute('data-key3') !== 'master') { v.setAttribute('data-key3', 'master'); $('img', v).src = $('img', v).src.replace('house', 'master'); } }
  mine(); addEventListener('nmx-pass', function (e) { if (/^(open|lessons)$/.test((e.detail || {}).type)) mine(); });

  /* ---------------- the courses, by tool */
  $$('[data-pre-f]').forEach(function (F) { var L = $$('[data-pre-list] > li', F.parentNode); F.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; var t = b.getAttribute('data-tag'); $$('button', F).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); L.forEach(function (li) { li.hidden = !!t && li.getAttribute('data-tags').split(' ').indexOf(t) < 0; }); ev('course_filter', b.textContent); }); });

  /* a link to something that is still behind the pass leads to the pass */
  D.addEventListener('click', function (e) { var a = e.target.closest('main a[href^="#"]'), t = a && D.getElementById(a.getAttribute('href').slice(1)), g = G.filter(function (x) { return x.offsetHeight; })[0]; if (!t || !g || t.getClientRects().length || a.closest('[data-at]')) return; e.preventDefault(); e.stopPropagation(); g.scrollIntoView({ behavior: move ? 'smooth' : 'auto', block: 'start' }); }, true);

  /* ---------------- two rooms */
  var M = $('.learn3[data-at]'); if (!M) return; var tabs = $$('[data-rm-a]');
  var sw = $('[data-sw]');
  function thumb() { var a = sw && $('[aria-current]', sw); if (!a || !a.offsetWidth) return; sw.style.setProperty('--x', a.offsetLeft + 'px'); sw.style.setProperty('--w', a.offsetWidth + 'px'); sw.classList.add('on'); }
  function paint() { var at = M.getAttribute('data-at'); tabs.forEach(function (a) { if (a.getAttribute('data-rm-a') === at) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }); thumb(); }
  addEventListener('resize', thumb); if (D.fonts && D.fonts.ready) D.fonts.ready.then(thumb);
  function enter(room) { if (M.getAttribute('data-at') === room) return; M.setAttribute('data-at', room); paint(); if (room === 'premium' && W.nmxStill) W.nmxStill(); dispatchEvent(new Event('resize')); ev('learn_room', room); }
  /* where an address leads: into its room, and to the pass if the place itself is still behind it */
  function place(id) { var t = id && D.getElementById(id), r = t && t.closest('[data-rm]'); if (!t) return null; if (/^room-/.test(id) && W.NMXHouse) { enter('premium'); W.NMXHouse.open(id.slice(5), { quiet: 1 }); return $('.hz') || t; } if (r) { enter(r.getAttribute('data-rm')); if (!t.getClientRects().length) t = $('.psc', r) || r; } return t; }
  D.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]'); if (!a || e.defaultPrevented || !M.contains(a) || a.hasAttribute('data-pk-key') || a.hasAttribute('data-label')) return; var id = a.getAttribute('href').slice(1), t = place(id); if (!t) return;
    if (a.hasAttribute('data-rm-a') || t.id !== id) { e.preventDefault(); e.stopPropagation(); history.replaceState(null, '', '#' + id); t.scrollIntoView({ behavior: move && t.id !== id ? 'smooth' : 'auto', block: 'start' }); }
  }, true);
  function go() { var id = location.hash.slice(1); if (!/^[a-z][a-z0-9-]*$/.test(id) || /^(pass|leave)-/.test(id)) return; var t = place(id); if (t) t.scrollIntoView({ block: 'start' }); }
  addEventListener('hashchange', go); paint(); if (location.hash) { go(); addEventListener('load', function () { setTimeout(go, 60); }); }
})();
