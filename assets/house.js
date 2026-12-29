/* NMX Labs, v148: the house of courses on /learn/. Every course is a room. Choosing one opens its words here, and the 3D house (assets/studio.js) sends its camera
   there; where 3D doesn't run, a picture of the house and of the room stand in for it. Addresses like /learn/#room-web open a room directly. */
(function () {
  'use strict';
  var D = document, W = window, R = D.querySelector('[data-studio]'); if (!R) return;
  function $$(s, c) { return [].slice.call((c || D).querySelectorAll(s)); } function $(s, c) { return (c || D).querySelector(s); }
  function ev(t, d) { try { if (W.nmxEvent) W.nmxEvent(t, d || ''); } catch (e) {} }
  var P = $$('.hs-p', R), L = $$('[data-label]', R), F = $('[data-pre-f]', R.parentNode), N = $('[data-hs-now]', R), at = 'home', only = null, move = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  function names() { return L.map(function (a) { return a.getAttribute('data-label'); }).filter(function (n) { return !only || only.indexOf(n) >= 0; }); }
  function tell(t, d) { R.dispatchEvent(new CustomEvent(t, { detail: d })); }
  function seen() { var v = $('.hs-view', R).getBoundingClientRect(), top = 140; if (v.top > top + 40 || v.top < 60) scrollTo({ top: Math.max(0, scrollY + v.top - top), behavior: move ? 'smooth' : 'auto' }); }
  function open(n, o) {
    o = o || {}; if (n !== 'home' && !P.some(function (p) { return p.getAttribute('data-view') === n; })) return false; var same = n === at; at = n;
    P.forEach(function (p) { p.hidden = p.getAttribute('data-view') !== n; }); R.classList.toggle('in', n !== 'home'); if (n === 'home') R.removeAttribute('data-room'); else R.setAttribute('data-room', n);
    if (same) return true; tell('st-go', n); var h = n === 'home' ? null : $('.hs-p:not([hidden]) h3', R), l = $$('[data-label="' + n + '"]', R)[0]; if (N && l) { var A = names(); N.textContent = (A.indexOf(n) + 1) + ' of ' + A.length; }
    if (!o.quiet) { if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); } history.replaceState(null, '', n === 'home' ? '#premium' : '#room-' + n); ev('course_room', n); seen(); } return true;
  }
  function step(d) { var A = names(), i = A.indexOf(at); open(A[(i + d + A.length) % A.length]); }
  L.forEach(function (a) { a.addEventListener('click', function (e) { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); open(a.getAttribute('data-label')); }); });
  R.addEventListener('st-pick', function (e) { open(e.detail); });
  R.addEventListener('click', function (e) {
    var b = e.target.closest('[data-hs-go]'), t = e.target.closest('[data-hs-tab]'); if (b) { var v = b.getAttribute('data-hs-go'); if (v === 'home') { var was = at; open('home'); var l = $('[data-label="' + was + '"]', R); if (l) l.focus({ preventScroll: true }); } else step(Number(v)); }
    if (t) { var p = t.closest('.hs-p'), k = t.getAttribute('data-hs-tab'); p.classList.toggle('try', k === 'try'); $$('[data-hs-tab]', p).forEach(function (x) { x.setAttribute('aria-pressed', String(x === t)); }); $$('[data-hs-part]', p).forEach(function (x) { x.hidden = x.getAttribute('data-hs-part') !== k; }); if (k === 'try') ev('room_try', at); }
  });
  D.addEventListener('keydown', function (e) { if (at === 'home' || !R.offsetHeight || /^(INPUT|TEXTAREA|SELECT)$/.test((D.activeElement || {}).tagName || '')) return; if (e.key === 'Escape') open('home'); });
  /* by tool: the light goes out in the other rooms */
  if (F) F.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; var t = b.getAttribute('data-tag'); $$('button', F).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); only = t ? L.filter(function (a) { return (a.getAttribute('data-tags') || '').split(' ').indexOf(t) >= 0; }).map(function (a) { return a.getAttribute('data-label'); }) : null; L.forEach(function (a) { a.classList.toggle('off', !!only && only.indexOf(a.getAttribute('data-label')) < 0); }); if (at !== 'home') open('home', { quiet: 1 }); tell('st-only', only); ev('course_filter', b.textContent); });
  /* without 3D the picture of the room takes the place of the house */
  function pic() { if (!R.classList.contains('no3d')) return; var B = $('.hs-box', R), p = $('.hs-p[data-view="' + at + '"] .hs-pic', R); if (p) { p.setAttribute('data-of', at); B.appendChild(p); } $$('.hs-pic', B).forEach(function (f) { var on = f.getAttribute('data-of') === at; if (f.classList.contains('on') !== on) f.classList.toggle('on', on); }); }
  new MutationObserver(pic).observe(R, { attributes: true, attributeFilter: ['class', 'data-room'] }); pic();
  W.NMXHouse = { open: open, get at() { return at; } };
})();
