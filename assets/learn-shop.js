/* NMX Labs, v138: the lessons as a shop. The slides with the paths, the shelves with their tabs, objects that slide in, the row with
   like, comment and share, and the lessons opening with the Workshop pass (learn-pass.js makes the pass; this file opens the page).
   Which lessons you've opened or finished stays in your own browser. Works without it too: everything is there, it only stands still. */
(function () {
  'use strict';
  var D = document, W = window, H = D.documentElement, $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); };
  var move = H.classList.contains('mo');
  function ev(t, d) { try { if (W.nmxEvent) W.nmxEvent(t, d); } catch (e) {} }
  function track(n, p) { try { if (W.nmxTrack) W.nmxTrack(n, p || {}); } catch (e) {} }
  /* sideways, with our own easing; resolves at the end */
  var going = new WeakMap();
  function glide(el, to, ms, end) {
    var from = el.scrollLeft, id = {}, t0 = 0; going.set(el, id); if (!move || !ms) { el.scrollLeft = to; if (end) end(); return; }
    el.style.scrollSnapType = 'none'; requestAnimationFrame(function run(t) {
      if (going.get(el) !== id) return; t0 = t0 || t; var k = Math.min(1, (t - t0) / ms), e = k < .5 ? 8 * k * k * k * k : 1 - Math.pow(-2 * k + 2, 4) / 2;
      el.scrollLeft = from + (to - from) * e; if (k < 1) return requestAnimationFrame(run); el.style.scrollSnapType = ''; if (end) end();
    });
  }
  function halt(el) { if (going.get(el)) { going.set(el, null); el.style.scrollSnapType = ''; } }

  /* ---------------- the slides */
  $$('[data-slider]').forEach(function (box) {
    var tr = $('[data-tr]', box), S = $$('[data-slide]', tr), nav = $$('[data-to]', box), n = S.length, at = 0, id = 0, busy = false, seen = false, hold = false, WAIT = 6500; if (n < 2) return;
    box.style.setProperty('--t', WAIT / 1000 + 's');
    var twin = S[0].cloneNode(true); twin.setAttribute('aria-hidden', 'true'); twin.removeAttribute('data-slide'); twin.setAttribute('data-slide', 'twin'); twin.classList.remove('on'); $$('a', twin).forEach(function (a) { a.tabIndex = -1; }); tr.appendChild(twin); var all = S.concat(twin);
    function mark(i) { at = i; S[i].classList.add('on'); if (i === 0) twin.classList.add('on'); nav.forEach(function (b, k) { b.setAttribute('aria-current', String(k === i)); }); var b = nav[i]; if (b && b.parentNode.scrollWidth > b.parentNode.clientWidth + 4) glide(b.parentNode, Math.max(0, b.offsetLeft - b.parentNode.offsetLeft - 20), 500); }
    function tidy() { S.forEach(function (s, k) { if (k !== at) s.classList.remove('on'); }); if (at !== 0) twin.classList.remove('on'); }      /* the old scene keeps its things until it is out of sight */
    function next() { clearTimeout(id); if (!hold && seen && move && !box.classList.contains('wait')) id = setTimeout(function () { go(at + 1); }, WAIT); }
    function go(i) {
      if (busy) return; clearTimeout(id); var w = tr.clientWidth; busy = true;
      if (i < 0) { tr.style.scrollSnapType = 'none'; tr.scrollLeft = n * w; i = n - 1; }
      mark(i % n); glide(tr, i * w, 1000, function () { if (i === n) { tr.style.scrollSnapType = 'none'; tr.scrollLeft = 0; tr.style.scrollSnapType = ''; } busy = false; tidy(); next(); });
    }
    function stop(v) { hold = v; box.classList.toggle('stop', v); var p = $('[data-pause]', box); if (p) p.setAttribute('aria-label', v ? 'Play the slides' : 'Stop the slides'); if (v) clearTimeout(id); else next(); }
    if (!move) stop(true);
    $$('[data-go]', box).forEach(function (b) { b.addEventListener('click', function () { go(at + Number(b.getAttribute('data-go'))); }); });
    nav.forEach(function (b, i) { b.addEventListener('click', function () { if (i !== at) go(i); ev('learn_slide', b.textContent); }); });
    $('[data-pause]', box).addEventListener('click', function () { stop(!hold); });
    function wait(v) { box.classList.toggle('wait', v); if (v) clearTimeout(id); else next(); }
    box.addEventListener('mouseenter', function () { wait(true); }); box.addEventListener('mouseleave', function () { wait(false); });
    box.addEventListener('focusin', function (e) { if (e.target.matches(':focus-visible')) wait(true); }); box.addEventListener('focusout', function () { wait(false); });
    tr.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); go(at + (e.key === 'ArrowRight' ? 1 : -1)); } });
    /* a swipe or a trackpad: follow it, and take the slide that is there when it settles */
    var rest = 0; ['touchstart', 'wheel', 'pointerdown'].forEach(function (k) { tr.addEventListener(k, function (e) { if (k === 'wheel' && Math.abs(e.deltaX) < Math.abs(e.deltaY)) return; if (busy) { halt(tr); busy = false; } clearTimeout(id); }, { passive: true }); });
    tr.addEventListener('scroll', function () { if (busy) return; clearTimeout(rest); var i = Math.round(tr.scrollLeft / tr.clientWidth); if (i % n !== at) mark(i % n); rest = setTimeout(function () { if (busy) return; if (Math.round(tr.scrollLeft / tr.clientWidth) === n) { tr.style.scrollSnapType = 'none'; tr.scrollLeft = 0; tr.style.scrollSnapType = ''; } tidy(); next(); }, 160); }, { passive: true });
    var wd = tr.clientWidth; addEventListener('resize', function () { if (tr.clientWidth !== wd) { wd = tr.clientWidth; halt(tr); busy = false; tr.scrollLeft = at * wd; } });
    S[0].classList.remove('on');
    if (W.IntersectionObserver) new IntersectionObserver(function (e) { seen = e[0].isIntersecting; if (seen) { if (!S.some(function (s) { return s.classList.contains('on'); })) mark(at); box.classList.remove('wait'); next(); } else { clearTimeout(id); box.classList.add('wait'); } }, { threshold: .35 }).observe(tr); else mark(0);
    all.forEach(function (s) { $$('img', s).forEach(function (i) { i.loading = s === S[0] || s === twin ? 'eager' : i.loading; }); });
    if (W.IntersectionObserver) new IntersectionObserver(function (e, o) { if (e[0].isIntersecting) { o.disconnect(); $$('img', tr).forEach(function (i) { i.loading = 'eager'; }); } }, { rootMargin: '700px' }).observe(box);      // the next scenes are ready before they slide in
  });

  /* ---------------- v141: what do you want to make? One choice, one answer; and the bar that says where you are */
  var GO = $$('[data-goal]'), GP = $$('[data-goal-p]');
  GO.forEach(function (b, i) { b.addEventListener('click', function () {
    GO.forEach(function (x, k) { x.setAttribute('aria-pressed', String(k === i)); }); GP.forEach(function (p, k) { p.hidden = k !== i; p.classList.toggle('in-now', k === i); });
    var row = b.parentNode; if (row.scrollWidth > row.clientWidth + 4) glide(row, Math.max(0, Math.min(row.scrollWidth - row.clientWidth, b.offsetLeft - row.offsetLeft - 60)), 500); ev('learn_goal', $('.go-t', b).textContent);
  }); });
  /* a jump inside the page lands where it should, also when something on the way has grown while it passed */
  D.addEventListener('click', function (e) {
    var l = e.target.closest('.learn3 a[href^="#"]'), t = l && D.getElementById(l.getAttribute('href').slice(1)); if (!t || t.closest('[data-studio]')) return; var n = 0, last = -1, stopIt = false;
    ['wheel', 'touchstart', 'keydown'].forEach(function (k) { addEventListener(k, function () { stopIt = true; }, { once: true, passive: true }); });
    var look = function () { if (stopIt) return; if (scrollY !== last) { last = scrollY; return setTimeout(look, 140); } var want = parseFloat(getComputedStyle(t).scrollMarginTop) + (parseFloat(getComputedStyle(H).scrollPaddingTop) || 0), off = t.getBoundingClientRect().top - want; if (Math.abs(off) > 12 && n++ < 3 && scrollY + innerHeight < H.scrollHeight - 4) { last = -1; t.scrollIntoView({ behavior: move ? 'smooth' : 'auto', block: 'start' }); setTimeout(look, 200); } };
    setTimeout(look, 300);
  });
  $$('[data-door]').forEach(function (a) { a.addEventListener('click', function () { ev('learn_door', a.getAttribute('data-door')); }); });
  var LB = $('[data-lb]');
  if (LB) {
    var spots = $$('[data-spy]').concat($$('[data-studio]')), LA = $$('[data-lb-a]', LB), was = '', tick = 0;
    var spy = function () { tick = 0; var y = innerHeight * .42, on = ''; spots.forEach(function (s) { var r = s.getBoundingClientRect(); if (r.top <= y && r.bottom > y) on = s.getAttribute('data-spy') || 'premium'; }); if (on !== was) { was = on; LA.forEach(function (x) { if (x.getAttribute('data-lb-a') === on) x.setAttribute('aria-current', 'true'); else x.removeAttribute('aria-current'); }); } };
    addEventListener('scroll', function () { if (!tick) tick = requestAnimationFrame(spy); }, { passive: true }); addEventListener('resize', spy); spy();
  }

  /* ---------------- objects slide in the first time you see them */
  if (move) { var io = new IntersectionObserver(function (L) { L.forEach(function (x) { if (x.isIntersecting) { io.unobserve(x.target); x.target.classList.add('in'); } }); }, { threshold: .25 }); $$('[data-glide]').forEach(function (n) { io.observe(n); }); }
  else $$('[data-glide]').forEach(function (n) { n.classList.add('in'); });

  /* ---------------- the shelf */
  var T = $('[data-row]');
  if (T) {
    var box = T.parentNode, L = $$('li', T), shelf = 'first', tool = $('[data-tool]'), out = $('.tb-o'), full = $('[data-all]'), open = false, back = $('[data-by="-1"]', box), fwd = $('[data-by="1"]', box);
    var fits = function (li) { var t = tool.value; return (open || shelf === '' ? true : shelf === 'first' ? li.hasAttribute('data-first') : shelf.slice(0, 2) === 'lv' ? li.getAttribute('data-lv') === shelf.slice(2) : li.getAttribute('data-ai') === shelf.slice(2)) && (!t || li.getAttribute('data-tools').split('|').indexOf(t) > -1); };
    var arrows = function () { if (open) return; back.hidden = T.scrollLeft < 8; fwd.hidden = T.scrollLeft > T.scrollWidth - T.clientWidth - 8; };
    var fill = function (sway) {
      var n = 0; L.forEach(function (li) { var y = fits(li); li.hidden = !y; if (y) li.style.setProperty('--i', Math.min(9, n++)); });
      T.classList.remove('sway'); if (sway && move) { void T.offsetWidth; T.classList.add('sway'); setTimeout(function () { T.classList.remove('sway'); }, 1500); }
      halt(T); T.scrollLeft = 0; out.textContent = n ? (tool.value ? n + (n === 1 ? ' lesson' : ' lessons') + ' with ' + tool.value + '.' : '') : 'No lesson fits both. Choose another tool, or see them all.'; arrows();
    };
    $$('[data-shelf]').forEach(function (b) { b.addEventListener('click', function () { shelf = b.getAttribute('data-shelf'); if (open) grid(false, true); $$('[data-shelf]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); fill(true); ev('learn_filter', b.textContent); }); });
    tool.addEventListener('change', function () { if (tool.value && !open) { shelf = ''; $$('[data-shelf]').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); }); } else if (!tool.value && !shelf) { shelf = 'first'; $('[data-shelf="first"]').setAttribute('aria-pressed', 'true'); } fill(true); if (tool.value) ev('learn_filter', 'tool|' + tool.value); });
    var grid = function (v, quiet) { open = v; T.classList.toggle('shg--row', !v); box.classList.toggle('open', v); full.setAttribute('aria-expanded', String(v)); full.textContent = v ? 'Show fewer' : 'View all ' + L.length; $$('[data-shelf]').forEach(function (x) { x.setAttribute('aria-pressed', String(!v && x.getAttribute('data-shelf') === shelf)); }); if (!quiet) fill(true); };
    full.addEventListener('click', function () { if (!open) { tool.value = ''; } if (open && !shelf) shelf = 'first'; grid(!open); });
    [back, fwd].forEach(function (b) { b.addEventListener('click', function () { var w = L.filter(function (x) { return !x.hidden; })[0].offsetWidth + 16; glide(T, Math.max(0, Math.min(T.scrollWidth - T.clientWidth, T.scrollLeft + Number(b.getAttribute('data-by')) * w * Math.max(1, Math.floor(box.clientWidth / w)))), 800, arrows); }); });
    T.addEventListener('scroll', arrows, { passive: true }); addEventListener('resize', arrows);
    if (W.IntersectionObserver && move) { new IntersectionObserver(function (e, o) { if (e[0].isIntersecting) { o.disconnect(); fill(true); } }, { threshold: .12 }).observe(box); } fill(false);
  }

  /* ---------------- like, comment, share */
  var canon = $('link[rel="canonical"]'), ADDR = canon ? canon.href : location.origin + location.pathname, NAME = (($('h1') || {}).textContent || D.title).replace(/\s+/g, ' ').trim();
  function link(n) { return ADDR + '?utm_source=' + n + '&utm_medium=social&utm_campaign=share'; }
  function shared(how) { ev('share', how + '|' + location.pathname); track('Share', { method: how, item_id: location.pathname }); }
  $$('[data-social]').forEach(function (row) {
    var heart = $('[data-heart]', row), menu = $('[data-share-menu]', row), sh = $('[data-share]', row);
    if (heart) {                                                          // the heart itself lives in the block at the end; this one presses it and shows the same
      var real = function () { return $('.like-btn'); }, paint = function () { var b = real(); if (!b) return; var y = b.getAttribute('aria-pressed') === 'true', c = $('.like-count', b); heart.setAttribute('aria-pressed', String(y)); $('span', heart).textContent = y ? 'Liked' : 'Like'; $('b', heart).textContent = c ? (c.textContent.match(/\d+/) || [''])[0] : ''; };
      heart.addEventListener('click', function () { var b = real(); if (!b) return; b.click(); setTimeout(paint, 30); });
      var find = function (k) { var b = real(); if (b && $('.like-heart', b)) { paint(); new MutationObserver(paint).observe(b, { attributes: true, childList: true, subtree: true, characterData: true }); } else if (k < 40) setTimeout(function () { find(k + 1); }, 250); else heart.hidden = true; }; find(0);
    }
    if (!sh) return;
    menu.innerHTML = '<a href="https://wa.me/?text=' + encodeURIComponent(NAME + '\n' + link('whatsapp')) + '" data-how="whatsapp">WhatsApp</a><a href="https://www.linkedin.com/sharing/share-offsite/?url=' + encodeURIComponent(link('linkedin')) + '" data-how="linkedin">LinkedIn</a><a href="https://twitter.com/intent/tweet?text=' + encodeURIComponent(NAME) + '&url=' + encodeURIComponent(link('x')) + '" data-how="x">X</a><a href="mailto:?subject=' + encodeURIComponent(NAME) + '&body=' + encodeURIComponent(link('email')) + '" data-how="email">Email</a><button type="button" data-how="copy">Copy the link</button>';
    $$('a[href^="http"]', menu).forEach(function (a) { a.target = '_blank'; a.rel = 'noopener'; });
    var shut = function (f) { menu.hidden = true; sh.setAttribute('aria-expanded', 'false'); if (f) sh.focus(); };
    sh.addEventListener('click', function () { if (navigator.share && matchMedia('(pointer:coarse)').matches) { navigator.share({ title: NAME, url: link('phone') }).then(function () { shared('device'); }, function () {}); return; } var o = menu.hidden; menu.hidden = !o; sh.setAttribute('aria-expanded', String(o)); if (o) $('a', menu).focus(); });
    menu.addEventListener('click', function (e) { var b = e.target.closest('[data-how]'); if (!b) return; var how = b.getAttribute('data-how'); if (how !== 'copy') { shared(how); return shut(); } var ok = function () { b.textContent = 'Copied'; shared('copy'); setTimeout(function () { b.textContent = 'Copy the link'; shut(true); }, 1300); }; if (navigator.clipboard) navigator.clipboard.writeText(link('copy')).then(ok, function () { b.textContent = ADDR; }); else b.textContent = ADDR; });
    D.addEventListener('click', function (e) { if (!menu.hidden && !row.contains(e.target)) shut(); }); row.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) shut(true); });
  });
  var CL = $('[data-c-list]'), cn = $('[data-c-n]'); if (CL && cn) { var cc = function () { var n = $$('.c-item:not(.c-reply)', CL).length; cn.textContent = n ? n : ''; }; new MutationObserver(cc).observe(CL, { childList: true }); cc(); }

  /* ---------------- the pass opens the lessons */
  function pass() { try { return JSON.parse(localStorage.getItem('nmx-studio-pass') || 'null'); } catch (e) { return null; } }
  var names = $$('[data-pc-name]'); addEventListener('nmx-pass', function (e) {
    var d = e.detail || {};
    if (d.type === 'typing') names.forEach(function (n) { n.textContent = d.name || ''; n.classList.toggle('on', !!d.name); n.style.fontSize = 'calc(var(--u)*' + Math.max(.07, Math.min(.16, 1.95 / Math.max(1, (d.name || '').length))).toFixed(3) + ')'; });
    if (d.type === 'close') { H.classList.add('nopass'); begin(); }
    if (d.type === 'open' || d.type === 'lessons') { var was = H.classList.contains('nopass'); H.classList.remove('nopass'); begin(); prefill(); if (was && !d.now && !/^prem|^course/.test(d.by)) welcome(); }
  });
  function begin() { var b = $('[data-begin]'); if (!b) return; var shut = H.classList.contains('nopass') && $('.sl-in'); b.textContent = shut ? 'Open this lesson' : b.getAttribute('data-open-text'); b.setAttribute('href', shut ? '#open' : '#practice'); }
  function prefill() { var p = pass(), n = $('[data-c-form] [name=name]'); if (p && p.f && n && !n.value) n.value = p.f; }
  function welcome() {
    var ky = $('[data-ky]'), kh = ky && $('[data-ky-h]', ky); if (ky && ky.offsetHeight) { kh.tabIndex = -1; kh.style.outline = '0'; ky.scrollIntoView({ block: 'start', behavior: move ? 'smooth' : 'auto' }); kh.focus({ preventScroll: true }); return; }      // v145: on /learn/ the pass itself says it
    var inn = $('.sl-in') || $('[data-more]') || $('.sp .shx'), hi = $('[data-hi]'), p = pass() || {}; if (!inn || !hi) return;
    hi.textContent = 'Welcome in' + (p.n ? ', ' + p.n : '') + '. ' + (p.t && p.q !== 0 ? 'Every lesson is open now, and so are the premium courses.' : 'Every lesson is open now.') + (p.t ? ' On another device, type the same email again.' : ''); hi.hidden = false;
    inn.classList.add('now'); inn.scrollIntoView({ block: 'start', behavior: move ? 'smooth' : 'auto' }); hi.focus({ preventScroll: true });
  }
  begin(); prefill();
  $$('a[href="#open"],a[href="#practice"],[data-begin]').forEach(function (a) { a.addEventListener('click', function (e) { var t = $(a.getAttribute('href')); if (!t) return; e.preventDefault(); t.scrollIntoView({ block: 'start', behavior: move ? 'smooth' : 'auto' }); var i = t.id === 'open' && $('.spf-s:not([hidden]) input', t); if (i && matchMedia('(hover:hover)').matches) i.focus({ preventScroll: true }); ev('learn_begin', location.pathname); }); });
})();
