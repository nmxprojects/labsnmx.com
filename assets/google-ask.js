/* v168 (2 Jan 2027): one small box with Google's own logo where a piece ends. When NMX Labs has a page on Google that people can rate, it asks for a rating
   (the link stands in /assets/google.json, which the site build writes from what was saved in the Creator). Until then it asks people to add us to their
   favourites on Google. It asks for an honest word, never for a number of stars, and gives nothing in return. Closed or used, it stays away. v169: with a mouse the code to scan stands beside it, for people who have
   their Google account on the phone. */
(function () {
  'use strict';
  var D = document, W = window, KEY = 'nmx-google', path = location.pathname; if (W.NMX_GASK || /\/amp\//.test(path)) return; W.NMX_GASK = 1;
  function q(s, c) { return (c || D).querySelector(s); }
  function rd() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
  function wr(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} }
  function ev(t) { try { if (W.nmxEvent) W.nmxEvent(t, path); } catch (e) {} }
  var learn = /^\/learn\//.test(path), LOGO = 'https://www.gstatic.com/images/branding/product/2x/googleg_48dp.png', FAV = 'https://www.google.com/preferences/favorites?q=labsnmx.com';
  var RATE = [['Our mums gave us five stars.', 'Google says that doesn’t count. Would you tell it what you really think?'], ['You made it to the end.', 'Google won’t take our word for it. Would you tell it how we did?'], ['We check our reviews more often than our kerning.', 'Give us something to read on Google. Good or bad, we’ll take it.']],
    RATEL = [['You learned something. We’d like to, too.', 'Tell Google how the lesson was. We read every word.'], RATE[0]],
    ADD = [['Google knows everyone. Introduce us.', 'Add NMX Labs to your favourites, and our stories can turn up more often when you search.'], ['We’re on page one. Of our own website.', 'For Google we could use a hand: add us to your favourites there.']];
  function good(u) { try { var x = new URL(u); return x.protocol === 'https:' && /^(g\.page|g\.co|share\.google|maps\.app\.goo\.gl|(www\.|search\.|maps\.)?google\.(com|co\.in))$/.test(x.hostname); } catch (e) { return false; } }
  function spot() {                                                          // after the heart and the ways to share; in a lesson after the last step
    var a = q('article .af'); if (a) return [a.parentNode, a.nextSibling]; var l = learn && (q('.sl-in [aria-labelledby="h-rest"]') || q('.sl-in [aria-labelledby="h-w"]')); return l ? [l.parentNode, l] : null;
  }
  function put(link, qr) {
    var S = rd(); if (link && S.rate && Date.now() - S.rate > 10 * 864e5) link = '';                     // rated already: later on, the favourites
    var k = link ? 'rate' : 'add', p = spot(); if (!p || S[k] || Date.now() - (S.no || 0) < 45 * 864e5) return;
    var scan = link && qr && W.matchMedia && matchMedia('(hover:hover) and (pointer:fine) and (min-width:760px)').matches;          // nobody can scan the screen they hold
    var L = link ? (learn ? RATEL : RATE) : ADD, t = L[(S.n || 0) % L.length], b = D.createElement('aside'); S.n = (S.n || 0) + 1; wr(S);
    b.className = 'gask'; b.setAttribute('aria-label', link ? 'Rate NMX Labs on Google' : 'Add NMX Labs on Google');
    b.innerHTML = '<span class="gask-g"><img src="' + LOGO + '" alt="Google" width="48" height="48" loading="lazy" decoding="async"></span><div class="gask-t"><b>' + t[0] + '</b><span>' + t[1] + '</span></div><a class="gask-b" target="_blank" rel="noopener">' + (link ? 'Rate us on Google' : 'Add us on Google') + '</a><button type="button" class="gask-x" aria-label="Close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg></button>' +
      (scan ? '<span class="gask-q"><img src="' + qr + '" alt="Code to scan: rate NMX Labs on Google" width="112" height="112" loading="lazy" decoding="async"><small>Or scan it</small></span>' : ''); if (scan) b.classList.add('has-q');
    var a = q('a', b), i = q('img', b); a.href = link || FAV; i.onerror = function () { i.parentNode.remove(); b.classList.add('no-g'); }; p[0].insertBefore(b, p[1]);
    a.addEventListener('click', function () { var s = rd(); s[k] = Date.now(); wr(s); ev(link ? 'google_rate' : 'google_add'); setTimeout(function () { q('.gask-t', b).innerHTML = '<b>Thank you.</b><span>' + (link ? 'We’ll read it with one eye closed.' : 'See you on Google.') + '</span>'; a.remove(); var z = q('.gask-q', b); if (z) { z.remove(); b.classList.remove('has-q'); } }, 700); });
    q('button', b).addEventListener('click', function () { var s = rd(); s.no = Date.now(); wr(s); ev('google_no'); b.remove(); });
    if ('IntersectionObserver' in W) new IntersectionObserver(function (e, o) { if (e[0].isIntersecting) { o.disconnect(); ev('google_seen'); } }, { threshold: .6 }).observe(b);
  }
  var css = D.createElement('style');
  css.textContent = '.gask{position:relative;display:grid;grid-template-columns:64px minmax(0,1fr) auto;gap:6px 20px;align-items:center;margin:28px 0 36px;padding:20px 60px 20px 20px;border-radius:26px;background:var(--surface,#fff);color:var(--ink,#111110);box-shadow:inset 0 0 0 1px var(--line,rgba(17,17,16,.16))}.gask.no-g{grid-template-columns:minmax(0,1fr) auto;padding-left:26px}.gask-g{width:64px;height:64px;border-radius:50%;background:#fff;display:grid;place-items:center;box-shadow:0 0 0 1px rgba(17,17,16,.12)}.gask .gask-g img{display:block;width:36px;height:36px;margin:0;border-radius:0;border:0;box-shadow:none}' +
    '.gask-t b{display:block;font-family:var(--font-display,inherit);font-weight:400;font-size:25px;line-height:1.12;letter-spacing:-.015em;text-wrap:balance}.gask-t span{display:block;margin-top:5px;font-size:15.5px;line-height:1.45;color:var(--muted,#5d5b55);max-width:52ch}.gask a.gask-b{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:99px;background:var(--ink,#111110);color:var(--bg,#fff);font-weight:600;font-size:15.5px;text-decoration:none;white-space:nowrap}.gask a.gask-b:hover{opacity:.86}.gask :focus-visible{outline:3px solid var(--ink,#111110);outline-offset:3px}' +
    '.gask-x{position:absolute;top:8px;right:8px;width:44px;height:44px;border:0;background:none;color:var(--muted,#5d5b55);cursor:pointer;display:grid;place-items:center;padding:0}.gask-x svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round}.shp .gask{max-width:1052px;margin:56px auto}' +
    '.gask.has-q{grid-template-columns:64px minmax(0,1fr) 128px;gap:14px 20px;padding:22px 56px 22px 20px}.gask.has-q .gask-g{grid-row:1/3;align-self:start}.gask.has-q .gask-t{align-self:end}.gask.has-q a.gask-b{grid-column:2;grid-row:2;justify-self:start;align-self:start}.gask.has-q.no-g{grid-template-columns:minmax(0,1fr) 128px;padding-left:26px}.gask.has-q.no-g a.gask-b{grid-column:1}.gask-q{grid-column:-2;grid-row:1/3;display:grid;justify-items:center;gap:6px}.gask .gask-q img{display:block;width:120px;height:120px;margin:0;border-radius:14px;background:#fff;border:0;box-shadow:0 0 0 1px rgba(17,17,16,.12)}.gask-q small{font-size:13.5px;color:var(--muted,#5d5b55)}' +
    '@media (max-width:640px){.gask,.gask.no-g{grid-template-columns:52px minmax(0,1fr);padding:20px 18px 20px;gap:14px 16px;align-items:start}.gask.no-g{grid-template-columns:minmax(0,1fr)}.gask-g{width:52px;height:52px}.gask .gask-g img{width:30px;height:30px}.gask-t{padding-right:26px}.gask-t b{font-size:22px}.gask a.gask-b{grid-column:1/-1;justify-content:center}}@media print{.gask{display:none}}';
  function go(x) { var n = 0; (function wait() { if (spot()) { D.head.appendChild(css); return put(x[0], x[1]); } if (n++ < 40) setTimeout(wait, 400); })(); }
  function start() { fetch('/assets/google.json?d=' + new Date().toISOString().slice(0, 13)).then(function (r) { return r.ok ? r.json() : {}; }).then(function (j) { return j && good(j.review) ? [j.review, /^\/assets\/[\w-]+\.svg$/.test(j.qr || '') ? j.qr : ''] : ['', '']; }, function () { return ['', '']; }).then(go); }
  if (D.readyState === 'complete') start(); else addEventListener('load', start);
})();
