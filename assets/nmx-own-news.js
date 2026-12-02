/* NMX Labs · our own news, on our own pages  (v1, 2 December 2026)
   ---------------------------------------------------------------------------
   Replaces the Google News / ET BrandEquity list that assets/feeds.js used to
   fill. Nothing here reproduces anybody else's headline: it reads
   /news/latest.json, which the "Publish scheduled posts" Action rebuilds from
   content/news.json, and every card links to our own /news/ page.

   HOW TO USE IT
     <div data-nmx-news></div>             ... the card strip (homepage)
     <div data-nmx-news="list"></div>      ... a compact list (sidebar, footer)

   Options, as attributes on the same element:
     data-nmx-count="4"    how many stories        (default 4 strip, 5 list)
     data-nmx-words="30"   longest summary, words  (default 30; 0 hides it)
     data-nmx-title="..."  the heading             (default "What happened today")

   The block stays hidden until there is something to show, so a slow or failed
   read never leaves an empty box on the page.                                */
(function () {
  'use strict';
  if (!window.fetch || !document.querySelectorAll) return;
  var nodes = document.querySelectorAll('[data-nmx-news]');
  if (!nodes.length) return;

  var CSS = [
    '.nxn{font-family:var(--font-body,Inter,system-ui,sans-serif)}',
    '.nxn[hidden]{display:none}',
    '.nxn-top{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:8px 20px;margin-bottom:14px}',
    '.nxn-kick{display:inline-flex;align-items:center;gap:8px;font:700 11px/1 var(--font-body,Inter,sans-serif);letter-spacing:.09em;text-transform:uppercase;color:#ff5a2b;margin:0 0 6px}',
    '.nxn-kick i{width:7px;height:7px;border-radius:50%;background:#ff5a2b;animation:nxn-pulse 1.8s ease-out infinite}',
    '@keyframes nxn-pulse{0%{box-shadow:0 0 0 0 rgba(255,90,43,.55)}100%{box-shadow:0 0 0 9px rgba(255,90,43,0)}}',
    '.nxn h2{font-family:var(--font-display,"Liliana",Inter,sans-serif);font-weight:400;font-size:clamp(26px,3.2vw,40px);line-height:1;letter-spacing:-.03em;margin:0;color:var(--ink,#111110)}',
    '.nxn-all{font:600 13.5px/1 var(--font-body,Inter,sans-serif);color:var(--ink,#111110);text-decoration:underline;text-underline-offset:4px;white-space:nowrap}',
    '.nxn-list{list-style:none;margin:0;padding:0;display:grid;gap:12px}',
    '.nxn--strip{max-width:1280px;margin:0 auto;padding:clamp(28px,4vw,48px) clamp(20px,5vw,64px)}',
    '.nxn--strip .nxn-list{grid-template-columns:repeat(4,minmax(0,1fr));padding:2px 2px 6px}',
    '.nxn-list a{display:flex;flex-direction:column;gap:7px;height:100%;color:var(--ink,#111110);text-decoration:none}',
    '.nxn--strip .nxn-list a{padding:16px 18px 15px;border-radius:20px;background:var(--surface,#fff);border:1px solid var(--line,rgba(17,17,16,.1));transition:transform .3s var(--ease,ease),box-shadow .3s var(--ease,ease)}',
    '.nxn--strip .nxn-list a:hover{transform:translateY(-3px);box-shadow:0 14px 30px rgba(17,17,16,.1)}',
    '.nxn-list a:focus-visible{outline:3px solid #ff5a2b;outline-offset:3px;border-radius:12px}',
    '.nxn-meta{display:flex;align-items:center;gap:7px;font-size:11.5px;color:var(--muted,#6f6d67)}',
    '.nxn-meta b{font-size:10px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;padding:4px 7px;border-radius:999px;background:var(--ink,#111110);color:var(--bg,#faf9f6)}',
    '.nxn-ttl{font-weight:700;font-size:15.5px;line-height:1.25;letter-spacing:-.01em}',
    '.nxn-list a:hover .nxn-ttl{text-decoration:underline;text-underline-offset:3px}',
    '.nxn-sum{font-size:13.5px;line-height:1.5;color:var(--muted,#6f6d67)}',
    '.nxn-go{margin-top:auto;padding-top:4px;font-size:12.5px;font-weight:600;color:#ff5a2b}',
    '.nxn--list .nxn-list{gap:0}',
    '.nxn--list .nxn-list li+li{border-top:1px solid var(--line,rgba(17,17,16,.1))}',
    '.nxn--list .nxn-list a{padding:11px 0}',
    '.nxn--list .nxn-go{display:none}',
    '@media (max-width:980px){',
    '  .nxn--strip .nxn-list{grid-template-columns:none;grid-auto-flow:column;grid-auto-columns:76vw;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none}',
    '  .nxn--strip .nxn-list::-webkit-scrollbar{display:none}',
    '  .nxn--strip .nxn-list li{scroll-snap-align:start}',
    '}',
    '@media (prefers-reduced-motion:reduce){.nxn-list a{transition:none}.nxn-kick i{animation:none}}'
  ].join('');

  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function words(s, n) {
    var w = String(s || '').replace(/\s+/g, ' ').trim();
    if (!w || n <= 0) return '';
    var parts = w.split(' ');
    if (parts.length <= n) return w;
    return parts.slice(0, n).join(' ').replace(/[,;:.—-]+$/, '') + '…';
  }
  function day(d) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(d || '');
    return m ? Number(m[3]) + ' ' + MON[Number(m[2]) - 1] : '';
  }
  function href(x) {
    if (x && x.id) return '/news/#' + x.id;                 // always one of our own pages
    try { var u = new URL(x.link, location.href); return u.pathname + u.hash; } catch (e) { return '/news/'; }
  }
  function num(el, attr, dflt) {
    var v = parseInt(el.getAttribute(attr) || '', 10);
    return isNaN(v) ? dflt : v;
  }

  function paint(el, items) {
    var mode = (el.getAttribute('data-nmx-news') || 'strip').toLowerCase() === 'list' ? 'list' : 'strip',
        count = num(el, 'data-nmx-count', mode === 'list' ? 5 : 4),
        wmax = num(el, 'data-nmx-words', mode === 'list' ? 0 : 30),
        head = el.getAttribute('data-nmx-title') || 'What happened today',
        use = items.slice(0, Math.max(1, count));
    if (!use.length) return false;

    el.className = (el.className ? el.className + ' ' : '') + 'nxn nxn--' + mode;
    el.innerHTML =
      '<div class="nxn-top"><div><p class="nxn-kick"><i aria-hidden="true"></i>Latest news</p>' +
      '<h2>' + esc(head) + '</h2></div><a class="nxn-all" href="/news/">All news</a></div>' +
      '<ul class="nxn-list">' + use.map(function (x) {
        var sum = words(x.summary, wmax);
        return '<li><a href="' + esc(href(x)) + '">' +
          '<span class="nxn-meta"><b>' + esc(x.tag || x.topic || 'News') + '</b>' +
          '<time datetime="' + esc(x.date || '') + '">' + esc(day(x.date)) + '</time></span>' +
          '<span class="nxn-ttl">' + esc(x.title || '') + '</span>' +
          (sum ? '<span class="nxn-sum">' + esc(sum) + '</span>' : '') +
          '<span class="nxn-go">Read the full story →</span></a></li>';
      }).join('') + '</ul>';
    el.hidden = false;
    return true;
  }

  var st = document.createElement('style');
  st.textContent = CSS;
  document.head.appendChild(st);
  Array.prototype.forEach.call(nodes, function (el) { el.hidden = true; });

  fetch('/news/latest.json', { cache: 'no-store' })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) {
      var items = (d && d.news) || [];
      if (!items.length) return;
      Array.prototype.forEach.call(nodes, function (el) { paint(el, items); });
    })
    .catch(function () { /* nothing to show: the block stays hidden */ });
})();
