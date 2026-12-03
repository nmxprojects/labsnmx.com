/* NMX Labs v31: compact, backend-optional article likes.
   The heart works locally immediately. The shared count appears only after
   the Apps Script endpoint returns a verified count. */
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
    if (!box) return;

    var cfg = window.NMX_CFG || {};
    var backend = String(cfg.BACKEND_URL || '').trim();
    var ready = !!backend && typeof window.NMX_backendReady === 'function' && window.NMX_backendReady();
    var slug = box.getAttribute('data-slug') || '';
    var btn = box.querySelector('[data-like-btn]');
    var say = box.querySelector('[data-like-say]');
    var toolbar = document.querySelector('[data-like-toolbar]');
    var toolbarN = toolbar && toolbar.querySelector('[data-like-toolbar-n]');
    if (!slug || !btn || !say) return;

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

    function setMessage() {
      if (busy) say.textContent = liked ? 'Dispatching a tiny standing ovation…' : 'Calling back the applause…';
      else if (liked && synced) say.textContent = 'A heart! The writers are doing a tiny victory lap.';
      else if (liked) say.textContent = 'A heart! We’ve pinned it to the office fridge (this device, technically).';
      else say.textContent = 'No pressure. Our editorial egos are surprisingly resilient.';
    }

    function paint() {
      btn.setAttribute('aria-pressed', liked ? 'true' : 'false');
      btn.setAttribute('aria-label', liked ? 'Unlike this article' : 'Like this article');
      btn.disabled = false;
      btn.classList.toggle('is-liked', liked);
      setMessage();

      if (toolbar && toolbarN) {
        if (count !== null) {
          toolbarN.textContent = String(count);
          toolbar.hidden = false;
          toolbar.setAttribute('aria-label', count + (count === 1 ? ' like. Jump to the like button.' : ' likes. Jump to the like button.'));
        } else {
          toolbar.hidden = true;
          toolbarN.textContent = '';
        }
      }
    }

    function jumpToLike() {
      box.scrollIntoView({ behavior: 'smooth', block: 'center' });
      try { btn.focus({ preventScroll: true }); } catch (e) { btn.focus(); }
    }
    if (toolbar) toolbar.addEventListener('click', jumpToLike);

    // The local interaction is available immediately, even if Apps Script is offline.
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
      var nextLiked = !liked;
      liked = nextLiked;
      writeStore(mineKey, liked ? '1' : null);
      btn.classList.add('is-pop');
      window.setTimeout(function () { btn.classList.remove('is-pop'); }, 260);

      if (count !== null) count = Math.max(0, count + (nextLiked ? 1 : -1));
      paint();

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
          // Keep the reader's local choice; never claim that the shared count updated.
          synced = false;
          say.textContent = 'Your heart is here. The applause counter is having a little lie-down.';
        })
        .then(function () {
          busy = false;
          paint();
          if (!synced) say.textContent = 'Your heart is here. The applause counter is having a little lie-down.';
        });
    });

    loadCount().catch(function () {
      // Keep the heart visible and usable. No placeholder or invented count.
      count = null;
      synced = false;
      paint();
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true });
  else init();
})();
