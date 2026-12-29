/* NMX Labs, v143, v145, v148, v149: /learn/premium-pass/. Two ways to the Premium pass: sharing the Workshop pass (assets/pass-share.js), or five finished lessons. */
(function () {
  'use strict';
  var D = document, N = window.NMXPass, $ = function (s) { return D.querySelector(s); }, desk = $('[data-pp-desk]'), have = $('[data-pp-have]'), msg = $('[data-pp-msg]'), asked = 0, busy = false;
  if (!N || !desk) return;
  function ev(t, d) { try { if (window.nmxEvent) window.nmxEvent(t, d || ''); } catch (e) {} }
  function open_() { have.hidden = false; desk.hidden = true; }
  function draw(r) {
    if (r.premium) { if (!N.premium()) { N.set('q', 1); N.show(); ev('premium_open', 'pass'); } return open_(); }
    if (N.premium()) N.set('q', 0); have.hidden = true; desk.hidden = false; msg.textContent = '';
    if (r.done === undefined) { r.done = N.count(); r.need = 5; }                    // a backend from before v56 doesn't count them yet
    N.set('d', Math.max(r.done, N.get().d || 0)); var n = Math.min(r.done, r.need), left = r.need - n; D.querySelectorAll('[data-pp-marks] i').forEach(function (i, k) { i.className = k < n ? 'on' : ''; });
    $('[data-pp-count]').textContent = n + ' of ' + r.need; $('[data-pp-left]').textContent = !n ? 'Your first lesson takes about three minutes.' : left > 1 ? left + ' more, and your pass turns blue.' : left === 1 ? 'One more, and your pass turns blue.' : 'That’s all of them. The studio is turning your pass; please come back in a minute.';
    next();
if (r.code) N.set('c', r.code); var o = r.opened || {}, S = $('[data-pp-sh]'), on = /Instagram|LinkedIn/.test(r.shared || ''), nets = [], total = (o.LinkedIn || 0) + (o.Instagram || 0) + (o.Elsewhere || 0); ['Instagram', 'LinkedIn'].forEach(function (k) { if ((r.shared || '').indexOf(k) >= 0) nets.push(k); });
    S.hidden = !(on || total || r.work === 'waiting'); S.textContent = r.work === 'waiting' ? 'We have the link to your post. Premium opens as soon as somebody comes through your link, or when we’ve looked at the post.' : (on ? 'You’ve chosen ' + nets.join(' and ') + '. ' : '') + (total ? 'Your link has been opened ' + (total === 1 ? 'once' : total + ' times') + ', but not from Instagram or LinkedIn yet.' : 'Nobody has come through your link yet.');
    var q = $('[data-pp-note]'); q.hidden = r.work !== 'again'; q.textContent = r.work === 'again' ? 'We looked for your post. ' + (r.note || 'We couldn’t see it.') + ' You can send the link again.' : '';
  }
  function ask() {
    if (!N.has() || busy) return; busy = true; if (!asked++) { if (N.premium() && N.get().q === undefined) open_(); else { desk.hidden = false; msg.textContent = 'One moment…'; } }
    N.api({ action: 'learn_me', pass: N.get().t, ig: '1' }).then(function (r) { busy = false; if (r.ok) return draw(r); if (r.error === 'Unknown action') { if (N.premium()) return open_(); msg.textContent = 'The desk for the Premium pass opens shortly. Your lessons are open already.'; return; } if (r.error === 'pass') { msg.textContent = 'This pass doesn’t work any more. Please reload the page and type your email address again.'; try { localStorage.removeItem('nmx-studio-pass'); } catch (e) {} return; } msg.textContent = 'The studio didn’t answer. Please try again in a minute.'; },
      function () { busy = false; if (have.hidden) msg.textContent = 'We couldn’t reach the studio. Check your connection and reload the page.'; });
  }
  addEventListener('nmx-pass', function (e) { var t = (e.detail || {}).type; if ((t === 'open' || t === 'lessons') && !asked) ask(); });
  D.addEventListener('visibilitychange', function () { if (!D.hidden && !desk.hidden) ask(); });

  /* three lessons they haven't finished yet */
  function next() { var d = {}; try { d = (JSON.parse(localStorage.getItem('nmx-prem-done')) || {}).path || {}; } catch (e) {} var k = 0; D.querySelectorAll('[data-pp-next] li').forEach(function (li) { var on = !d[li.getAttribute('data-slug')] && k < 4; if (on) k++; li.hidden = !on; }); }

  function start() { if (N.has()) ask(); }                       // the backend's address comes from nmx.js, which loads after this file
  if (window.NMX_CFG || D.readyState === 'complete') start(); else D.addEventListener('DOMContentLoaded', start);
})();
