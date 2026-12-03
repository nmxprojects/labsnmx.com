/* NMX Labs article likes.
   Local likes work immediately. The toolbar shows a shared count only after
   the Apps Script endpoint returns a verified number. */
(function () {
  'use strict';

  function readStore(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }
  function writeStore(key, value) {
    try {
      if (value === null) localStorage.removeItem(key);
      else localStorage.setItem(key, value);
    } catch (e) {}
  }

  function init() {
    var box = document.querySelector('[data-likes]');
    if (!box || box.getAttribute('data-nmx-likes-ready') === '1') return;

    var cfg = window.NMX_CFG || {};
    var backend = String(cfg.BACKEND_URL || '').trim();
    var ready = !!backend && typeof window.NMX_backendReady === 'function' && window.NMX_backendReady();
    var slug = box.getAttribute('data-slug') || '';
    var btn = box.querySelector('[data-like-btn]');
    var say = box.querySelector('[data-like-say]');
    var label = box.querySelector('.like-btn-label');
    if (!slug || !btn || !say) return;
    box.setAttribute('data-nmx-likes-ready', '1');

    var idKey = 'nmx_anon_id';
    var anon = readStore(idKey);
    if (!anon) {
      anon = 'a' + Math.random().toString(36).slice(2) + Date.now().toString(36);
      writeStore(idKey, anon);
    }

    var mineKey = 'nmx_liked_' + slug;
    var liked = readStore(mineKey) === '1';
    var count = null;
    var busy = false;
    var synced = false;

    function toolbarPaint() {
      var toolbar = document.querySelector('[data-like-toolbar]');
      if (!toolbar) return;
      var n = toolbar.querySelector('[data-like-toolbar-n]');
      var text = toolbar.querySelector('.nx-like-toolbar-label');
      toolbar.hidden = false;
      if (count !== null && isFinite(count)) {
        if (n) n.textContent = String(count);
        if (text) text.textContent = count === 1 ? 'like' : 'likes';
        toolbar.setAttribute('aria-label', count + (count === 1 ? ' like. Jump to the like button.' : ' likes. Jump to the like button.'));
      } else {
        if (n) n.textContent = '';
        if (text) text.textContent = 'Like';
        toolbar.setAttribute('aria-label', 'Like this article. Jump to the like button.');
      }
    }

    function setMessage() {
      if (busy) {
        say.textContent = liked ? 'Sending a tiny standing ovation…' : 'Taking that applause back…';
      } else if (liked && synced) {
        say.textContent = 'A heart! The writers are doing a tiny victory lap.';
      } else if (liked) {
        say.textContent = 'A heart! We’ve pinned it to the office fridge (this device, technically).';
      } else {
        say.textContent = 'No pressure. Our editorial egos are surprisingly resilient.';
      }
      if (label) label.textContent = liked ? 'You liked this' : 'Give it a tiny heart';
    }

    function paint() {
      btn.setAttribute('aria-pressed', liked ? 'true' : 'false');
      btn.setAttribute('aria-label', liked ? 'Unlike this article' : 'Like this article');
      btn.classList.toggle('is-liked', liked);
      btn.disabled = false;
      setMessage();
      toolbarPaint();
    }

    window.NMX_LIKES_REFRESH_TOOLBAR = toolbarPaint;

    function jumpToLike() {
      box.scrollIntoView({ behavior: 'smooth', block: 'center' });
      try { btn.focus({ preventScroll: true }); } catch (e) { btn.focus(); }
    }

    // The toolbar button is created by engage.js. Delegate so script load order
    // cannot prevent the top action from working.
    document.addEventListener('click', function (event) {
      var action = event.target.closest && event.target.closest('[data-like-toolbar]');
      if (action) {
        event.preventDefault();
        jumpToLike();
      }
    });

    // Show the local state immediately. No network request gates the heart.
    paint();

    function loadCount() {
      if (!ready) return Promise.resolve();
      return fetch(backend + '?action=likes&slug=' + encodeURIComponent(slug), { method: 'GET', credentials: 'omit' })
        .then(function (r) {
          if (!r.ok) throw new Error('Likes request failed');
          return r.json();
        })
        .then(function (data) {
          if (!data || data.ok !== true || typeof data.likes !== 'number' || !isFinite(data.likes)) throw new Error('Invalid likes response');
          count = Math.max(0, data.likes);
          synced = true;
          paint();
        });
    }

    btn.addEventListener('click', function () {
      if (busy) return;
      var previousLiked = liked;
      var previousCount = count;
      var nextLiked = !liked;

      liked = nextLiked;
      writeStore(mineKey, liked ? '1' : null);
      btn.classList.add('is-pop');
      window.setTimeout(function () { btn.classList.remove('is-pop'); }, 260);

      if (count !== null) count = Math.max(0, count + (nextLiked ? 1 : -1));
      paint();

      // With no backend, the browser-local interaction is complete immediately.
      if (!ready) return;

      busy = true;
      paint();
      fetch(backend, {
        method: 'POST',
        body: new URLSearchParams({
          action: nextLiked ? 'like' : 'unlike',
          slug: slug,
          id: anon,
          v: cfg.BACKEND_VERSION || ''
        })
      })
        .then(function (r) {
          if (!r.ok) throw new Error('Like could not be saved');
          return r.json();
        })
        .then(function (data) {
          if (!data || data.ok !== true) throw new Error('Like could not be saved');
          if (typeof data.likes === 'number' && isFinite(data.likes)) count = Math.max(0, data.likes);
          if (typeof data.liked === 'boolean') liked = data.liked;
          writeStore(mineKey, liked ? '1' : null);
          synced = true;
          if (typeof window.NMX_track === 'function') window.NMX_track(liked ? 'PostLike' : 'PostUnlike', { slug: slug });
        })
        .catch(function () {
          // Revert only the failed action. Do not claim the server counted it.
          liked = previousLiked;
          count = previousCount;
          synced = false;
          writeStore(mineKey, liked ? '1' : null);
          say.textContent = 'The heart tap worked locally, but the counter missed it. Try again shortly.';
        })
        .then(function () {
          busy = false;
          paint();
          if (!synced && liked) say.textContent = 'Your heart is saved on this device. The shared counter is still catching up.';
        });
    });

    loadCount().catch(function () {
      count = null;
      synced = false;
      paint();
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
