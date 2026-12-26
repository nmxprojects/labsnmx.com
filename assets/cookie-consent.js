/* NMX Labs · cookie consent (v1, 2 December 2026)
   One small file, no dependencies. It shows the banner, remembers the answer in this browser,
   and — the part that matters — actually switches Google Analytics, Google ads and the Meta
   Pixel on or off through Google Consent Mode and the Pixel's own consent call.
   A short snippet in each page's <head> sets everything to "denied" before those scripts load,
   so nothing is stored until someone says yes.
   v131 (25 Dec 2026): it covered a third of a phone's screen on the first visit, over the opening of every story. The same facts now take
   three lines, and "Accept all" and "Only what's needed" are the same size, side by side.
   Reopen the choices from anywhere with a link to #cookie-settings, any element carrying
   data-cookie-settings, or window.nmxCookieSettings(). */
(function () {
  'use strict';
  var KEY = 'nmx-consent', V = 1, box = null;

  function read() {
    try { var c = JSON.parse(localStorage.getItem(KEY) || 'null'); return c && c.v === V ? c : null; }
    catch (e) { return null; }
  }
  function write(c) { try { localStorage.setItem(KEY, JSON.stringify(c)); } catch (e) {} }

  // Do Not Track / Global Privacy Control: a browser-level "no" we take at its word.
  function signalled() {
    try {
      if (navigator.globalPrivacyControl === true) return true;
      var d = navigator.doNotTrack || window.doNotTrack || navigator.msDoNotTrack;
      return d === '1' || d === 'yes';
    } catch (e) { return false; }
  }

  function apply(c) {
    window.NMX_CONSENT = c;
    var a = c.analytics ? 'granted' : 'denied', d = c.ads ? 'granted' : 'denied';
    try {
      if (typeof window.gtag === 'function') {
        window.gtag('consent', 'update', {
          ad_storage: d, ad_user_data: d, ad_personalization: d,
          analytics_storage: a, functionality_storage: 'granted', security_storage: 'granted'
        });
      }
    } catch (e) {}
    try {
      if (typeof window.fbq === 'function') {
        window.fbq('consent', c.ads ? 'grant' : 'revoke');
        if (c.ads && !window.__nmxPixelCounted) { window.__nmxPixelCounted = true; window.fbq('track', 'PageView'); }
      }
    } catch (e) {}
    try { document.documentElement.setAttribute('data-consent', (c.analytics ? 'a' : '') + (c.ads ? 'd' : '') || 'none'); } catch (e) {}
    try { window.dispatchEvent(new CustomEvent('nmx:consent', { detail: c })); } catch (e) {}
  }

  function save(analytics, ads) {
    var c = { v: V, analytics: !!analytics, ads: !!ads, at: new Date().toISOString() };
    write(c); apply(c); close();
  }

  function close() { if (box) { box.remove(); box = null; } document.removeEventListener('keydown', onKey, true); }
  function onKey(e) { if (e.key === 'Escape' && box) { save(false, false); } }

  function css() {
    if (document.getElementById('nmx-cc-css')) return;
    var s = document.createElement('style');
    s.id = 'nmx-cc-css';
    s.textContent = [
      '.nmx-cc{position:fixed;left:0;right:0;bottom:0;z-index:2147483000;display:flex;justify-content:center;padding:14px;pointer-events:none;font-family:Inter,system-ui,-apple-system,"Segoe UI",sans-serif}',
      '.nmx-cc__in{pointer-events:auto;width:min(680px,100%);background:#fffdf8;color:#1d1c19;border:1px solid #e3ded1;border-radius:16px;box-shadow:0 18px 44px rgba(28,26,20,.22);padding:18px 20px;animation:nmx-cc-up .28s ease both}',
      '@keyframes nmx-cc-up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}',
      '@media (prefers-reduced-motion:reduce){.nmx-cc__in{animation:none}}',
      '.nmx-cc h2{margin:0 0 6px;font-size:16px;line-height:1.3;font-weight:700}',
      '.nmx-cc p{margin:0 0 12px;font-size:13.5px;line-height:1.55;color:#4a473f}',
      '.nmx-cc a{color:inherit}',
      '.nmx-cc__row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}',
      '.nmx-cc button{font:inherit;font-size:13.5px;font-weight:600;border-radius:999px;padding:9px 16px;cursor:pointer;border:1px solid #d8d2c4;background:#fff;color:#1d1c19}',
      '.nmx-cc button:hover{border-color:#b9b2a1}',
      '.nmx-cc button.nmx-cc__go{background:#ec5b2b;border-color:#ec5b2b;color:#fff}',
      '.nmx-cc button.nmx-cc__go:hover{background:#d84d1f;border-color:#d84d1f}',
      '.nmx-cc button.nmx-cc__link{border:0;background:none;padding:9px 4px;text-decoration:underline;font-weight:500;color:#4a473f}',
      '.nmx-cc__opts{margin:4px 0 12px;border-top:1px solid #ece7db;padding-top:10px}',
      '.nmx-cc__opt{display:flex;gap:10px;align-items:flex-start;padding:8px 0;font-size:13px;line-height:1.5}',
      '.nmx-cc__opt input{margin-top:3px;width:16px;height:16px;flex:none;accent-color:#ec5b2b}',
      '.nmx-cc__opt b{display:block;font-size:13.5px}',
      '.nmx-cc__opt span{color:#4a473f}',
      '.nmx-cc__opt--fixed{opacity:.7}',
      'html[data-theme="dark"] .nmx-cc__in{background:#1f1e1b;color:#f3f1ea;border-color:#3a382f;box-shadow:0 18px 44px rgba(0,0,0,.5)}',
      'html[data-theme="dark"] .nmx-cc p,html[data-theme="dark"] .nmx-cc__opt span{color:#bdb9ad}',
      'html[data-theme="dark"] .nmx-cc button{background:#2a2924;color:#f3f1ea;border-color:#45433a}',
      'html[data-theme="dark"] .nmx-cc button.nmx-cc__link{background:none;border:0;color:#bdb9ad}',
      'html[data-theme="dark"] .nmx-cc__opts{border-top-color:#3a382f}',
      '.nmx-cc--ask .nmx-cc__in{width:min(560px,100%);padding:14px 16px}.nmx-cc--ask p{margin-bottom:10px;line-height:1.45}',
      '.nmx-cc--ask .nmx-cc__row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) auto;gap:8px}.nmx-cc--ask .nmx-cc__row button{padding:10px 4px;min-height:40px;white-space:nowrap}.nmx-cc--ask .nmx-cc__row button.nmx-cc__link{padding:10px 6px}',
      '@media (max-width:520px){.nmx-cc{padding:8px}.nmx-cc__in{padding:16px}.nmx-cc__row button{flex:1 1 auto}.nmx-cc--ask .nmx-cc__in{padding:12px 14px}.nmx-cc--ask p{font-size:13px}.nmx-cc--ask .nmx-cc__row button{font-size:13px}}'
    ].join('');
    (document.head || document.documentElement).appendChild(s);
  }

  function show(existing) {
    close(); css();
    var c = existing || read() || { analytics: false, ads: false };
    box = document.createElement('div');
    box.className = existing ? 'nmx-cc' : 'nmx-cc nmx-cc--ask';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-live', 'polite');
    box.setAttribute('aria-label', 'Cookies');
    box.innerHTML =
      '<div class="nmx-cc__in">' +
        (existing ? '<h2>Your cookie choices</h2>' : '') +
        (existing
          ? '<p>We need a few cookies to run the site. We would also like to measure which posts people read, and to show ads that pay for the writing. Those two are yours to decide, and you can change your mind any time from the footer. <a href="/privacy-policy.html#cookies">Our privacy policy</a> has the detail.</p>'
          : '<p>The site needs a few cookies. May we also use some to see which posts get read, and for the ads that pay for the writing? You can change this any time from the footer. <a href="/privacy-policy.html#cookies">Privacy policy</a></p>') +
        '<div class="nmx-cc__opts" hidden>' +
          '<label class="nmx-cc__opt nmx-cc__opt--fixed"><input type="checkbox" checked disabled><span><b>Needed to run the site</b>Your theme, your region, saved posts and anything you asked us to remember. Always on.</span></label>' +
          '<label class="nmx-cc__opt"><input type="checkbox" data-k="analytics"' + (c.analytics ? ' checked' : '') + '><span><b>Measuring what gets read</b>Google Analytics, so we know which posts are worth writing more of.</span></label>' +
          '<label class="nmx-cc__opt"><input type="checkbox" data-k="ads"' + (c.ads ? ' checked' : '') + '><span><b>Advertising</b>Google AdSense and the Meta Pixel. Off means you still see ads, just less relevant ones.</span></label>' +
        '</div>' +
        '<div class="nmx-cc__row">' +
          '<button type="button" class="nmx-cc__go" data-a="all">Accept all</button>' +
          '<button type="button" data-a="none">Only what’s needed</button>' +
          '<button type="button" class="nmx-cc__link" data-a="choose">Choose</button>' +
          '<button type="button" class="nmx-cc__go" data-a="save" hidden>Save my choices</button>' +
        '</div>' +
      '</div>';
    document.body.appendChild(box);
    var opts = box.querySelector('.nmx-cc__opts');
    box.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-a]'); if (!b) return;
      var a = b.getAttribute('data-a');
      if (a === 'all') return save(true, true);
      if (a === 'none') return save(false, false);
      if (a === 'choose') {
        opts.hidden = false; box.classList.remove('nmx-cc--ask');
        box.querySelector('[data-a="choose"]').hidden = true;
        box.querySelector('[data-a="all"]').classList.remove('nmx-cc__go');
        box.querySelector('[data-a="save"]').hidden = false;
        return;
      }
      if (a === 'save') {
        var g = function (k) { var i = box.querySelector('[data-k="' + k + '"]'); return !!(i && i.checked); };
        return save(g('analytics'), g('ads'));
      }
    });
    if (existing) { opts.hidden = false; box.querySelector('[data-a="choose"]').hidden = true; box.querySelector('[data-a="save"]').hidden = false; box.querySelector('[data-a="all"]').classList.remove('nmx-cc__go'); }
    document.addEventListener('keydown', onKey, true);
  }

  function start() {
    var c = read();
    if (c) { if (c.ads && window.NMX_CONSENT && window.NMX_CONSENT.ads) window.__nmxPixelCounted = true; apply(c); }      // v139: the page itself has counted this visit already
    else if (signalled()) { save(false, false); }      // the browser already said no; we don't ask again
    else { show(null); }

    document.addEventListener('click', function (e) {
      var t = e.target.closest('[data-cookie-settings],a[href$="#cookie-settings"]');
      if (!t) return;
      e.preventDefault(); show(read() || { analytics: false, ads: false });
    });
    if (location.hash === '#cookie-settings') show(read() || { analytics: false, ads: false });
  }

  window.nmxCookieSettings = function () { show(read() || { analytics: false, ads: false }); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
