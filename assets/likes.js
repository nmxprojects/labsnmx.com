/* NMX Labs v29: likes on a post.
   Talks to the same Apps Script web app as comments and the subscribe form
   (window.NMX_CFG.BACKEND_URL), using two actions:
     GET  ?action=likes&slug=<slug>            -> {ok:true, likes:<n>}
     POST action=like|unlike & slug & id       -> {ok:true, likes:<n>, liked:<bool>}
   Without a reachable backend the section removes itself rather than showing a dead heart. */
(function () {
  'use strict';
  var box = document.querySelector('[data-likes]');
  if (!box) return;

  var CFG = window.NMX_CFG || {};
  var ready = typeof window.NMX_backendReady === 'function' ? window.NMX_backendReady() : false;
  var slug = box.getAttribute('data-slug') || '';
  var btn = box.querySelector('[data-like-btn]');
  var out = box.querySelector('[data-like-n]');
  var say = box.querySelector('[data-like-say]');
  if (!slug) { box.remove(); return; }

  function readLS(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function writeLS(k, v) { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch (e) {} }

  /* one anonymous id per browser, so a reload cannot inflate the count */
  var ID_KEY = 'nmx_anon_id';
  var anon = readLS(ID_KEY);
  if (!anon) {
    anon = 'a' + Math.random().toString(36).slice(2) + Date.now().toString(36);
    writeLS(ID_KEY, anon);
  }
  var MINE = 'nmx_liked_' + slug;
  var liked = readLS(MINE) === '1';
  var count = 0;
var busy = false;

btn.disabled = false;

  function phrase(n) {
    if (n === null) return '';
    if (liked && n === 1) return 'You liked this.';
    if (liked) return 'You and ' + (n - 1) + (n - 1 === 1 ? ' other' : ' others') + ' liked this.';
    if (n === 0) return 'Be the first to like this.';
    return n === 1 ? '1 person found this useful.' : n + ' people found this useful.';
  }
  function paint() {
  out.textContent = ready && count !== null ? count : '';
  btn.setAttribute('aria-pressed', liked ? 'true' : 'false');
  btn.setAttribute('aria-label', (liked ? 'Unlike' : 'Like') + ' this post');
  say.textContent = ready ? phrase(count) : (liked ? 'You liked this.' : 'Like this article.');
     btn.disabled = false;
paint();
  }

  fetch(CFG.BACKEND_URL + '?action=likes&slug=' + encodeURIComponent(slug), { method: 'GET' })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      if (!d || d.ok !== true) throw new Error('no');
      count = Number(d.likes) || 0;
      btn.disabled = false;
      paint();
    })
    .catch(function () {   count = 0;   btn.disabled = false;   paint(); });

  btn.addEventListener('click', function () {
    if (busy) return;
    busy = true;
    var next = !liked;
    /* optimistic: the heart answers immediately, and is put back if the write fails */
    var before = count;
    liked = next;

writeLS(MINE, liked ? '1' : null);

if (ready && count !== null) {
  count = Math.max(0, count + (next ? 1 : -1));
}

paint();

if (!ready) {
  busy = false;
  return;
}
    btn.classList.add('is-pop');
    setTimeout(function () { btn.classList.remove('is-pop'); }, 260);

    fetch(CFG.BACKEND_URL, {
      method: 'POST',
      body: new URLSearchParams({ action: next ? 'like' : 'unlike', slug: slug, id: anon, v: CFG.BACKEND_VERSION || '' })
    })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (!d || d.ok !== true) throw new Error('no');
        if (typeof d.likes === 'number') count = d.likes;
        if (typeof d.liked === 'boolean') liked = d.liked;
        writeLS(MINE, liked ? '1' : null);
        paint();
        if (window.NMX_track) window.NMX_track(next ? 'PostLike' : 'PostUnlike', { slug: slug });
      })
      .catch(function () {
        liked = !next; count = before; paint();
        say.textContent = 'That did not save. Try again in a moment.';
      })
      .then(function () { busy = false; });
  });
})();
