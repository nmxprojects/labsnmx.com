/* NMX Labs, v145, v148: the previews. On /learn/ the lessons lie on a workbench as objects; whoever picks one up plays its beginning there. A lesson, a shop or a course begins right here on the table; after its first moves it stops at the interesting place and
   asks the question the rest answers. The pieces themselves are the ones of the lessons (assets/labs.js, assets/cases.js). */
(function () {
  'use strict';
  var D = document, W = window, H = D.documentElement, move = H.classList.contains('mo'), box = D.querySelector('[data-peek]'); if (!box) return;
  function $(s, c) { return (c || D).querySelector(s); } function $$(s, c) { return [].slice.call((c || D).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function ev(t, d) { try { if (W.nmxEvent) W.nmxEvent(t, d || ''); } catch (e) {} }
  var kind = box.getAttribute('data-peek'), T = $('[data-pk-table]', box), E = $('[data-pk-end]', box), all = null, at = null, run = 0, V = '?v=148';
  /* so many moves, then the preview is over; a win ends it at once */
  var MOVES = { pick: 3, order: 3, sort: 4, light: 2, crop: 2, type: 3, contrast: 3, spot: 2, grade: 3, camera: 3, flow: 2, cover: 3, mask: 2, prompt: 2, pen: 2, cut: 3, caption: 3, jcut: 2, mixer: 3, ease: 3, reframe: 2, choose: 1, compare: 1, tally: 4, hours: 4 };
  var BN = $('[data-bn]', box), PL = $('[data-bn-play]', box);
  function open_() { return kind === 'course' ? !H.classList.contains('noprem') : !H.classList.contains('nopass'); }

  function table(x, by) {
    at = x; var id = ++run, n = 0, t0 = 0, last = 0, over = false, clock = 0; E.hidden = true; T.inert = false; if (BN) { BN.style.setProperty('--bn', x.w); BN.classList.add('on'); PL.hidden = false; } T.classList.remove('pk-over'); T.style.setProperty('--wall', x.w); T.style.setProperty('--ac', x.w); T.setAttribute('data-type', x.type);
    var chat = x.chat && x.chat.length ? '<ol class="msgs">' + x.chat.map(function (m, i) { return '<li class="' + (m[0] === 'You' ? 'yo' : 'th') + (i && x.chat[i - 1][0] === m[0] ? '' : ' nw') + '" style="--i:' + i + '"><b>' + esc(m[0]) + '</b><span>' + esc(m[1]) + '</span></li>'; }).join('') + '</ol>' : '';
    T.innerHTML = (x.m ? '<p class="pk-n0"><b>' + esc(x.n) + '</b> <span>' + (x.name ? esc(x.name) + ', ' : '') + esc(x.m) + '</span></p>' : '') + (x.shop ? '<div class="pk-s' + (x.type === 'compare' || x.cfg.grid ? ' pk-s--t">' : '"><img src="/assets/cases/' + x.shop + '-720.webp' + V + '" alt="Inside ' + esc(x.name) + '" width="720" height="450" decoding="async">') + chat + '</div>' : '') +
      '<section class="lab' + (x.case ? ' cw cw-' + x.type : '') + '" data-lab="' + (x.case ? '' : x.type) + '" data-case="' + (x.case ? x.type : '') + '" aria-label="' + esc(x.g) + '"><div class="lab-top"><h3 class="lab-goal">' + esc(x.g) + '</h3><button type="button" data-reset' + (x.case ? ' hidden' : '') + '>Start over</button></div><div class="' + (x.case ? 'cw-s' : 'lab-stage') + '" data-stage></div><p class="lab-say" role="status" aria-live="polite"></p><div class="lab-win" hidden><p class="lab-win-t"></p></div><script type="application/json"></' + 'script></section>';
    var S = $('.lab', T), win = $('.lab-win', S); $('script', S).textContent = JSON.stringify(x.cfg).replace(/<\//g, '<\\/');
    ready(x.case ? 'NMXCase' : 'NMXLab', function (api) { if (id !== run) return; api.start(S); if (!x.case) { var o = document.documentElement; o.classList.remove('lab-on'); } });
    function end(why, wait) { if (over) return; over = true; clearTimeout(clock); setTimeout(function () { if (id === run) finish(x, why); }, wait); }
    new MutationObserver(function (m, o) { if (win.hidden) return; o.disconnect(); var t = $('.lab-win-t', win).textContent, s = $('.lab-say', S); if (t && !s.textContent) s.textContent = t; end('win', 1700); }).observe(win, { attributes: true, attributeFilter: ['hidden'] });
    var most = kind === 'course' ? 99 : MOVES[x.type] || 3;
    function step(e) { var now = Date.now(); if (over || id !== run || now - last < 260 || e.target.closest('[data-reset]') || !e.target.closest('[data-stage]')) return; last = now; n++; if (n === 1) { t0 = now; ev('peek_play', x.s); clock = setTimeout(function () { end('time', 0); }, kind === 'course' ? 150000 : 60000); } if (n >= most) end('moves', x.type === 'choose' ? 2800 : 1900); }
    S.addEventListener('pointerup', step); S.addEventListener('click', function (e) { if (!e.detail) step(e); }); S.addEventListener('keyup', function (e) { if (/^Arrow/.test(e.key)) step(e); });
    if (kind === 'hub') $$('[data-pk]', box).forEach(function (a) { if (a.getAttribute('data-pk') === x.s) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }); if (by) ev('peek_open', x.s);
  }
  function ready(name, go) { var n = 0; (function look() { if (W[name]) return go(W[name]); if (n++ < 150) setTimeout(look, 80); })(); }
  function finish(x, why) {
    T.inert = true; T.classList.add('pk-over'); $('[data-pk-hook]', E).textContent = x.k; $('[data-pk-in]', E).textContent = box.getAttribute('data-in') || (x.shop ? x.who + ' is waiting. The rest of the story takes about ' + x.m + '.' : 'The rest of the lesson: the steps for the real program, what to do when it goes wrong, and two questions.');
    E.hidden = false; if (move) { E.classList.remove('up'); void E.offsetWidth; E.classList.add('up'); } ev('peek_end', x.s + '|' + why);
  }

  /* the key: to the pass, and straight into its first field */
  $('[data-pk-key]', E).addEventListener('click', function () { ev('peek_key', at ? at.s : ''); setTimeout(function () { var i = $('.psc:not([hidden]) form input[name=email]'); if (i && i.offsetHeight) i.focus({ preventScroll: true }); }, move ? 900 : 60); });

  if (kind === 'course') return near(function () { table(JSON.parse($('[data-pk-data]', box).textContent)); });
  if (kind === 'here') return near(function () { var L = $('.sl-in .lab'); if (!L) { box.hidden = true; return; } table({ s: box.getAttribute('data-slug'), n: '', g: $('.lab-goal', L).textContent, k: box.getAttribute('data-hook'), w: getComputedStyle(L).getPropertyValue('--ac') || '#e9e7e3', type: L.getAttribute('data-lab'), cfg: JSON.parse($('script[type="application/json"]', L).textContent) }); });

  /* the table on /learn/, and the shelves */
  function near(go) { if (open_()) return; if (!W.IntersectionObserver) return go(); var o = new IntersectionObserver(function (e) { if (e[0].isIntersecting) { o.disconnect(); go(); } }, { rootMargin: '700px 0px' }); o.observe(box); }
  var GR = ''; function ground() { if (BN && !BN.classList.contains('on')) BN.style.setProperty('--bn', GR); }
  function shelf(k, quiet) { $$('[data-pk-tab]', box).forEach(function (b) { var on = b.getAttribute('data-pk-tab') === k; b.setAttribute('aria-pressed', String(on)); if (on) GR = b.getAttribute('data-g'); }); $$('[data-pk-shelf]', box).forEach(function (s) { s.hidden = s.getAttribute('data-pk-shelf') !== k; }); ground(); if (!quiet) ev('peek_shelf', k); }
  /* the object goes back to its place, and the table is as it was */
  function back(focus) { if (!BN) return; run++; var s = at && at.s; at = null; BN.classList.remove('on'); PL.hidden = true; E.hidden = true; T.innerHTML = ''; ground(); var a = s && $('[data-pk="' + s + '"]', box); if (a && focus) a.focus({ preventScroll: true }); var t = BN.getBoundingClientRect().top; if (t < 100) scrollTo({ top: Math.max(0, scrollY + t - 150), behavior: 'auto' }); }
  function show(slug, by) { if (!all || !all[slug]) return false; table(all[slug], by); return true; }
  function up() { var r = (BN || T).getBoundingClientRect(), top = 150; if (r.top < 90 || r.top > innerHeight * .4) scrollTo({ top: Math.max(0, scrollY + r.top - top), behavior: move ? 'smooth' : 'auto' }); }
  near(function () { fetch('/learn/peeks.json' + V).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) { all = d; }).catch(function () {}); });      // without it the shelves are simply links
  $$('[data-pk-tab]', box).forEach(function (b) { b.addEventListener('click', function () { shelf(b.getAttribute('data-pk-tab')); if (BN && BN.classList.contains('on')) back(); var r = b.parentNode; if (r.scrollWidth > r.clientWidth) r.scrollTo({ left: b.offsetLeft - 20, behavior: move ? 'smooth' : 'auto' }); }); });
  box.addEventListener('click', function (e) { var a = e.target.closest('[data-pk]'); if (!a || open_() || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; if (show(a.getAttribute('data-pk'), 1)) { e.preventDefault(); up(); } });
  if (BN) { $('[data-bn-back]', BN).addEventListener('click', function () { back(true); }); var cur = $('[data-pk-tab][aria-pressed=true]', BN); GR = cur ? cur.getAttribute('data-g') : ''; D.addEventListener('keydown', function (e) { if (e.key === 'Escape' && BN.classList.contains('on') && BN.contains(D.activeElement)) back(true); }); }
  $('[data-pk-next]', E).addEventListener('click', function () { var L = $$('[data-pk]', box), i = L.findIndex(function (a) { return at && a.getAttribute('data-pk') === at.s; }), n = L[(i + 1) % L.length]; shelf(n.closest('[data-pk-shelf]').getAttribute('data-pk-shelf'), true); show(n.getAttribute('data-pk'), 1); up(); });
})();
