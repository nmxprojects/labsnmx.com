/* NMX Labs v30: compact likes for blog posts.
   GET  ?action=likes&slug=<slug> -> {ok:true, likes:<n>}
   POST action=like|unlike & slug & id -> {ok:true, likes:<n>, liked:<bool>}
   The toolbar count and the inline feedback control share this one state. */
(function () {
  'use strict';

  function init() {
    var box = document.querySelector('[data-likes]');
    var toolbar = null;
    var toolbarN = null;
    if (!box) {
      if (toolbar) toolbar.hidden = true;
      return;
    }

    var cfg = window.NMX_CFG || {};
    var backend = String(cfg.BACKEND_URL || '').trim();
    var ready = typeof window.NMX_backendReady === 'function' && window.NMX_backendReady();
    var slug = box.getAttribute('data-slug') || '';
    var btn = box.querySelector('[data-like-btn]');
    var say = box.querySelector('[data-like-say]');
    if (!slug || !btn || !say || !backend || !ready) {
      box.hidden = true;
      var unavailableToolbar = document.querySelector('[data-like-toolbar]');
      if (unavailableToolbar) unavailableToolbar.hidden = true;
      return;
    }

    var idKey = 'nmx_anon_id';
    var mineKey = 'nmx_liked_' + slug;
    var anon = readStore(idKey);
    if (!anon) {
      anon = 'a' + Math.random().toString(36).slice(2) + Date.now().toString(36);
      writeStore(idKey, anon);
    }

    var liked = readStore(mineKey) === '1';
    var count = null;
    var busy = false;

    function readStore(key) {
      try { return localStorage.getItem(key); } catch (e) { return null; }
    }
    function writeStore(key, value) {
      try {
        if (value === null) localStorage.removeItem(key);
        else localStorage.setItem(key, value);
      } catch (e) {}
    }
    function message() {
      if (count === null) return 'Give it a little heart if it helped.';
      if (liked) return 'Thanks for the love. Your heart has been counted.';
      if (count === 0) return 'Be the first to give this one a little love.';
      return 'Looks like this one has helped a few readers. Add your nod?';
    }
    function attachToolbar() {
      if (!toolbar || !document.contains(toolbar)) {
        toolbar = document.querySelector('[data-like-toolbar]');
        toolbarN = toolbar && toolbar.querySelector('[data-like-toolbar-n]');
      }
      if (toolbar && !toolbar.hasAttribute('data-like-bound')) {
        toolbar.setAttribute('data-like-bound', 'true');
        toolbar.addEventListener('click', function () {
          box.scrollIntoView({ behavior: 'smooth', block: 'center' });
          btn.focus({ preventScroll: true });
        });
      }
    }

    function paint() {
      attachToolbar();
      btn.setAttribute('aria-pressed', liked ? 'true' : 'false');
      btn.setAttribute('aria-label', liked ? 'Unlike this post' : 'Like this post');
      btn.disabled = busy || count === null;
      say.textContent = message();
      if (toolbarN) toolbarN.textContent = count === null ? '–' : String(count);
      if (toolbar) {
        toolbar.hidden = count === null;
        toolbar.setAttribute('aria-label', count + (count === 1 ? ' like. Jump to feedback' : ' likes. Jump to feedback'));
      }
    }

    function getCount() {
      return fetch(backend + '?action=likes&slug=' + encodeURIComponent(slug), { method: 'GET', credentials: 'omit' })
        .then(function (r) {
          if (!r.ok) throw new Error('Could not load likes');
          return r.json();
        })
        .then(function (d) {
          if (!d || d.ok !== true || typeof d.likes !== 'number') throw new Error('Invalid likes response');
          count = Math.max(0, d.likes);
          paint();
        });
    }

    // engage.js may add the toolbar after this script starts; watch for it.
    if (window.MutationObserver) {
      var toolbarObserver = new MutationObserver(function () {
        if (!toolbar || !document.contains(toolbar)) {
          attachToolbar();
          if (count !== null) paint();
        }
      });
      toolbarObserver.observe(document.documentElement, { childList: true, subtree: true });
      window.setTimeout(function () { toolbarObserver.disconnect(); }, 10000);
    }
    attachToolbar();

    btn.addEventListener('click', function () {
      if (busy || count === null) return;
      busy = true;
      var nextLiked = !liked;
      var previousCount = count;
      var previousLiked = liked;
      liked = nextLiked;
      count = Math.max(0, count + (nextLiked ? 1 : -1));
      paint();
      btn.classList.add('is-pop');
      window.setTimeout(function () { btn.classList.remove('is-pop'); }, 260);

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
          if (!r.ok) throw new Error('Could not save like');
          return r.json();
        })
        .then(function (d) {
          if (!d || d.ok !== true) throw new Error('Like was not saved');
          if (typeof d.likes === 'number') count = Math.max(0, d.likes);
          if (typeof d.liked === 'boolean') liked = d.liked;
          writeStore(mineKey, liked ? '1' : null);
          if (typeof window.NMX_track === 'function') {
            window.NMX_track(liked ? 'PostLike' : 'PostUnlike', { slug: slug });
          }
        })
        .catch(function () {
          liked = previousLiked;
          count = previousCount;
          say.textContent = 'That didn’t save. Please try once more.';
        })
        .then(function () {
          busy = false;
          paint();
        });
    });

    getCount().catch(function () {
      box.hidden = true;
      if (toolbar) toolbar.hidden = true;
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
