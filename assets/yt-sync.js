/* Our videos, in step with YouTube (v130, 24 Dec 2026). The page itself is rebuilt a few minutes after something changes on the channel;
   this closes the gap: it asks our own backend what was taken down or renamed since, and the video blocks (yt-home.js, yt.js) follow at
   once. Nothing is asked of YouTube from the visitor's browser. If the backend doesn't answer, the page stays as it was built. */
(function () {
  'use strict';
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
