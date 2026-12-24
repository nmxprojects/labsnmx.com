/* Latest news on the homepage (v130): friendly times, and a story that went live after this page was built becomes the big one by
   itself (from /news/latest.json); the one before it moves into the first box. Without this file the block is still complete. */
(function () {
  'use strict';
  var D = document, box = D.querySelector('.ln'), hero = box && box.querySelector('.ln-hero'), list = box && box.querySelector('.ln-more'), last = 0; if (!hero || !list) return;
  function ago(iso) {
    var t = Date.parse(iso); if (isNaN(t)) return '';
    var m = Math.floor((Date.now() - t) / 60000); if (m < 0) return '';
    if (m < 2) return 'Just now'; if (m < 60) return m + ' minutes ago';
    var h = Math.floor(m / 60); if (h < 2) return 'An hour ago'; if (h < 24) return h + ' hours ago';
    if (h < 48) return 'Yesterday'; if (h < 168) return Math.floor(h / 24) + ' days ago'; return '';
  }
  function times() { [].forEach.call(box.querySelectorAll('time[datetime]'), function (x) { if (!x.dataset.full) x.dataset.full = x.textContent; var a = ago(x.getAttribute('datetime')); x.textContent = a || x.dataset.full; if (a) x.title = x.dataset.full; }); }
  function el(n, c, t) { var e = D.createElement(n); if (c) e.className = c; if (t !== undefined) e.textContent = t; return e; }
  function path(u) { return String(u || '').replace(/^https:\/\/(www\.)?labsnmx\.com/, ''); }
  function link(a, x) { a.href = path(x.link) || '/news/'; a.dataset.id = x.id; return a; }
  function when(x) { var w = x.live_at || x.added_at || '', t = el('time', '', ago(w) || x.date || ''); t.setAttribute('datetime', w); return t; }
  function pic(x) { return path(x.tall || x.wide || x.image); }
  function small(x) {
    var li = el('li'), a = link(el('a'), x), c = el('span', 'ln-c'), n = el('span', 'ln-n'), src = path(x.image || x.wide || x.tall), im = src ? el('img', 'ln-i') : el('span', 'ln-i', x.label || x.topic || 'News');
    if (src) { im.alt = ''; im.width = 640; im.height = 400; im.decoding = 'async'; im.src = src; } a.appendChild(im); c.appendChild(el('b', '', x.title));
    n.appendChild(el('i', '', 'Read more')); n.lastChild.setAttribute('aria-hidden', 'true'); n.appendChild(when(x)); c.appendChild(n); a.appendChild(c); li.appendChild(a); return li;
  }
  function draw(news) {
    var big = news.slice(0, 6).filter(pic)[0] || news[0], own = [], k = [].slice.call(list.children), i, src = pic(big);
    k.forEach(function (li, n) { if (li.classList.contains('own')) own.push([n, li]); });
    if (hero.dataset.id !== big.id) {
      var h = link(el('a', 'ln-hero ln-in'), big), t = el('span', 'ln-t'), m = el('span', 'ln-k');
      if (src) { var im = el('img'); im.alt = ''; im.src = src; h.appendChild(im); }
      m.appendChild(when(big)); m.appendChild(el('span', '', big.label || big.topic || 'News')); t.appendChild(m); t.appendChild(el('b', '', big.title)); h.appendChild(t); hero.parentNode.replaceChild(h, hero); hero = h;
      var am = box.querySelector('.ln-amb img'); if (am && src) am.src = src;
    }
    var rows = news.filter(function (x) { return x !== big; }).slice(0, 4).map(small); own.forEach(function (o) { rows.splice(o[0], 0, o[1]); });
    list.textContent = ''; for (i = 0; i < rows.length && i < 4; i++) list.appendChild(rows[i]);
  }
  function fresh() {
    if (!window.fetch || Date.now() - last < 240000) return; last = Date.now();
    fetch('/news/latest.json', { cache: 'no-store', credentials: 'omit' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      var L = d && Array.isArray(d.news) ? d.news.filter(function (x) { return x && x.id && x.title; }) : [], have = {}, i; if (L.length < 3 || !L[0].brief) return;      /* an older file: leave the page as it was built */
      [].forEach.call(box.querySelectorAll('a[data-id]'), function (a) { have[a.dataset.id] = 1; });
      for (i = 0; i < L.length && !have[L[i].id]; i++); if (!i || i >= L.length || i > 5) return;                             /* nothing new, or nothing in common */
      draw(L);
    }).catch(function () {});
  }
  times(); setInterval(times, 60000);
  if ('IntersectionObserver' in window) new IntersectionObserver(function (e, o) { if (e[0].isIntersecting) { fresh(); o.disconnect(); } }, { rootMargin: '200px 0px' }).observe(box); else fresh();
  D.addEventListener('visibilitychange', function () { if (!D.hidden) fresh(); }); setInterval(function () { if (!D.hidden) fresh(); }, 300000);
})();
