/* NMX Labs on YouTube (v126, v130): chips, "show more", friendly dates, and a player that opens a Short or a video on our own page
   (youtube-nocookie, only after a tap). Without this file every tile is still a plain link to YouTube. */
(function () {
  'use strict';
  var D = document, boxes = D.querySelectorAll('.yt'); if (!boxes.length) return;
  var each = function (l, f) { Array.prototype.forEach.call(l, f); };
  var ICON = '<svg viewBox="0 0 256 180" aria-hidden="true"><path fill="#f03" d="M250.346 28.075A32.18 32.18 0 0 0 227.69 5.418C207.824 0 127.87 0 127.87 0S47.912.164 28.046 5.582A32.18 32.18 0 0 0 5.39 28.24c-6.009 35.298-8.34 89.084.165 122.97a32.18 32.18 0 0 0 22.656 22.657c19.866 5.418 99.822 5.418 99.822 5.418s79.955 0 99.82-5.418a32.18 32.18 0 0 0 22.657-22.657c6.338-35.348 8.291-89.1-.164-123.134"/><path fill="#fff" d="m102.421 128.06l66.328-38.418l-66.328-38.418z"/></svg>';

  /* "2 days ago", the way YouTube says it */
  function ago(t) {
    var s = (Date.now() - t) / 1000, u = [['year', 31536000], ['month', 2592000], ['week', 604800], ['day', 86400], ['hour', 3600], ['minute', 60]];
    for (var i = 0; i < u.length; i++) { var n = Math.floor(s / u[i][1]); if (n >= 1) return n + ' ' + u[i][0] + (n > 1 ? 's' : '') + ' ago'; }
    return 'just now';
  }
  each(D.querySelectorAll('.yt time[datetime]'), function (x) { var t = Date.parse(x.getAttribute('datetime')); if (!isNaN(t)) { x.title = x.textContent; x.textContent = ago(t); } });

  /* our own small copy of the picture first; if it isn't there, YouTube's tall frame, then its wide one */
  function next(img) {
    var id = img.dataset.id, l = [img.closest('[data-short]') ? 'oar2' : 'maxresdefault', 'hqdefault'], n = +(img.dataset.n || 0), u;
    while (n < l.length) { u = 'https://i.ytimg.com/vi/' + id + '/' + l[n++] + '.jpg'; if (u !== img.src) { img.dataset.n = n; img.src = u; return; } }
  }
  each(D.querySelectorAll('.yt-pic img[data-id]'), function (i) {
    function look() { if (i.naturalWidth && i.naturalWidth <= 130) next(i); }      /* YouTube answers a missing size with a tiny grey picture */
    i.addEventListener('load', look); i.addEventListener('error', function () { next(i); }); if (i.complete && i.currentSrc) { if (i.naturalWidth) look(); else next(i); }
  });

  each(boxes, function (box) {
    box.addEventListener('click', function (e) {
      var c = e.target.closest('[data-ytshow]');
      if (c) {
        var k = c.getAttribute('data-ytshow');
        each(box.querySelectorAll('[data-ytshow]'), function (b) { b.setAttribute('aria-pressed', b === c); });
        each(box.querySelectorAll('[data-ytpane]'), function (p) { p.hidden = (' ' + p.getAttribute('data-ytpane') + ' ').indexOf(' ' + k + ' ') < 0; });
        return;
      }
      var s = e.target.closest('[data-ytsort]');
      if (s) {
        each(box.querySelectorAll('[data-ytsort]'), function (b) { b.setAttribute('aria-pressed', b === s); });
        var by = s.getAttribute('data-ytsort');
        each(box.querySelectorAll('ul[data-ytlist]'), function (ul) {
          Array.prototype.slice.call(ul.children).sort(function (a, b) { return by === 'top' ? b.dataset.v - a.dataset.v : by === 'old' ? a.dataset.t - b.dataset.t : b.dataset.t - a.dataset.t; }).forEach(function (li) { ul.appendChild(li); }); fold(ul);
        });
        return;
      }
      var m = e.target.closest('[data-ytmore]');
      if (m) { var u = D.getElementById(m.getAttribute('data-ytmore')); u.dataset.all = '1'; fold(u); m.parentNode.hidden = true; return; }
      var a = e.target.closest('a[data-yt]');
      if (a && !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.button && window.HTMLDialogElement) { e.preventDefault(); play(box, a); }
    });
  });
  function fold(ul) { var n = Number(ul.dataset.fold) || 0; each(ul.children, function (li, i) { li.hidden = !!n && !ul.dataset.all && i >= n; }); }
  each(D.querySelectorAll('.yt ul[data-fold]'), fold);

  /* ---- the player */
  var dlg, L = [], at = 0, back = null;
  function build() {
    dlg = D.createElement('dialog'); dlg.className = 'yt-dlg'; dlg.setAttribute('aria-label', 'Video player');
    dlg.innerHTML = '<button type="button" class="yt-x" aria-label="Close"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button><div class="yt-stage"></div>' +
      '<div class="yt-side"><p></p><small></small><a target="_blank" rel="noopener" data-pixel-event="youtube" data-pixel-source="player">' + ICON + 'Watch on YouTube</a></div>' +
      '<div class="yt-nav"><button type="button" data-go="-1" aria-label="Previous video"><svg viewBox="0 0 24 24"><path d="M12 19V6M6 11.5 12 5.5l6 6"/></svg></button><button type="button" data-go="1" aria-label="Next video"><svg viewBox="0 0 24 24"><path d="M12 5v13M6 12.5l6 6 6-6"/></svg></button></div>';
    D.body.appendChild(dlg);
    dlg.addEventListener('click', function (e) { var g = e.target.closest('[data-go]'); if (g) return step(+g.getAttribute('data-go')); if (e.target === dlg || e.target.closest('.yt-x')) dlg.close(); });
    dlg.addEventListener('keydown', function (e) { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); step(e.key === 'ArrowDown' ? 1 : -1); } });
    dlg.querySelector('.yt-side a').addEventListener('click', function () { E().out(L[at].getAttribute('data-yt')); });
    dlg.addEventListener('close', function () { quit(); dlg.querySelector('.yt-stage').innerHTML = ''; D.documentElement.style.overflow = ''; if (back) back.focus({ preventScroll: true }); });
  }
  /* what gets watched here, for the dashboard (yt-sync.js keeps the count). YouTube's own small script says when the picture really plays; if
     it can't load, the video plays all the same and only the start is counted */
  var eye = null, P = null, clock = 0, late = 0, seat = 0;
  function E() { return eye || (eye = window.NMX_VIEW ? window.NMX_VIEW('videos') : null) || { start: Object, tick: Object, hold: Object, rest: Object, out: Object, seen: Object }; }
  function quit() { clearInterval(clock); clearTimeout(late); E().rest(); P = null; seat++; }
  function api(ok) {
    if (window.YT && window.YT.Player) return ok(); var was = window.onYouTubeIframeAPIReady; window.onYouTubeIframeAPIReady = function () { if (was) try { was(); } catch (e) {} ok(); };
    if (D.getElementById('ytApi')) return; var s = D.createElement('script'); s.id = 'ytApi'; s.src = 'https://www.youtube.com/iframe_api'; s.async = true; s.onerror = function () { s.remove(); }; D.head.appendChild(s);
  }
  function listen(f, id) {
    var mine = ++seat, on = false; function look() { try { E().tick(P.getCurrentTime() || 0, P.getDuration() || 0); } catch (e) {} }
    late = setTimeout(function () { if (mine === seat && !on) { on = true; E().start(id, 'open'); E().hold(); } }, 6000);
    api(function () {
      if (mine !== seat) return;
      try { P = new window.YT.Player(f, { events: { onStateChange: function (e) {
        if (mine !== seat) return; var s = e.data;
        if (s === 1) { on = true; E().start(id, 'tap'); clearInterval(clock); clock = setInterval(look, 500); } else { clearInterval(clock); if (s === 3) E().hold(); else if (s === 0) { E().tick(1, 1); E().rest(); } else if (s === 2) { look(); E().rest(); } }
      } } }); } catch (e) {}
    });
  }
  window.addEventListener('load', function () { E().seen(boxes[0].querySelector('a[data-yt]')); });
  function step(n) { if (at + n < 0 || at + n >= L.length) return; at += n; show(); }
  function show() {
    quit(); var a = L[at], id = a.getAttribute('data-yt'), wide = !a.hasAttribute('data-short'), t = a.querySelector('.yt-t').textContent, f = D.createElement('iframe'), st = dlg.querySelector('.yt-stage');
    dlg.classList.toggle('wide', wide); f.title = t; f.referrerPolicy = 'strict-origin-when-cross-origin'; f.allowFullscreen = true;
    f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share'; f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&playsinline=1&rel=0&enablejsapi=1&origin=' + encodeURIComponent(location.origin);
    st.innerHTML = ''; st.appendChild(f); listen(f, id); dlg.querySelector('.yt-side p').textContent = t; dlg.querySelector('.yt-side small').textContent = (a.querySelector('.yt-m') || {}).textContent || ''; dlg.querySelector('.yt-side a').href = a.href;
    dlg.querySelector('[data-go="-1"]').disabled = at === 0; dlg.querySelector('[data-go="1"]').disabled = at === L.length - 1;
  }
  /* in step with the channel (v130): a video taken down on YouTube leaves the grid, a renamed one gets its new title */
  window.addEventListener('nmx-yt', function (e) {
    var j = e.detail || {}, t = j.titles || {};
    each(boxes, function (box) {
      each(j.gone || [], function (id) {
        each(box.querySelectorAll('a[data-yt="' + id + '"]'), function (a) {
          var li = a.closest('li'), ul = a.closest('ul'), n = box.querySelector('.yt-hd'), one = a.hasAttribute('data-short'); if (!li || !ul) return; li.remove(); fold(ul);
          if (n) each(n.querySelectorAll('span'), function (s) { s.textContent = s.textContent.replace(one ? /(\d+)( Shorts?)/ : /(\d+)( videos?)/, function (m, k, w) { k = Math.max(0, k - 1); return k + (one ? ' Short' : ' video') + (k === 1 ? '' : 's'); }); });
        });
      });
      each(box.querySelectorAll('a[data-yt]'), function (a) { var id = a.getAttribute('data-yt'), h = a.querySelector('.yt-t'); if (t[id] && h && h.textContent !== t[id]) h.textContent = t[id]; });
    });
  });
  function play(box, a) {
    if (!dlg) build(); back = a; var ul = a.closest('ul'); L = Array.prototype.filter.call(ul.querySelectorAll('a[data-yt]'), function (x) { return x.offsetParent !== null; }); at = L.indexOf(a);
    D.documentElement.style.overflow = 'hidden'; dlg.showModal(); show(); dlg.querySelector('.yt-x').focus({ preventScroll: true });
  }
})();
