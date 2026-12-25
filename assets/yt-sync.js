/* Our videos, in step with YouTube (v130, 24 Dec 2026). The page itself is rebuilt a few minutes after something changes on the channel;
   this closes the gap: it asks our own backend what was taken down or renamed since, and the video blocks (yt-home.js, yt.js) follow at
   once. Nothing is asked of YouTube from the visitor's browser. If the backend doesn't answer, the page stays as it was built.
   v132 (25 Dec 2026): it also counts what gets watched here, for the dashboard: which video, on which page, for how long and how far. That
   goes into our own visit log and nowhere else, and only once somebody presses play. */
(function () {
  'use strict';
  window.NMX_VIEW = window.NMX_VIEW || function (place) {
    var cur = null, told = {};
    function ev(t, d, n) { if (window.nmxEvent) { try { window.nmxEvent(t, d); } catch (e) {} } else if ((n || 0) < 6) setTimeout(function () { ev(t, d, (n || 0) + 1); }, 1200); }
    function add() { if (!cur || !cur.t) return; var n = performance.now(); cur.sec += Math.min(2, (n - cur.t) / 1000); cur.t = n; }
    function send() { if (!cur) return; add(); var s = Math.round(cur.sec); if (s < 1) return; cur.sec = 0; ev('video_time', cur.id + '|' + place + '|' + s + '|' + Math.round(cur.far * 100)); }
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') send(); }); window.addEventListener('pagehide', send);
    return {
      start: function (id, how) { if (cur && cur.id !== id) { send(); cur = null; } if (!cur) cur = { id: id, sec: 0, far: 0, t: 0 }; else add(); cur.t = performance.now(); if (!told[id]) { told[id] = 1; ev('video_play', id + '|' + place + '|' + (how || 'tap')); } },
      tick: function (at, all) { if (!cur) return; add(); if (all > 0) cur.far = Math.max(cur.far, Math.min(1, at / all)); },
      hold: function () { add(); if (cur) cur.t = 0; },                    // waiting for the picture isn't watching
      rest: function () { send(); if (cur) cur.t = 0; },
      out: function (id) { ev('video_out', id + '|' + place); },
      seen: function (el) { if (!el || !window.IntersectionObserver) return; var t = 0, o = new IntersectionObserver(function (e) { clearTimeout(t); if (e[0].isIntersecting) t = setTimeout(function () { o.disconnect(); ev('video_seen', place); }, 1000); }, { threshold: 0.5 }); o.observe(el); }
    };
  };
  var D = document, U = (window.NMX_CFG || {}).BACKEND_URL, KEY = 'nmx-yt-sync', last = 0;
  if (!U || !/^https:/.test(U) || !window.fetch || !D.querySelector('a[data-yt]')) return;
  function tell(j) { try { window.dispatchEvent(new CustomEvent('nmx-yt', { detail: j })); } catch (e) {} }
  function kept() { try { var j = JSON.parse(sessionStorage.getItem(KEY)); return j && Date.now() - j.got < 6e5 ? j : null; } catch (e) { return null; } }
  function ask() {
    if (D.hidden || Date.now() - last < 12e4) return; last = Date.now();
    fetch(U + '?action=yt', { credentials: 'omit' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
      if (!j || !j.ok || !Array.isArray(j.gone)) return; j = { gone: j.gone, titles: j.titles || {}, got: Date.now() };
      try { sessionStorage.setItem(KEY, JSON.stringify(j)); } catch (e) {} if (j.gone.length || Object.keys(j.titles).length) tell(j);
    }).catch(function () {});
  }
  function begin() { var k = kept(); if (k) tell(k); (window.requestIdleCallback || function (f) { setTimeout(f, 900); })(ask, { timeout: 3000 }); }
  if (D.readyState === 'complete') begin(); else window.addEventListener('load', begin);
  D.addEventListener('visibilitychange', ask);
})();
