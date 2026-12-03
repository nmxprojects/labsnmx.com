/* NMX Labs article likes, v33.
   Instant local response; server writes run asynchronously. A cached count paints
   immediately on repeat visits, then silently refreshes from Apps Script. */
(function () {
  'use strict';

  function readStore(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }
  function writeStore(key, value) {
    try {
      if (value === null) localStorage.removeItem(key);
      else localStorage.setItem(key, String(value));
    } catch (e) {}
  }
  function validCount(value) {
    var n = Number(value);
    return value !== null && value !== '' && isFinite(n) && n >= 0 ? Math.floor(n) : null;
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
    var heading = box.querySelector('.likes-h');
    if (!slug || !btn || !say) return;
    // Remove the old inline dash/count placeholder from v29 markup, if present.
    var legacyCount = btn.querySelector('[data-like-n], .like-n');
    if (legacyCount) legacyCount.remove();
    box.setAttribute('data-nmx-likes-ready', '1');

    var idKey = 'nmx_anon_id';
    var anon = readStore(idKey);
    if (!anon) {
      anon = 'a' + Math.random().toString(36).slice(2) + Date.now().toString(36);
      writeStore(idKey, anon);
    }

    var mineKey = 'nmx_liked_' + slug;
    var countKey = 'nmx_like_count_' + slug;
    var pendingKey = 'nmx_like_pending_' + slug;
    var liked = readStore(mineKey) === '1';
    var count = validCount(readStore(countKey));
    var inFlight = false;
    var pendingState = null;
    var syncError = false;

    function toolbarPaint() {
      var toolbar = document.querySelector('[data-like-toolbar]');
      if (!toolbar) return;
      var n = toolbar.querySelector('[data-like-toolbar-n]');
      var text = toolbar.querySelector('.nx-like-toolbar-label');
      toolbar.hidden = false;
      if (count !== null) {
        if (n) n.textContent = String(count);
        if (text) text.textContent = count === 1 ? 'like' : 'likes';
        toolbar.setAttribute('aria-label', count + (count === 1 ? ' like. Jump to the like button.' : ' likes. Jump to the like button.'));
      } else {
        if (n) n.textContent = '';
        if (text) text.textContent = 'Like';
        toolbar.setAttribute('aria-label', 'Like this article. Jump to the like button.');
      }
    }

    function paint() {
      box.classList.toggle('is-liked', liked);
      btn.setAttribute('aria-pressed', liked ? 'true' : 'false');
      btn.setAttribute('aria-label', liked ? 'Unlike this article' : 'Like this article');
      btn.classList.toggle('is-liked', liked);
      btn.disabled = false;
      if (label) label.textContent = liked ? '' : 'Give it a tiny heart';
      if (heading) heading.hidden = liked;
      if (liked) {
        say.textContent = syncError
          ? 'Your heart is saved here. The tally is still catching up.'
          : 'A heart! The writers are doing a tiny victory lap.';
      } else {
        say.textContent = 'No pressure. Our editorial egos are surprisingly resilient.';
      }
      toolbarPaint();
    }

    window.NMX_LIKES_REFRESH_TOOLBAR = toolbarPaint;

    function jumpToLike() {
      box.scrollIntoView({ behavior: 'smooth', block: 'center' });
      try { btn.focus({ preventScroll: true }); } catch (e) { btn.focus(); }
    }
    document.addEventListener('click', function (event) {
      var action = event.target.closest && event.target.closest('[data-like-toolbar]');
      if (action) { event.preventDefault(); jumpToLike(); }
    });

    // Paint from local storage before making any network request.
    paint();

    function saveCount(n) {
      count = validCount(n);
      if (count !== null) writeStore(countKey, count);
      toolbarPaint();
    }

    function postDesiredState(state) {
      if (!ready) return;
      if (inFlight) { pendingState = state; return; }
      inFlight = true;
      var sentState = state;
      fetch(backend, {
        method: 'POST',
        body: new URLSearchParams({
          action: sentState ? 'like' : 'unlike',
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
          if (typeof data.likes === 'number') saveCount(data.likes);
          syncError = false;
          writeStore(pendingKey, null);
          if (typeof window.NMX_track === 'function') window.NMX_track(sentState ? 'PostLike' : 'PostUnlike', { slug: slug });
        })
        .catch(function () {
          syncError = true;
          writeStore(pendingKey, liked ? '1' : '0');
        })
        .then(function () {
          inFlight = false;
          paint();
          if (pendingState !== null) {
            var next = pendingState;
            pendingState = null;
            if (next !== sentState) postDesiredState(next);
          }
        });
    }

    function loadCount() {
      if (!ready) return;
      fetch(backend + '?action=likes&slug=' + encodeURIComponent(slug), {
        method: 'GET', credentials: 'omit', cache: 'no-store'
      })
        .then(function (r) { if (!r.ok) throw new Error('Likes request failed'); return r.json(); })
        .then(function (data) {
          if (!data || data.ok !== true || typeof data.likes !== 'number' || !isFinite(data.likes)) throw new Error('Invalid likes response');
          saveCount(data.likes);
          syncError = false;
          paint();
        })
        .catch(function () { toolbarPaint(); });
    }

    btn.addEventListener('click', function () {
      var nextLiked = !liked;
      liked = nextLiked;
      writeStore(mineKey, liked ? '1' : null);
      writeStore(pendingKey, liked ? '1' : '0');

      // Update the visible count optimistically. The backend response reconciles it.
      if (count !== null) saveCount(Math.max(0, count + (nextLiked ? 1 : -1)));
      btn.classList.add('is-pop');
      window.setTimeout(function () { btn.classList.remove('is-pop'); }, 260);
      syncError = false;
      paint();

      // Never wait for Apps Script to update the interface.
      postDesiredState(nextLiked);
    });

    // If a previous write failed, retry the reader's latest choice in the background.
    var pending = readStore(pendingKey);
    if (ready && pending !== null) postDesiredState(pending === '1');
    loadCount();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true });
  else init();
})();
