/* NMX Labs · a video plays where you are (v170, 2 Jan 2027). Every link to a YouTube video in an article, a news story or on the page
   people read before it is out opens a player on the same page: on its tablet when it stands on one, in front of the page otherwise.
   Nothing is asked of YouTube before somebody presses, and a press with Ctrl, Cmd or the middle button still opens a tab. Without this
   file every link simply goes to YouTube. /videos/ and the homepage have players of their own (yt.js, yt-home.js). */
(function () {
  'use strict';
  if (window.NMX_WATCH) return; window.NMX_WATCH = true;
  var D = document, YT = /^https?:\/\/(?:(?:www|m)\.)?(?:youtube(?:-nocookie)?\.com\/(?:watch\?(?:[^#]*&)?v=|shorts\/|live\/|embed\/)|youtu\.be\/)([\w-]{11})(?![\w-])/i, dlg = null, back = null;
  function at(u) {                                                         // a link that starts at a moment keeps it
    var m = /[?&#](?:t|start)=(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s?)?(?=$|[&#])/i.exec(u); return m ? (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0) : 0;
  }
  function frame(id, title, from) {
    var f = D.createElement('iframe'); f.title = title || 'Video on YouTube'; f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share; fullscreen'; f.allowFullscreen = true; f.referrerPolicy = 'strict-origin-when-cross-origin';
    f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&playsinline=1&rel=0' + (from ? '&start=' + from : ''); return f;
  }
  function tell(id) { try { if (typeof window.nmxEvent === 'function') window.nmxEvent('watch_play', id + '|' + location.pathname); } catch (x) {} }
  function css() {
    if (D.getElementById('nmx-watch-css')) return; var s = D.createElement('style'); s.id = 'nmx-watch-css';
    s.textContent = '.wv{border:0;padding:0;margin:0;width:100vw;height:100dvh;max-width:none;max-height:none;background:rgba(15,15,15,.97);color:#f4f4f2;overflow:hidden}.wv::backdrop{background:transparent}.wv[open]{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px}' +
      '.wv-s{width:min(1120px,calc(100vw - 48px),calc((100dvh - 190px)*16/9));aspect-ratio:16/9;border-radius:14px;overflow:hidden;background:#000}.wv.tall .wv-s{width:auto;height:min(calc(100dvh - 170px),820px,calc((100vw - 32px)*16/9));aspect-ratio:9/16}.wv-s iframe{display:block;width:100%;height:100%;border:0}' +
      '.wv-i{display:flex;align-items:baseline;justify-content:space-between;gap:10px 28px;flex-wrap:wrap;width:min(1120px,calc(100vw - 48px),calc((100dvh - 190px)*16/9));font-size:16px;line-height:1.4}.wv.tall .wv-i{width:min(460px,calc(100vw - 32px))}.wv-i p{margin:0;font-weight:600;flex:1 1 240px;min-width:0}.wv .wv-i a{color:#f4f4f2;font-size:15px;text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px;padding:8px 0}' +
      '.wv-x{position:absolute;top:16px;right:16px;width:44px;height:44px;border:0;border-radius:50%;background:#2b2b2a;color:#f4f4f2;display:grid;place-items:center;cursor:pointer}.wv-x:hover{background:#40403e}.wv-x svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round}.wv :focus-visible{outline:2px solid #fff;outline-offset:3px}' +
      '@media (max-width:600px){.wv-s{width:100vw;border-radius:0}.wv-i{width:calc(100vw - 40px)}}@media (max-height:480px){.wv-i{display:none}.wv-s{width:min(100vw,calc(100dvh*16/9))}}';
    D.head.appendChild(s);
  }
  function open(id, title, url, tall) {
    css(); if (!dlg) {
      dlg = D.createElement('dialog'); dlg.className = 'wv'; dlg.setAttribute('aria-label', 'Video player');
      dlg.innerHTML = '<div class="wv-s"></div><div class="wv-i"><p></p><a target="_blank" rel="noopener" data-out>Open on YouTube</a></div><button type="button" class="wv-x" aria-label="Close the video"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>';
      D.body.appendChild(dlg);
      dlg.addEventListener('click', function (e) { if (e.target === dlg || e.target.closest('.wv-x') || e.target.closest('a')) dlg.close(); });
      dlg.addEventListener('close', function () { dlg.querySelector('.wv-s').textContent = ''; D.documentElement.style.overflow = ''; if (back && back.isConnected) back.focus({ preventScroll: true }); back = null; });
    }
    dlg.classList.toggle('tall', tall); var s = dlg.querySelector('.wv-s'); s.textContent = ''; s.appendChild(frame(id, title, at(url)));
    dlg.querySelector('p').textContent = title; dlg.querySelector('a').href = url; D.documentElement.style.overflow = 'hidden'; dlg.showModal(); dlg.querySelector('.wv-x').focus();
  }
  function words(a) {                                                      // what the video is called, from where the link stands
    var t = a.getAttribute('data-title') || (a.closest('.mr-watch') && (a.closest('.mr-watch').querySelector('.mr-watch-title') || {}).textContent) || (a.getAttribute('aria-label') || '').replace(/^(?:Play|Watch)(?: on YouTube)?:\s*/i, '') || a.textContent;
    t = String(t || '').replace(/\s+/g, ' ').trim().replace(/^\d{1,2}[.)]\s+(?=\S)/, ''); return /^(?:https?:|www\.)|^(?:source|link|here|youtube|watch|watch on youtube|watch the video)$/i.test(t) ? '' : t.length > 140 ? t.slice(0, 139).replace(/\s+\S*$/, '') + '…' : t;
  }
  D.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !e.target.closest) return;
    var a = e.target.closest('a[href]'); if (!a || a.hasAttribute('data-out') || a.closest('.yt,.yt-dlg,[contenteditable="true"],[contenteditable="plaintext-only"]')) return;
    var u = a.href, m = YT.exec(u); if (!m) return; var id = m[1], d = a.closest('.dv[data-yt]'), pic = d && d.querySelector('a.dv-p');
    if (d && !pic) return;                                                // it plays on the tablet already: this button goes to YouTube now
    if (pic) {
      e.preventDefault(); var w = D.createElement('div'), b = d.querySelector('a.dv-b'), f = frame(d.getAttribute('data-yt'), d.getAttribute('data-title'), at(u)); w.className = 'dv-p'; w.appendChild(f); pic.replaceWith(w); f.focus(); if (b) { b.textContent = 'Open on YouTube'; b.removeAttribute('aria-label'); } tell(id); return;
    }
    if (!window.HTMLDialogElement) return; e.preventDefault(); back = a; open(id, words(a), u, /\/shorts\//i.test(u)); tell(id);
  });
})();
