/* NMX Labs, v144: the pass comes on screen when the preview is over (assets/pass-room.css draws it, learn-pass.js makes the pass), and
   /learn/ has two rooms, the lessons and the premium courses. One is open at a time; every old address still finds its place. */
(function () {
  'use strict';
  var D = document, W = window, H = D.documentElement, $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); }, move = H.classList.contains('mo');
  function ev(t, d) { try { if (W.nmxEvent) W.nmxEvent(t, d || ''); } catch (e) {} }

  /* ---------------- the pass */
  var G = $$('.psc');
  G.forEach(function (g) {
    var c = $('[data-psc-card]', g), v = $('.psc-v', g), seen = false; if (!move || !W.IntersectionObserver) { g.classList.add('in'); return; }
    new IntersectionObserver(function (e, o) { if (!e[0].isIntersecting) return; o.disconnect(); g.classList.add('in', 'fly'); ev('pass_seen', location.pathname + (g.classList.contains('psc--p') ? '|premium' : '|studio')); setTimeout(function () { g.classList.remove('fly'); }, 1150); }, { threshold: .22 }).observe(g);
    g.addEventListener('pointermove', function (e) { if (e.pointerType !== 'mouse') return; var r = v.getBoundingClientRect(); c.style.setProperty('--ry', Math.max(-1, Math.min(1, (e.clientX - r.left) / r.width - .5)) * 22 + 'deg'); c.style.setProperty('--rx', Math.max(-1, Math.min(1, (e.clientY - r.top) / r.height - .5)) * -16 + 'deg'); });
    /* with a mouse or a trackpad the last bit goes by itself, once: the pass fills the screen. Never against somebody who scrolls up */
    if (!matchMedia('(hover:hover) and (pointer:fine)').matches) return; var last = scrollY, done = false, id = 0;
    addEventListener('scroll', function () {
      var down = scrollY > last; last = scrollY; if (done || !down || !g.offsetHeight) return; clearTimeout(id);
      id = setTimeout(function () { var t = g.getBoundingClientRect().top, top = (parseFloat(getComputedStyle(g).scrollMarginTop) || 0) + (parseFloat(getComputedStyle(H).scrollPaddingTop) || 0); if (t < innerHeight * .72 && t > top + 30) { done = true; g.scrollIntoView({ behavior: 'smooth', block: 'start' }); } else if (t <= top + 30) done = true; }, 110);
    }, { passive: true });
  });
  addEventListener('nmx-pass', function (e) { var d = e.detail || {}; if (d.type !== 'typing') return; $$('[data-psc-name]').forEach(function (n) { n.textContent = d.name || 'Your name'; n.classList.toggle('on', !!d.name); n.style.fontSize = d.name && d.name.length > 15 ? Math.max(5, 150 / d.name.length) + 'cqw' : ''; }); });

  /* a link to something that is still behind the pass leads to the pass */
  D.addEventListener('click', function (e) { var a = e.target.closest('main a[href^="#"]'), t = a && D.getElementById(a.getAttribute('href').slice(1)), g = G.filter(function (x) { return x.offsetHeight; })[0]; if (!t || !g || t.getClientRects().length || a.closest('[data-at]')) return; e.preventDefault(); e.stopPropagation(); g.scrollIntoView({ behavior: move ? 'smooth' : 'auto', block: 'start' }); }, true);

  /* ---------------- two rooms */
  var M = $('.learn3[data-at]'); if (!M) return; var tabs = $$('[data-rm-a]');
  function paint() { var at = M.getAttribute('data-at'); tabs.forEach(function (a) { if (a.getAttribute('data-rm-a') === at) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }); }
  function enter(room) { if (M.getAttribute('data-at') === room) return; M.setAttribute('data-at', room); paint(); if (room === 'premium' && W.nmxStill) W.nmxStill(); dispatchEvent(new Event('resize')); ev('learn_room', room); }
  /* where an address leads: into its room, and to the pass if the place itself is still behind it */
  function place(id) { var t = id && D.getElementById(id), r = t && t.closest('[data-rm]'); if (!t) return null; if (r) { enter(r.getAttribute('data-rm')); if (!t.getClientRects().length) t = $('.psc', r) || r; } return t; }
  D.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]'); if (!a || e.defaultPrevented || !M.contains(a)) return; var id = a.getAttribute('href').slice(1), t = place(id); if (!t) return;
    if (a.hasAttribute('data-rm-a') || t.id !== id) { e.preventDefault(); e.stopPropagation(); history.replaceState(null, '', '#' + id); t.scrollIntoView({ behavior: move && t.id !== id ? 'smooth' : 'auto', block: 'start' }); }
  }, true);
  function go() { var id = location.hash.slice(1); if (!/^[a-z][a-z0-9-]*$/.test(id) || /^(pass|leave)-/.test(id)) return; var t = place(id); if (t) t.scrollIntoView({ block: 'start' }); }
  addEventListener('hashchange', go); paint(); if (location.hash) { go(); addEventListener('load', function () { setTimeout(go, 60); }); }
})();
