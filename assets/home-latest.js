/* NMX Labs - homepage "From the blog" orbit, always the newest posts (v34, 3 Dec 2026).
   The build writes the newest posts into the orbit. Between builds this reads content/posts.json
   in the browser and, if anything newer has gone live, swaps it in, newest first, and updates
   the "Read all N posts" count. Nothing is hard-coded: if the file can't be read, the page simply
   keeps what the build wrote. */
(function () {
  'use strict';
  var list = document.querySelector('[data-bo-latest]');
  if (!list || !window.fetch) return;

  function nowIST() {
    var d = new Date(Date.now() + (330 + new Date().getTimezoneOffset()) * 60000);
    function p(n) { return (n < 10 ? '0' : '') + n; }
    return { date: d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()), hm: p(d.getHours()) + ':' + p(d.getMinutes()) };
  }
  function live(p, now) {
    if (!p || p.status !== 'published' || !p.slug || !p.date) return false;
    return p.date < now.date || (p.date === now.date && (p.time || '00:00') <= now.hm);
  }

  fetch('/content/posts.json', { cache: 'no-store', credentials: 'omit' })
    .then(function (r) { if (!r.ok) throw new Error('posts'); return r.json(); })
    .then(function (posts) {
      if (!Array.isArray(posts)) return;
      var now = nowIST(), order = {};
      posts.forEach(function (p, i) { order[p.slug] = i; });
      var pub = posts.filter(function (p) { return live(p, now); });
      // newest date first; on the same date, the later time (or the one higher in the file) first
      pub.sort(function (a, b) {
        if (a.date !== b.date) return a.date < b.date ? 1 : -1;
        var ta = String(a.live_at || (a.date + 'T' + (a.time || '00:00'))), tb = String(b.live_at || (b.date + 'T' + (b.time || '00:00')));
        if (ta !== tb) return ta < tb ? 1 : -1;
        return order[a.slug] - order[b.slug];
      });

      var count = document.querySelector('[data-bo-count]');
      if (count && pub.length) count.textContent = 'Read all ' + pub.length + ' posts';

      var spots = list.querySelectorAll('li.bo-o');
      Array.prototype.forEach.call(spots, function (li, i) {
        var p = pub[i], a = li.querySelector('a'); if (!p || !a) return;
        if (a.getAttribute('href') === '/blog/' + p.slug + '/') return;          // already right
        a.setAttribute('href', '/blog/' + p.slug + '/');
        a.setAttribute('aria-label', p.title || '');
        var img = a.querySelector('img');
        if (img) img.src = '/assets/blog/' + (p.image || p.slug) + '-640.webp';
        var pill = a.querySelector('.bo-pill'); if (pill && p.read_min) pill.textContent = p.read_min + ' min';
        var tip = a.querySelector('.bo-tip'); if (tip) tip.textContent = p.title || '';
      });
    })
    .catch(function () {});
})();
