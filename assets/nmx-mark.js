/* NMX Labs: our logo on our own pictures (v82, 14 Dec 2026). Loaded by nmx.js on every page except AMP.
   Any picture credited to NMX Labs ("Illustration by NMX Labs", "original artwork by NMX Labs", "Image: NMX Labs")
   gets the nmx labs logo in its top-left corner, 15% of the picture's width. How a picture's credit is found:
   - its own caption (figcaption, including the hidden one on a post's cover), or
   - the *N mark in its caption, read from the post's "Image credits" list (li#credit-N), or
   - on a news card, the "Image: …" credit under the picture.
   The logo is navy on light corners and white on dark ones, decided from the picture itself. Nothing is written into
   the picture file, so a credit changed in the Creator changes the logo with it.
   v141 (27 Dec 2026): the logo never lies on words. A picture that already carries our name gets no second one; where a title
   stands in the corner, the logo gets a strip of its own above the picture, in the picture's own colour. */
(function () {
  'use strict';
  var doc = document;
  if (window.NMX_MARK_LOADED || /\/amp\/?$|^\/(dashboard|tools)\b/.test(location.pathname)) return;
  window.NMX_MARK_LOADED = true;
  var OURS = /\bNMX\s*Labs\b/i, NOT_OURS = /\b(screenshot|courtesy|via|photo(graph)? by (?!NMX))\b/i;
  var CSS = '.nmxm{position:relative;display:block}.nmxm>img:not(.nmxm-logo){display:block;width:100%;height:auto}' +
    'img.nmxm-logo{position:absolute!important;left:3%!important;top:3.2%!important;width:15%!important;height:auto!important;max-width:none!important;max-height:none!important;' +
    'aspect-ratio:auto!important;object-fit:contain!important;background:none!important;border:0!important;box-shadow:none!important;padding:0!important;' +
    'pointer-events:none;z-index:2;margin:0!important;border-radius:0!important;opacity:.96;transform:none!important;filter:none!important}' +
    '.nmxm--strip{padding-top:7.2%;border-radius:var(--nmxr,0);overflow:hidden}.nmxm--strip>img:not(.nmxm-logo){border-radius:0!important}.nmxm--strip>img.nmxm-logo{top:0!important;margin-top:3%!important}';
  // pictures made with our name already in the corner
  var NAMED = /\/(instagram-for-tv-india-reels-living-room-brands-[12]|google-november-2026-core-update-calm-guide|blogging-is-dead-why-are-you-reading-this|john-lewis-christmas-ad-2026-backlash-vs-effectiveness|rebrand-for-ai-agents-docker-futurebrand|cadbury-not-just-a-cadbury-ad-ai-personalisation|campa-cola-comeback-price-war|custom-brand-typefaces-india|swiggy-zomato-push-notification-copy-war|generative-video-d2c-ads-veo-firefly|latest-adobe-ai-updates-november-2026)(-640)?\.(webp|jpg|png)/;
  // what the logo would lie on: { busy: how much of it is lines and letters (0 to 1), plain: is the picture's top edge one colour, rgb: that colour }
  function under(img, low) {
    try {
      var W = 480, H = Math.round(W * img.naturalHeight / img.naturalWidth), c = doc.createElement('canvas'); c.width = W; c.height = Math.min(H, 90); var g = c.getContext('2d', { willReadFrequently: true });
      g.drawImage(img, 0, 0, W, H); var y0 = Math.max(0, Math.round(H * .032 - 6)), h = Math.min(c.height - y0, low ? 34 : 25), x0 = 7, w = 87, d = g.getImageData(x0, y0, w, h).data, n = 0, all = 0;
      var L = function (x, y) { var i = (y * w + x) * 4; return .2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2]; };
      for (var y = 0; y < h - 1; y++) for (var x = 0; x < w - 1; x++) { all++; var a = L(x, y); if (Math.abs(a - L(x + 1, y)) + Math.abs(a - L(x, y + 1)) > 34) n++; }
      var e = g.getImageData(0, 0, W, 3).data, s = [0, 0, 0], k = e.length / 4, lo = 255, hi = 0;
      for (var i = 0; i < e.length; i += 4) { s[0] += e[i]; s[1] += e[i + 1]; s[2] += e[i + 2]; lo = Math.min(lo, e[i + 1]); hi = Math.max(hi, e[i + 1]); }
      return { busy: n / all, plain: hi - lo < 26, rgb: s.map(function (v) { return Math.round(v / k); }).join(',') };
    } catch (x) { return { busy: 0 }; }
  }
  function credText(fig) {
    var cap = fig.querySelector('figcaption'), t = cap ? cap.textContent : '';
    var sup = fig.querySelector('a[href^="#credit-"]');
    if (sup) { var li = doc.getElementById(sup.getAttribute('href').slice(1)); if (li) t += ' ' + li.textContent; }
    if (!sup && /image credit \*(\d+)/i.test(t)) { var li2 = doc.getElementById('credit-' + RegExp.$1); if (li2) t += ' ' + li2.textContent; }
    return t;
  }
  function ours(t) { return OURS.test(t) && !(NOT_OURS.test(t) && !/by NMX\s*Labs|artwork by NMX/i.test(t)); }
  function dark(img) {                                       // how dark is the corner the logo sits on?
    try {
      var c = doc.createElement('canvas'), w = 60, h = 24; c.width = w; c.height = h;
      var g = c.getContext('2d'); g.drawImage(img, 0, 0, img.naturalWidth * 0.22, img.naturalHeight * 0.12, 0, 0, w, h);
      var d = g.getImageData(0, 0, w, h).data, s = 0;
      for (var i = 0; i < d.length; i += 4) s += 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2];
      return s / (d.length / 4) < 128;
    } catch (e) { return false; }
  }
  function mark(img) {
    if (img.closest('.nmxm') || img.classList.contains('nmxm-logo') || img.naturalWidth && img.naturalWidth < 240 || NAMED.test(img.getAttribute('src') || '')) return;
    var wrap = doc.createElement('span'); wrap.className = 'nmxm';
    img.parentNode.insertBefore(wrap, img); wrap.appendChild(img);
    var logo = doc.createElement('img'); logo.className = 'nmxm-logo'; logo.alt = ''; logo.setAttribute('aria-hidden', 'true'); logo.decoding = 'async';
    var set = function () {
      var info = !!img.closest('.infographic'), u = under(img, info); logo.src = dark(img) ? '/assets/nmx-logo-white.png' : '/assets/nmx-logo.png';
      if (u.plain && u.busy > (info ? .02 : .15)) { wrap.style.setProperty('--nmxr', getComputedStyle(img).borderTopLeftRadius); wrap.style.background = 'rgb(' + u.rgb + ')'; wrap.classList.add('nmxm--strip'); }
      logo.style.visibility = '';
    };
    logo.style.visibility = 'hidden';                          // it appears once its place is known
    if (img.complete && img.naturalWidth) set(); else img.addEventListener('load', set, { once: true });
    wrap.appendChild(logo);
  }
  function run() {
    var figs = [].slice.call(doc.querySelectorAll('figure'));
    if (!figs.length) return;
    var st = doc.createElement('style'); st.textContent = CSS; doc.head.appendChild(st);
    figs.forEach(function (f) {
      var img = f.querySelector('img'); if (!img || f.querySelector('.sx, iframe')) return;
      if (ours(credText(f))) mark(img);
    });
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', run); else run();
  window.NMX_MARK = { run: run };
})();
