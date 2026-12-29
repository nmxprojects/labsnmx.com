/* NMX Labs v150 (29 Dec 2026): the bar at the bottom of the homepage on phones (scripts/build_news.py, TABBAR_HTML).
   Learn: the cap tips and throws a pencil, a ruler and other small tools; they fly up, turn and fade out. It does so on its own now and then,
   and at a touch. Home: the roof lifts and the door shows. Blog: the lines write themselves. Cart: it rolls. news60 burns (stylesheet only).
   A link is never held back: the movement starts with the finger, the page opens as fast as before. */
(function () {
  'use strict';
  var D = document, W = window, bar = D.querySelector('.m-tabbar'); if (!bar || !bar.animate) return;
  var calm = matchMedia('(prefers-reduced-motion: reduce)'), all = function (s, r) { return [].slice.call((r || bar).querySelectorAll(s)); }, busy = {};
  var svg = function (b) { return '<svg viewBox="0 0 24 24" aria-hidden="true">' + b + '</svg>'; };
  var TOOLS = [
    svg('<g transform="rotate(38 12 12)"><path fill="#ffc530" d="M9.5 5h5v12h-5z"/><path fill="#f2a900" d="M12.8 5h1.7v12h-1.7z"/><path fill="#f4d9b0" d="M9.5 17h5L12 22.4z"/><path fill="#111110" d="M11 20.2h2L12 22.4z"/><path fill="#c9c6be" d="M9.5 3.4h5V5h-5z"/><path fill="#ff8fb1" d="M9.5 2.6q0-1.6 2.5-1.6t2.5 1.6v.8h-5z"/></g>'),
    svg('<g transform="rotate(-32 12 12)"><rect x="1" y="8.4" width="22" height="7.2" rx="1.1" fill="#ff5a2b"/><path stroke="#fff" stroke-width="1.1" stroke-linecap="round" d="M4 8.9v3M7 8.9v2M10 8.9v3M13 8.9v2M16 8.9v3M19 8.9v2"/></g>'),
    svg('<path fill="#4b6bfb" fill-rule="evenodd" d="M3.2 3.6 20.6 21H4.4a1.2 1.2 0 0 1-1.2-1.2zM7.4 13v3.9h3.9z"/>'),
    svg('<g transform="rotate(34 12 12)"><rect x="10.6" y="1.4" width="2.8" height="11.6" rx="1.3" fill="#a5672f"/><path fill="#c9c6be" d="M9.9 12.4h4.2v3H9.9z"/><path fill="#e42030" d="M9.9 15.4h4.2c.7 3-.7 5-2.1 7-1.4-2-2.8-4-2.1-7z"/></g>'),
    svg('<g transform="rotate(-24 12 12)"><rect x="4" y="7.6" width="16" height="8.8" rx="2" fill="#ff8fb1"/><path fill="#3f6fd8" d="M10.4 7.6H18a2 2 0 0 1 2 2v4.8a2 2 0 0 1-2 2h-7.6z"/></g>'),
    svg('<path fill="none" stroke="#2a9d6f" stroke-width="2.1" stroke-linecap="round" d="M15.6 7.4 8.7 14.3a2.1 2.1 0 0 0 3 3l7.4-7.4a4.1 4.1 0 0 0-5.8-5.8L5.6 11.8a6 6 0 0 0 8.5 8.5l5.2-5.2"/>')
  ], next = 0;
  // one thing in the air: thrown up and to the side, pulled down again, fading on its way
  function fly(x, y, i, big) {
    var e = D.createElement('span'), ms = 1250 + i * 60, vx = [-64, -18, 16, -42, -2][i % 5] * (.85 + Math.random() * .3), up = (big ? 104 : 88) * [1, .86, 1.16, .94, 1.08][i % 5], turn = (vx < 0 ? -1 : 1) * (150 + Math.random() * 130), k = [], n = 14;
    e.className = 'tb-toss'; e.setAttribute('aria-hidden', 'true'); e.innerHTML = TOOLS[next++ % TOOLS.length]; e.style.opacity = 0; D.body.appendChild(e);
    for (var j = 0; j <= n; j++) { var t = j / n, h = up * (2.35 * t - 1.72 * t * t) / .803;
      k.push({ transform: 'translate3d(' + (x + vx * t).toFixed(1) + 'px,' + (y - h).toFixed(1) + 'px,0) rotate(' + (turn * t).toFixed(1) + 'deg) scale(' + Math.min(1, .45 + t * 3).toFixed(2) + ')', opacity: t < .06 ? t / .06 : t < .52 ? 1 : Math.max(0, 1 - (t - .52) / .44), offset: t }); }
    e.animate(k, { duration: ms, delay: i * 85, easing: 'linear', fill: 'backwards' }).onfinish = function () { e.remove(); };
  }
  var PLAY = {
    learn: function (a, big) {
      var c = a.querySelector('.tb-cap'), r = a.querySelector('svg').getBoundingClientRect(); if (r.top > innerHeight || !r.width) return 0;
      c.animate([{ transform: 'none' }, { transform: 'translateY(1.5px) scaleY(.8)', offset: .12 }, { transform: 'translate(-2px,-6px) rotate(-24deg)', offset: .3 }, { transform: 'translate(-1px,-5px) rotate(-17deg)', offset: .58 }, { transform: 'translateY(1px) rotate(3deg)', offset: .82 }, { transform: 'none' }], { duration: 1000, easing: 'ease-out' });
      setTimeout(function () { for (var i = 0; i < (big ? 5 : 4); i++) fly(r.left + r.width / 2, r.top + 5, i, big); }, 130); return 1500; },
    home: function (a) {
      a.querySelector('.tb-roof').animate([{ transform: 'none' }, { transform: 'translateY(-4px)', offset: .35 }, { transform: 'translateY(1px)', offset: .7 }, { transform: 'none' }], { duration: 520, easing: 'ease-out' });
      a.querySelector('.tb-door').animate([{ opacity: 0, transform: 'scaleY(.1)' }, { opacity: 1, transform: 'none', offset: .35 }, { opacity: 1, transform: 'none', offset: .75 }, { opacity: 0, transform: 'none' }], { duration: 1100, easing: 'ease-out' }); return 1100; },
    blog: function (a) {
      all('.tb-line', a).forEach(function (l, i) { l.animate([{ strokeDasharray: '1 1', strokeDashoffset: 1 }, { strokeDasharray: '1 1', strokeDashoffset: 0 }], { duration: 260, delay: i * 190, easing: 'ease-in-out', fill: 'backwards' }); }); return 700; },
    cart: function (a) {
      a.querySelector('.tb-cart').animate([{ transform: 'none' }, { transform: 'translateX(-3px) rotate(-7deg)', offset: .2 }, { transform: 'translateX(5px) rotate(3deg)', offset: .55 }, { transform: 'translateX(-1px)', offset: .8 }, { transform: 'none' }], { duration: 640, easing: 'ease-in-out' }); return 640; },
    news: function (a) {
      a.querySelector('.m-n60').animate([{ transform: 'none' }, { transform: 'scale(.9)', offset: .25 }, { transform: 'scale(1.08)', offset: .6 }, { transform: 'none' }], { duration: 420, easing: 'ease-out' });
      a.querySelector('.m-hot').animate([{ transform: 'none' }, { transform: 'scale(1.2,1.5)', transformOrigin: '50% 100%', offset: .4 }, { transform: 'none' }], { duration: 700, easing: 'ease-out' }); return 700; }
  };
  function play(a, big) { var k = a.getAttribute('data-tb'); if (calm.matches || busy[k] || !PLAY[k]) return; var ms = PLAY[k](a, big); if (ms) { busy[k] = 1; setTimeout(function () { busy[k] = 0; }, ms); } }
  all('[data-tb]').forEach(function (a) { a.addEventListener('pointerdown', function () { play(a, true); }, { passive: true }); a.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') play(a, true); }); });
  // Learn on its own: a first throw soon after the page is there, then one every nine seconds while nobody is scrolling
  var learn = bar.querySelector('[data-tb="learn"]'), moved = 0; addEventListener('scroll', function () { moved = Date.now(); }, { passive: true });
  function idle(wait) { setTimeout(function () { var ok = !D.hidden && getComputedStyle(bar).display !== 'none' && Date.now() - moved > 700 && !D.querySelector('dialog[open]'); if (ok && learn) play(learn); idle(ok ? 9000 : 1500); }, wait); }
  if (learn) idle(1600);
  W.NMX_TABBAR = { play: play };
})();
