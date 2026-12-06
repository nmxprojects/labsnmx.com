/* NMX Labs story viewer (v19, 29 Nov 2026).
   Web Stories open over the page in a phone-sized player instead of a stretched full-screen page: a close button,
   Esc, a tap outside the player or the Back button closes it, and arrows move to the next or previous story.
   Works for every link to /web-stories/<slug>/ on the page (home, blog, posts and the Web Stories page). Ctrl/Cmd-click
   and middle-click still open the story on its own. Share links like labsnmx.com/blog/#story-<slug> open it too. */
(function () {
  'use strict';
  if (window.NMX_STORY_VIEWER) return; window.NMX_STORY_VIEWER = true;
  var doc = document, RE = /^\/web-stories\/([a-z0-9-]+)\/?$/, REDUCED = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var LIST = null, ov = null, frame = null, cur = '', pushed = false, lastFocus = null, scrollY0 = 0;

  function track(n, p) { try { if (window.nmxEvent) window.nmxEvent(n, p || ''); } catch (e) {} }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function slugOf(a) {
    if (!a || !a.getAttribute('href')) return '';
    try {
      var u = new URL(a.getAttribute('href'), location.href);
      if (u.origin !== location.origin && !/(^|\.)labsnmx\.com$/.test(u.hostname)) return '';
      var m = RE.exec(u.pathname); return m ? m[1] : '';
    } catch (e) { return ''; }
  }
  function list() {
    if (LIST) return LIST;
    LIST = fetch('/web-stories/stories.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : { stories: [] }; })
      .then(function (j) { return ((j && j.stories) || []).filter(function (x) { return x && x.slug; }); }).catch(function () { return []; });
    return LIST;
  }

  var CSS = '.nsv{position:fixed;inset:0;z-index:2147483000;display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);grid-template-rows:auto minmax(0,1fr);align-items:center;justify-items:center;' +
    'background:#0e0e0d;color:#faf9f6;font-family:Inter,system-ui,-apple-system,"Segoe UI",sans-serif;opacity:0;transition:opacity .25s ease}' +
    '.nsv.on{opacity:1}.nsv[hidden]{display:none}' +
    '.nsv-bg{position:absolute;inset:-40px;background:center/cover no-repeat;filter:blur(48px) saturate(1.15);opacity:.32;z-index:0}' +
    '.nsv-bar{grid-column:1/-1;grid-row:1;position:relative;z-index:2;width:100%;min-width:0;display:flex;align-items:center;gap:12px;padding:14px clamp(14px,3vw,28px)}' +
    '.nsv-t{flex:1;min-width:0;font-size:14px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;opacity:.9}' +
    '.nsv-btn{appearance:none;border:0;cursor:pointer;display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:rgba(250,249,246,.14);color:#faf9f6;transition:background .2s}' +
    '.nsv-btn:hover{background:rgba(250,249,246,.26)}.nsv-btn:focus-visible{outline:2px solid #ffc530;outline-offset:3px}.nsv-btn svg{width:20px;height:20px}' +
    '.nsv-btn:disabled{opacity:.25;cursor:default}' +
    '.nsv-prev{grid-column:1;grid-row:2;justify-self:end;margin-right:22px;position:relative;z-index:2}.nsv-next{grid-column:3;grid-row:2;justify-self:start;margin-left:22px;position:relative;z-index:2}' +
    '.nsv-frame{grid-column:2;grid-row:2;position:relative;z-index:1;height:min(calc(100vh - 110px),880px);height:min(calc(100dvh - 110px),880px);aspect-ratio:9/16;max-width:calc(100vw - 150px);' +
    'border-radius:22px;overflow:hidden;background:#111110;box-shadow:0 40px 90px -30px rgba(0,0,0,.7);transform:scale(.97);transition:transform .3s cubic-bezier(.16,1,.3,1)}' +
    '.nsv.on .nsv-frame{transform:none}.nsv-frame iframe{position:absolute;inset:0;width:100%;height:100%;border:0;background:#111110}' +
    '.nsv-load{position:absolute;inset:0;display:grid;place-items:center;font-size:13px;opacity:.7}' +
    'html.nsv-lock,html.nsv-lock body{overflow:hidden!important}' +
    '@media (max-width:640px){.nsv{grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr);background:#111110}.nsv-bg,.nsv-prev,.nsv-next{display:none}' +
    '.nsv-bar{padding:6px 8px 6px 14px}.nsv-frame{grid-column:1;width:100%;height:100%;max-width:none;aspect-ratio:auto;border-radius:0;box-shadow:none;transform:none;align-self:stretch}}' +
    '@media (prefers-reduced-motion:reduce){.nsv,.nsv-frame{transition:none}}';
  var X = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>';
  var L = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var R = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';

  function build() {
    if (ov) return;
    var st = doc.createElement('style'); st.textContent = CSS; doc.head.appendChild(st);
    ov = doc.createElement('div'); ov.className = 'nsv'; ov.hidden = true;
    ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', 'Web Story');
    ov.innerHTML = '<div class="nsv-bg" aria-hidden="true"></div>' +
      '<div class="nsv-bar"><span class="nsv-t"></span><button type="button" class="nsv-btn nsv-x" aria-label="Close the story">' + X + '</button></div>' +
      '<button type="button" class="nsv-btn nsv-prev" aria-label="Previous story">' + L + '</button>' +
      '<div class="nsv-frame"><span class="nsv-load">Loading the story…</span></div>' +
      '<button type="button" class="nsv-btn nsv-next" aria-label="Next story">' + R + '</button>';
    doc.body.appendChild(ov);
    ov.addEventListener('click', function (e) {
      if (e.target.closest('.nsv-x')) return close();
      if (e.target.closest('.nsv-prev')) return step(-1);
      if (e.target.closest('.nsv-next')) return step(1);
      if (e.target === ov || e.target.classList.contains('nsv-bg')) close();
    });
  }
  function show(slug, list) {
    var i = -1; list.forEach(function (x, k) { if (x.slug === slug) i = k; });
    var x = list[i] || { slug: slug, title: '' };
    cur = slug;
    ov.querySelector('.nsv-t').textContent = x.title || 'Web Story';
    ov.querySelector('.nsv-bg').style.backgroundImage = x.poster ? 'url("' + x.poster + '")' : '';
    ov.querySelector('.nsv-prev').disabled = i <= 0;
    ov.querySelector('.nsv-next').disabled = i < 0 || i >= list.length - 1;
    load('/web-stories/' + slug + '/');
  }
  // A fresh iframe for each story (and none when closed): changing an iframe's address would add entries to the
  // browser history, so Back would need extra presses. A new iframe's first page adds none.
  function load(url) {
    var wrap = ov.querySelector('.nsv-frame'), old = frame, l = ov.querySelector('.nsv-load');
    if (l) l.hidden = !url;
    frame = null; if (old) old.remove();
    if (!url) return;
    var f = doc.createElement('iframe'); f.title = 'Web Story'; f.setAttribute('allow', 'autoplay; fullscreen; web-share'); f.src = url;
    f.addEventListener('load', function () { if (l && frame === f) l.hidden = true; });
    wrap.appendChild(f); frame = f;
  }
  function open(slug, how) {
    build();
    list().then(function (lst) {
      var was = !ov.hidden;
      show(slug, lst);
      if (!was) {
        lastFocus = doc.activeElement; scrollY0 = window.scrollY;
        ov.hidden = false; doc.documentElement.classList.add('nsv-lock');
        requestAnimationFrame(function () { ov.classList.add('on'); });
        try { if (how !== 'hash') { history.pushState({ nsv: slug }, '', location.pathname + location.search + '#story-' + slug); pushed = true; } } catch (e) {}
        setTimeout(function () { var b = ov.querySelector('.nsv-x'); if (b) b.focus(); }, 30);
        track('story_open', slug);
      } else { try { history.replaceState({ nsv: slug }, '', location.pathname + location.search + '#story-' + slug); } catch (e) {} }
    });
  }
  function hide() {
    if (!ov || ov.hidden) return;
    ov.classList.remove('on');
    load('');                                                      // removes the story, so any video or sound stops
    var done = function () { ov.hidden = true; doc.documentElement.classList.remove('nsv-lock'); window.scrollTo(0, scrollY0); if (lastFocus && lastFocus.focus) try { lastFocus.focus({ preventScroll: true }); } catch (e) {} };
    if (REDUCED) done(); else setTimeout(done, 220);
    track('story_close', cur); cur = '';
  }
  function close() {
    if (pushed) { pushed = false; history.back(); return; }        // popstate does the rest
    hide();
    try { if (/^#story-/.test(location.hash)) history.replaceState(null, '', location.pathname + location.search); } catch (e) {}
  }
  function step(d) {
    list().then(function (lst) {
      var i = -1; lst.forEach(function (x, k) { if (x.slug === cur) i = k; });
      var n = lst[i + d]; if (n) { open(n.slug); track('story_step', n.slug); }
    });
  }

  doc.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a[href]'); if (!a || a.target === '_blank' || a.hasAttribute('download')) return;
    var slug = slugOf(a); if (!slug) return;
    e.preventDefault(); open(slug);
  }, false);
  doc.addEventListener('keydown', function (e) {
    if (!ov || ov.hidden) return;
    if (e.key === 'Escape') { e.preventDefault(); close(); }
    else if (e.key === 'ArrowLeft' && doc.activeElement !== frame) step(-1);
    else if (e.key === 'ArrowRight' && doc.activeElement !== frame) step(1);
    else if (e.key === 'Tab') {                                     // keep focus inside the player
      var f = Array.prototype.slice.call(ov.querySelectorAll('button:not([disabled]), iframe')).filter(function (x) { return x.offsetParent !== null; });
      if (!f.length) return; var i = f.indexOf(doc.activeElement);
      if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); } else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); }
    }
  });
  window.addEventListener('popstate', function (e) {
    var want = e.state && e.state.nsv;
    if (want) open(want, 'hash'); else if (ov && !ov.hidden) { pushed = false; hide(); }
  });
  var m = /^#story-([a-z0-9-]+)$/.exec(location.hash);
  if (m) { var go = function () { open(m[1], 'hash'); }; if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', go); else go(); }
})();
