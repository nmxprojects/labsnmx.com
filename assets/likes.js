/* NMX Labs article likes. v131 (25 Dec 2026): the block sits where the reading ends (assets/after.js moves it there), says plainly what a
   heart is for, tells the page when one is given (nmx:heart), and shows the count from five hearts up.
   v34: an SVG heart that fills, the count inside the button, and a burst on like.
   v33:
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
    var headText = heading ? heading.textContent : '';
    if (/earn its keep/i.test(headText)) headText = 'Was this worth your time?';   // v131: older posts carry the first wording
    var FEW = 5;                                                                    // v131: "1" beside a heart puts people off; five and more is company
    if (!slug || !btn || !say) return;
    // Remove the old inline dash/count placeholder from v29 markup, if present.
    var legacyCount = btn.querySelector('[data-like-n], .like-n');
    if (legacyCount) legacyCount.remove();
    box.setAttribute('data-nmx-likes-ready', '1');

    // v34: the heart, the burst and the count are built here, so every published post gets them
    // without its markup changing.
    var heart = btn.querySelector('.like-heart');
    if (!heart) { heart = document.createElement('span'); heart.className = 'like-heart'; heart.setAttribute('aria-hidden', 'true'); btn.insertBefore(heart, btn.firstChild); }
    var HEART = 'M12 20.6s-7.6-4.6-9.4-9.3C1.4 8.1 3.4 4.6 6.9 4.6c2.1 0 3.6 1.2 5.1 3 1.5-1.8 3-3 5.1-3 3.5 0 5.5 3.5 4.3 6.7-1.8 4.7-9.4 9.3-9.4 9.3z';
    var COLORS = ['#d8405a', '#ffc530', '#ff5a2b', '#ff8fb1', '#d8405a', '#7f9471'];
    var sparks = '';
    for (var k = 0; k < 12; k++) sparks += '<i style="--a:' + (k * 30) + 'deg;--c:' + COLORS[k % COLORS.length] + ';--d:' + (k % 2 ? -34 : -50) + 'px"></i>';
    heart.innerHTML = '<svg viewBox="0 0 24 24"><path class="lh-fill" d="' + HEART + '"/><path class="lh-line" d="' + HEART + '"/></svg><span class="like-burst"><b></b>' + sparks + '</span>';
    var countEl = btn.querySelector('.like-count');
    if (!countEl) { countEl = document.createElement('span'); countEl.className = 'like-count'; btn.appendChild(countEl); }
    if (!label) { label = document.createElement('span'); label.className = 'like-btn-label'; btn.insertBefore(label, countEl); }   // v36: older posts had no label
    var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    function burst() {
      if (reduce) return;
      btn.classList.remove('is-burst'); void btn.offsetWidth; btn.classList.add('is-burst');
      window.setTimeout(function () { btn.classList.remove('is-burst'); }, 800);
      if (navigator.vibrate) { try { navigator.vibrate(12); } catch (e) {} }
    }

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
      var th = toolbar.querySelector('.nx-like-toolbar-heart');                 // v36: the same filled heart as the button
      if (th && !th.querySelector('svg')) th.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="lh-fill" d="' + HEART + '"/></svg>';
      toolbar.hidden = false;
      if (count !== null && count >= FEW) {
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
      if (label) label.textContent = liked ? 'Thank you' : 'Give it a heart';
      if (countEl) countEl.textContent = count !== null && count >= FEW ? '\u00b7 ' + count : '';
      if (heading) { heading.hidden = false; heading.textContent = liked ? 'Good. We’ll write more like this.' : headText; }   // v34: no layout jump
      if (liked) {
        say.textContent = syncError
          ? 'Your heart is saved here. The tally is still catching up.'
          : 'It tells us what to write next.';
      } else {
        say.textContent = 'It tells us what to write next.';
      }
      toolbarPaint();
      try { document.dispatchEvent(new CustomEvent('nmx:heart', { detail: { on: liked, tap: tapped } })); } catch (e) {}
    }
    var tapped = false;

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
      if (countEl) countEl.textContent = count !== null && count >= FEW ? '\u00b7 ' + count : '';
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
      window.setTimeout(function () { btn.classList.remove('is-pop'); }, 460);
      if (nextLiked) burst();
      syncError = false;
      tapped = true; paint(); tapped = false;

      // Never wait for Apps Script to update the interface.
      postDesiredState(nextLiked);
    });

    // If a previous write failed, retry the reader's latest choice in the background.
    var pending = readStore(pendingKey);
    if (ready && pending !== null) postDesiredState(pending === '1');
    loadCount();
  }

  function start() {
    init();
    if (window.NMX_AFTER || document.querySelector('script[src*="/assets/after.js"]')) return;   // v131: the end of the post
    var s = document.createElement('script'); s.src = '/assets/after.js'; document.body.appendChild(s);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
})();
