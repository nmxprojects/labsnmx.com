/* NMX Labs · social posts in articles (v20, 29 Nov 2026). Written by Content Blog Creator v21; the same file every time.
   Each <figure class="sx"> in a post holds a plain link card to the original Instagram, X, LinkedIn or YouTube post, so the
   page is complete without this script. When a card comes near the screen, this loads that platform's own embed script
   (Instagram's embed.js or X's widgets.js) once, and the live post replaces the card. LinkedIn and YouTube are ordinary
   lazy iframes. If a platform's script is blocked, the link card simply stays. No cookies or keys of ours are involved.
   v159 (30 Dec 2026): a video on the tablet (.dv[data-yt]) is one still and a link; YouTube's own player takes its place when it is pressed.
   v170: assets/watch.js does that now, for every link to a video; this stays for pages without it. */
(function () {
  'use strict';
  if (window.NMX_SX_LOADED) return; window.NMX_SX_LOADED = true;
  var doc = document;
  // site.css from v20 carries these styles; an older site.css gets them from here.
  if (!getComputedStyle(doc.documentElement).getPropertyValue('--sx-v')) {
    var st = doc.createElement('style'); st.id = 'sx-css'; st.textContent = ":root{--sx-v:20}\n.prose .sx{margin:2.2em auto;max-width:560px}\n.sx-embed{display:flex;justify-content:center;align-items:flex-start}\n.sx-embed>*{width:100%;max-width:540px}\n.sx .instagram-media,.sx .twitter-tweet,.sx iframe.instagram-media{margin:0 auto!important;min-width:0!important}\n.prose .sx blockquote.sx-fallback{border:1px solid var(--line);border-left:1px solid var(--line);border-radius:18px;padding:0;margin:0;font-size:16px;color:var(--ink);background:var(--surface,#fff);overflow:hidden}\n.sx-fallback a{display:grid;grid-template-columns:48px minmax(0,1fr);column-gap:14px;row-gap:2px;align-items:center;padding:18px 20px;text-decoration:none;color:inherit}\n.sx-fallback a:hover .sx-l2{text-decoration:underline}\n.sx-ic{grid-row:span 2;width:48px;height:48px;border-radius:14px;display:grid;place-items:center;color:#fff;background:#111110}\n.sx-ic svg{width:24px;height:24px;fill:currentColor}\n.sx--instagram .sx-ic{background:linear-gradient(45deg,#f9a03f,#e1306c 50%,#833ab4)}\n.sx--x .sx-ic{background:#111110}\n.sx--linkedin .sx-ic{background:#0a66c2}\n.sx--youtube .sx-ic{background:#ff0033}\n.sx-l1{font-weight:700;line-height:1.3}\n.sx-l2{font-size:14px;color:var(--muted)}\n.sx-li{display:block;width:100%;max-width:540px;margin:0 auto;border:1px solid var(--line);border-radius:14px;background:#fff}\n.sx .video-frame{width:100%}\n.sx .video-frame--short{aspect-ratio:9/16;max-width:360px;margin:0 auto}\n.prose .sx figcaption{margin-top:10px;font-size:14px;line-height:1.5;color:var(--muted);text-align:center}\n.sx-cap{color:var(--ink)}\n.sx-src{white-space:nowrap}\n.sx-on .sx-fallback{display:none}\n.prose .sx-people{margin:2.4em 0 0;border-radius:22px;padding:20px 22px;background:var(--cream);color:var(--ink)}\n.sx-people-h{margin:0 0 10px;font-size:13px;font-weight:700;letter-spacing:.02em;opacity:.72}\n.sx-person+.sx-person{margin-top:14px;padding-top:14px;border-top:1px solid var(--line)}\n.prose .sx-pn{margin:0;font-family:var(--font-display);font-size:24px;line-height:1.1}\n.prose .sx-pd{margin:4px 0 0;font-size:15px;line-height:1.5}\n.prose .sx-pl{margin:10px 0 0;display:flex;flex-wrap:wrap;gap:8px}\n.sx-pl a{display:inline-flex;align-items:center;gap:6px;font-size:13.5px;font-weight:600;text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:6px 12px;background:var(--surface,#fff);color:var(--ink)}\n.sx-pl a:hover{border-color:var(--ink)}\n.sx-pl svg{width:15px;height:15px;fill:currentColor}"; doc.head.appendChild(st);
  }
  var SRC = { instagram: 'https://www.instagram.com/embed.js', x: 'https://platform.twitter.com/widgets.js' }, got = {};
  function dark() { var t = doc.documentElement.getAttribute('data-theme'); return t === 'dark' || (t !== 'light' && window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches); }
  function load(kind) {
    if (got[kind]) return got[kind];
    got[kind] = new Promise(function (ok, no) { var s = doc.createElement('script'); s.async = true; s.src = SRC[kind]; s.onload = ok; s.onerror = no; doc.body.appendChild(s); });
    return got[kind];
  }
  function show(fig) {
    var kind = fig.getAttribute('data-sx');
    if (!SRC[kind] || fig.getAttribute('data-sx-done')) return;
    fig.setAttribute('data-sx-done', '1');
    if (kind === 'x') { var q = fig.querySelector('blockquote.twitter-tweet'); if (q && dark()) q.setAttribute('data-theme', 'dark'); }
    load(kind).then(function () {
      if (kind === 'instagram' && window.instgrm && instgrm.Embeds) instgrm.Embeds.process();
      if (kind === 'x' && window.twttr && twttr.widgets) return twttr.widgets.load(fig);
    }).catch(function () { fig.removeAttribute('data-sx-done'); });
  }
  doc.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.dv[data-yt] .dv-p'); if (!a || window.NMX_WATCH || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var d = a.closest('.dv'), id = d.getAttribute('data-yt'), f; if (!/^[\w-]{11}$/.test(id)) return; e.preventDefault();
    var b = doc.createElement('div'); b.className = 'dv-p'; f = doc.createElement('iframe'); f.title = d.getAttribute('data-title') || 'Video on YouTube';
    f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share; fullscreen'; f.referrerPolicy = 'strict-origin-when-cross-origin'; f.allowFullscreen = true;
    f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&playsinline=1&rel=0'; b.appendChild(f); a.replaceWith(b); f.focus();
  });
  function start() {
    var figs = Array.prototype.slice.call(doc.querySelectorAll('figure.sx[data-sx="instagram"], figure.sx[data-sx="x"]'));
    if (!figs.length) return;
    if (!('IntersectionObserver' in window)) { figs.forEach(show); return; }
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); show(e.target); } }); }, { rootMargin: '500px 0px' });
    figs.forEach(function (f) { io.observe(f); });
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', start); else start();
})();
