/* NMX Labs: newsletter sign-up units (site update v72, 11 Dec 2026). Loaded by nmx.js on every page except AMP.
   - Small NMX-branded cards that ask for an email in a few different, slightly cheeky ways, matched to what the reader
     is reading (Meta ads and growth, AI, branding and design, brand stories, lessons, news).
   - Where: inside a blog post (between sections, about half-way), after a lesson, on the Learn hub, under the news
     filters and after the homepage blog section. The existing "subscribe" boxes get a matching line too.
   - Same sign-up as the rest of the site: the Apps Script backend (Sheet, welcome email, one email when a new post
     goes live), with FormSubmit as the fallback. Nothing new is stored.
   - Never shown to someone who already subscribed in this browser; "Not now" hides the cards for 10 days.
   - Colour only as the site's one-family gradients (--g-orange, --g-green, --g-pink); no borders, no shadows. */
(function () {
  'use strict';
  var doc = document, path = location.pathname;
  if (window.NMX_SIGNUP_LOADED) return; window.NMX_SIGNUP_LOADED = true;
  if (/\/amp\/?$|^\/(dashboard|unsubscribe|privacy-policy|terms|play|tools|404)/.test(path)) return;

  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function read(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function store(k, v) { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch (e) {} }
  function sread(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }
  function sstore(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function track(name, params, standard) {
    try { if (typeof fbq === 'function') { standard ? fbq('track', name, params) : fbq('trackCustom', name, params); } } catch (e) {}
    try { if (typeof gtag === 'function') gtag('event', name.replace(/([a-z])([A-Z])/g, '$1_$2').toLowerCase(), params); } catch (e) {}
  }

  var SUBSCRIBED = read('nmx-subscribed') === '1';
  var snooze = +(read('nmx-sub-snooze') || 0), SNOOZED = snooze && Date.now() - snooze < 10 * 864e5;

  /* ---------------------------------------------------------------- the lines */
  // h = the headline, s = the promise (always true: one email when a new post goes live), b = the button.
  var SUBS = ['One email when a new post goes live. Unsubscribe in one tap.', 'New posts in your inbox the day they go live. No spam.',
              'One email per new post. Leave whenever you like.', 'Only when there’s something new to read. One tap to leave.'];
  var BTNS = ['Count me in', 'Send me the next one', 'Sign me up', 'Subscribe'];
  var LINES = {
    any: ['Smarter than refreshing our homepage.', 'Be the one in the meeting who already read it.', 'Your inbox called. It wants better reading.',
          'We write it. Your chai gets company.', 'Get it before it becomes a LinkedIn hot take.', 'We don’t do spam. We barely do sleep.'],
    o: ['Your CPM won’t fix itself. Our next post might.', 'Fewer wasted rupees, one email at a time.', 'Ad accounts are moody. We send the weather report.',
        'Read this before you boost that post.'],
    p: ['AI tools change weekly. We test them so you don’t have to.', 'Before you pay for the next AI tool, read what we found.',
        'The AI news that matters, minus the hype.', 'Prompts, tools and what actually works, in your inbox.'],
    y: ['Good brands are built slowly. Our emails are quick.', 'Kerning opinions, delivered.', 'Brand advice that fits in a chai break.',
        'Design news without the 40-slide deck.'],
    story: ['The campaigns everyone’s talking about, explained first.', 'Steal like a strategist. Legally, of course.',
            'Every big launch has a playbook. We read it for you.'],
    lesson: ['Class is out. Your inbox is still open.', 'Liked this lesson? The next post comes to you.', 'Homework done. Here’s the easy part.'],
    news: ['Marketing news, minus the noise.', 'Today’s marketing news, without opening 14 tabs.', 'The news that matters to marketers. Nothing else.']
  };
  // article:section / course -> colour family (orange = marketing, green = AI, pink = design) and topic pool
  var SECTION = { 'Meta ads': ['o', 'o'], 'Growth playbook': ['o', 'o'], 'Brand stories': ['o', 'story'], 'Global': ['o', 'story'],
                  'AI design': ['p', 'p'], 'Adobe': ['p', 'p'], 'Branding': ['y', 'y'], 'Design news': ['y', 'y'] };
  var COURSE = { 'meta-ads-small-budgets': 'o', 'found-in-ai-answers': 'p', 'brand-identity-weekend': 'y', 'creator-school': 'o' };

  function pick(arr, key) {                                   // a different line from last time on this tab
    var last = sread('nxs-' + key), i = Math.floor(Math.random() * arr.length);
    if (arr.length > 1 && String(i) === last) i = (i + 1) % arr.length;
    sstore('nxs-' + key, String(i)); return { i: i, t: arr[i] };
  }
  function lineFor(pool) {
    var own = LINES[pool] || [], mix = own.length && Math.random() < 0.7 ? own : LINES.any;   // mostly on-topic, sometimes general
    var h = pick(mix, pool + (mix === LINES.any ? '-any' : ''));
    return { h: h.t, id: (mix === LINES.any ? 'any' : pool) + h.i, s: pick(SUBS, 's').t, b: pick(BTNS, 'b').t };
  }

  /* ---------------------------------------------------------------- styles */
  var CSS = '.nxs{position:relative;border-radius:18px;padding:20px 22px 18px;margin:30px 0;background:var(--g-plain,#f4f3f1);color:#000F52;font-family:Inter,system-ui,sans-serif;line-height:1.45;overflow:hidden}' +
    '.nxs--o{background:var(--g-orange,#fde3cc)}.nxs--p{background:var(--g-green,#dcefdc)}.nxs--y{background:var(--g-pink,#fcecec)}' +
    '.nxs-top{display:flex;align-items:center;gap:10px;margin:0 0 10px;font-size:12px;letter-spacing:.02em}' +
    '.nxs-mark{font-family:Liliana,Inter,sans-serif;font-size:17px;font-weight:500;color:#000F52;letter-spacing:0}' +
    '.nxs-tag{font-weight:500;color:rgba(0,15,82,.62);padding:2px 9px;border-radius:99px;background:rgba(255,255,255,.55)}' +
    '.nxs-x{margin-left:auto;border:0;background:transparent;color:rgba(0,15,82,.55);font:500 12px Inter,system-ui,sans-serif;cursor:pointer;padding:4px 2px}' +
    '.nxs-x:hover{color:#000F52;text-decoration:underline}' +
    '.nxs-h{font-family:Liliana,Inter,sans-serif;font-weight:500;font-size:clamp(21px,2.6vw,27px);line-height:1.15;margin:0 0 6px;color:#000F52;max-width:30ch}' +
    '.nxs-s{margin:0 0 14px;font-size:14px;color:rgba(0,15,82,.72);max-width:52ch}' +
    '.nxs-f{display:flex;gap:8px;flex-wrap:wrap;margin:0}' +
    '.nxs-f input[type=email]{flex:1 1 220px;min-width:0;border:0;outline:0;border-radius:12px;padding:12px 14px;font:400 15px Inter,system-ui,sans-serif;background:rgba(255,255,255,.82);color:#14141a}' +
    '.nxs-f input[type=email]:focus{background:#fff;box-shadow:0 0 0 2px rgba(0,15,82,.35)}' +
    '.nxs-f button{border:0;border-radius:12px;padding:12px 18px;font:500 15px Inter,system-ui,sans-serif;background:#000F52;color:#fff;cursor:pointer;white-space:nowrap}' +
    '.nxs-f button:hover{background:#0b1d6e}.nxs-f button[disabled]{opacity:.6;cursor:default}' +
    '.nxs-n{margin:8px 0 0;font-size:13px;color:rgba(0,15,82,.75);min-height:1px}.nxs-n:empty{display:none}.nxs-n a{color:#000F52}' +
    '.nxs-fine{margin:8px 0 0;font-size:12px;color:rgba(0,15,82,.55)}.nxs-fine a,.nxs-n a{color:inherit;text-decoration-color:currentColor}' +
    '.nxs--slim{padding:14px 18px;margin:0 0 18px}.nxs--slim .nxs-top{display:none}' +
    '.nxs--slim .nxs-row{display:flex;align-items:center;gap:16px;flex-wrap:wrap}.nxs--slim .nxs-h{font-size:20px;margin:0;flex:1 1 260px}' +
    '.nxs--slim .nxs-s{display:none}.nxs--slim .nxs-f{flex:1 1 320px}' +
    '.nxs.done .nxs-f,.nxs.done .nxs-s,.nxs.done .nxs-fine{display:none}' +
    '.nxs .sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}' +
    '.nxs .hp{position:absolute;left:-9999px}' +
    '[data-theme="dark"] .nxs{--g-orange:radial-gradient(33% 40% at 43% 51%,rgba(235,132,70,.38),rgba(235,132,70,0)),radial-gradient(29% 35% at 35% 60%,rgba(222,182,80,.24),rgba(222,182,80,0)),radial-gradient(45% 128% at 46% -28%,rgba(200,118,108,.2),rgba(200,118,108,0)),linear-gradient(90deg,#27211a,#2a2119 40%,#251e1c 70%,#1f1d1c);--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-green:radial-gradient(51% 56% at 51% 61%,rgba(96,160,98,.34),rgba(96,160,98,0)),radial-gradient(41% 95% at 96% 0%,rgba(176,180,96,.2),rgba(176,180,96,0)),linear-gradient(180deg,#1d221f,#1b241d 50%,#1e231e);--g-orange:radial-gradient(33% 40% at 43% 51%,rgba(235,132,70,.38),rgba(235,132,70,0)),radial-gradient(29% 35% at 35% 60%,rgba(222,182,80,.24),rgba(222,182,80,0)),radial-gradient(45% 128% at 46% -28%,rgba(200,118,108,.2),rgba(200,118,108,0)),linear-gradient(90deg,#27211a,#2a2119 40%,#251e1c 70%,#1f1d1c);--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a}' +
    '[data-theme="dark"] .nxs{color:#e9ecff}[data-theme="dark"] .nxs-mark,[data-theme="dark"] .nxs-h{color:#eef0ff}' +
    '[data-theme="dark"] .nxs-tag{background:rgba(255,255,255,.08);color:rgba(238,240,255,.7)}[data-theme="dark"] .nxs-s,[data-theme="dark"] .nxs-n,[data-theme="dark"] .nxs-fine,[data-theme="dark"] .nxs-x{color:rgba(238,240,255,.7)}' +
    '[data-theme="dark"] .nxs-n a{color:#eef0ff}[data-theme="dark"] .nxs-f input[type=email]{background:rgba(255,255,255,.1);color:#f2f2f5}' +
    '[data-theme="dark"] .nxs-f button{background:#e9ecff;color:#000F52}' +
    '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .nxs{--g-orange:radial-gradient(33% 40% at 43% 51%,rgba(235,132,70,.38),rgba(235,132,70,0)),radial-gradient(29% 35% at 35% 60%,rgba(222,182,80,.24),rgba(222,182,80,0)),radial-gradient(45% 128% at 46% -28%,rgba(200,118,108,.2),rgba(200,118,108,0)),linear-gradient(90deg,#27211a,#2a2119 40%,#251e1c 70%,#1f1d1c);--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-green:radial-gradient(51% 56% at 51% 61%,rgba(96,160,98,.34),rgba(96,160,98,0)),radial-gradient(41% 95% at 96% 0%,rgba(176,180,96,.2),rgba(176,180,96,0)),linear-gradient(180deg,#1d221f,#1b241d 50%,#1e231e);--g-orange:radial-gradient(33% 40% at 43% 51%,rgba(235,132,70,.38),rgba(235,132,70,0)),radial-gradient(29% 35% at 35% 60%,rgba(222,182,80,.24),rgba(222,182,80,0)),radial-gradient(45% 128% at 46% -28%,rgba(200,118,108,.2),rgba(200,118,108,0)),linear-gradient(90deg,#27211a,#2a2119 40%,#251e1c 70%,#1f1d1c);--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a}:root:not([data-theme="light"]) .nxs-tag{background:rgba(255,255,255,.08);color:rgba(238,240,255,.7)}:root:not([data-theme="light"]) .nxs-x,:root:not([data-theme="light"]) .nxs-n,:root:not([data-theme="light"]) .nxs-n a{color:rgba(238,240,255,.75)}:root:not([data-theme="light"]) .nxs-h,:root:not([data-theme="light"]) .nxs-mark{color:#eef0ff}:root:not([data-theme="light"]) .nxs{color:#e9ecff}' +
    ':root:not([data-theme="light"]) .nxs-s,:root:not([data-theme="light"]) .nxs-fine{color:rgba(238,240,255,.7)}:root:not([data-theme="light"]) .nxs-f input[type=email]{background:rgba(255,255,255,.1);color:#f2f2f5}' +
    ':root:not([data-theme="light"]) .nxs-f button{background:#e9ecff;color:#000F52}}' +
    '@media (max-width:560px){.nxs{padding:18px 16px 16px;border-radius:16px}.nxs-f button{flex:1 1 100%}}';
  function addCss() { if ($('#nxs-css')) return; var st = doc.createElement('style'); st.id = 'nxs-css'; st.textContent = CSS; doc.head.appendChild(st); }

  /* ---------------------------------------------------------------- the card */
  var N = 0;
  function card(tone, pool, where, slim) {
    var L = lineFor(pool), id = 'nxsE' + (++N), el = doc.createElement('aside');
    el.className = 'nxs nxs--' + tone + (slim ? ' nxs--slim' : '');
    el.setAttribute('aria-label', 'Get new NMX Labs posts by email');
    el.setAttribute('data-nxs', where); el.setAttribute('data-nxs-line', L.id);
    var form = '<form class="nxs-f" novalidate><label class="sr-only" for="' + id + '">Email address</label>' +
      '<input id="' + id + '" name="email" type="email" inputmode="email" autocomplete="email" placeholder="you@company.com" required>' +
      '<input class="hp" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">' +
      '<button type="submit">' + esc(L.b) + '</button></form>';
    el.innerHTML = slim
      ? '<div class="nxs-row"><p class="nxs-h">' + esc(L.h) + '</p>' + form + '</div><p class="nxs-n" role="status" aria-live="polite"></p>'
      : '<div class="nxs-top"><span class="nxs-mark">nmx labs</span><span class="nxs-tag">Newsletter</span><button type="button" class="nxs-x" data-nxs-x>Not now</button></div>' +
        '<p class="nxs-h">' + esc(L.h) + '</p><p class="nxs-s">' + esc(L.s) + '</p>' + form +
        '<p class="nxs-n" role="status" aria-live="polite"></p><p class="nxs-fine">We use your email only to send new posts. <a href="/privacy-policy/">Privacy policy</a></p>';
    return el;
  }
  function seen(el) {                                          // count a view once, when half of it is on screen
    if (!('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { io.disconnect(); track('SignupCardView', { where: el.getAttribute('data-nxs'), line: el.getAttribute('data-nxs-line'), page_path: path }); } });
    }, { threshold: 0.5 });
    io.observe(el);
  }

  /* ---------------------------------------------------------------- sign up (same routes as nmx.js) */
  function cfg() { return window.NMX_CFG || {}; }
  function backendReady() { return typeof window.NMX_backendReady === 'function' ? window.NMX_backendReady() : /\/exec$/.test(String(cfg().BACKEND_URL || '')); }
  function viaBackend(email) {
    return fetch(cfg().BACKEND_URL, { method: 'POST', body: new URLSearchParams({ action: 'subscribe', email: email, source: path, v: cfg().BACKEND_VERSION || '' }) })
      .then(function (r) { return r.json(); }).then(function (d) { if (!d || !d.ok) throw new Error((d && d.error) || 'backend'); return d; });
  }
  function viaInbox(email) {
    var to = cfg().FALLBACK_INBOX; if (!to) return Promise.reject(new Error('no inbox'));
    return fetch('https://formsubmit.co/ajax/' + encodeURIComponent(to), {
      method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify({ email: email, page: location.href, _subject: 'New NMX Labs blog subscriber', _template: 'table' })
    }).then(function (r) { return r.json(); }).then(function (d) { if (!d || String(d.success) !== 'true') throw new Error('inbox'); return { ok: true, already: false }; });
  }
  function thanks(already) {
    $$('.nxs').forEach(function (u) {
      u.classList.add('done');
      var n = $('.nxs-n', u); if (n) n.innerHTML = esc(already ? 'You’re already on the list. Nice.' : 'You’re in. Watch your inbox for a welcome note.') +
        ' <a href="/unsubscribe/">Unsubscribe</a>';
    });
    $$('.subscribe').forEach(function (b) {                     // the site's own boxes on this page
      b.classList.add('done'); var n = $('.sub-note', b); if (n) n.textContent = 'You’re subscribed. New posts land in your inbox.';
    });
  }
  doc.addEventListener('submit', function (e) {
    var f = e.target; if (!f.classList || !f.classList.contains('nxs-f')) return;
    e.preventDefault();
    var unit = f.closest('.nxs'), note = $('.nxs-n', unit), btn = $('button', f), email = (f.email.value || '').trim();
    if (f._honey && f._honey.value) return;
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { note.textContent = 'That email looks off. Try name@example.com.'; f.email.focus(); return; }
    btn.disabled = true; note.textContent = 'Signing you up…';
    var run = backendReady() ? viaBackend(email).catch(function () { return viaInbox(email); }) : viaInbox(email);
    run.then(function (d) {
        store('nmx-subscribed', '1'); store('nmx-sub-email', email); thanks(d && d.already);
        var p = { source: path, where: unit.getAttribute('data-nxs'), line: unit.getAttribute('data-nxs-line'), returning: !!(d && d.already) };
        track('Lead', { content_name: 'Blog newsletter', content_category: 'subscribe' }, true);
        track('BlogSubscribe', p); track('SignupCardSubscribe', p);
      })
      .catch(function () { note.textContent = 'That didn’t go through. Try again in a minute.'; })
      .then(function () { btn.disabled = false; });
  });
  doc.addEventListener('click', function (e) {
    var x = e.target.closest && e.target.closest('[data-nxs-x]'); if (!x) return;
    store('nmx-sub-snooze', String(Date.now()));
    var u = x.closest('.nxs'); track('SignupCardDismiss', { where: u.getAttribute('data-nxs'), line: u.getAttribute('data-nxs-line') });
    $$('.nxs').forEach(function (k) { if (k.parentNode) k.parentNode.removeChild(k); });
  });

  /* ---------------------------------------------------------------- the site's own boxes: a matching line */
  function retitle(tone, pool) {
    $$('.subscribe').forEach(function (b) {
      if (b.classList.contains('done') || b.getAttribute('data-nxs-ok')) return;
      var h = $('h2', b), p = h && h.nextElementSibling; if (!h) return;
      var L = lineFor(pool); h.textContent = L.h; if (p && p.tagName === 'P') p.textContent = L.s;
      b.setAttribute('data-nxs-ok', '1');
    });
  }

  /* ---------------------------------------------------------------- where the cards go */
  function meta(p) { var m = $('meta[property="' + p + '"]'); return m ? m.getAttribute('content') || '' : ''; }
  function inPost() {
    var prose = $('#article .prose') || $('article .prose'); if (!prose) return null;
    var lesson = $('#article[data-lesson]');
    if (lesson) {
      var c = '', a = $('#article') || doc;                     // the course this lesson belongs to: its link inside the lesson
      Object.keys(COURSE).forEach(function (k) { if (!c && a.querySelector('a[href="/learn/' + k + '/"]')) c = k; });
      return { kind: 'lesson', tone: COURSE[c] || 'o', pool: 'lesson', prose: prose };
    }
    var sec = SECTION[meta('article:section')] || ['o', 'any'];
    return { kind: 'post', tone: sec[0], pool: sec[1], prose: prose };
  }
  function midPoint(prose) {                                    // a section break near the middle, never in the first 3 blocks
    var kids = Array.prototype.slice.call(prose.children).filter(function (k) { return !/^(SCRIPT|STYLE)$/.test(k.tagName); });
    if (kids.length < 7) return null;
    var mid = kids.length / 2, best = null, bd = 1e9;
    kids.forEach(function (k, i) { if (i >= 3 && i <= kids.length - 3 && k.tagName === 'H2') { var d = Math.abs(i - mid); if (d < bd) { bd = d; best = k; } } });
    if (best) return best;
    var p = kids[Math.round(mid)]; return p && p.tagName === 'P' ? p.nextElementSibling : null;
  }
  function place() {
    if (SUBSCRIBED) return;
    var ctx = inPost(), units = [];
    if (ctx && ctx.kind === 'post') {
      retitle(ctx.tone, ctx.pool);
      if (!SNOOZED) { var at = midPoint(ctx.prose); if (at) { var u = card(ctx.tone, ctx.pool, 'post-middle'); ctx.prose.insertBefore(u, at); units.push(u); } }
    } else if (ctx && ctx.kind === 'lesson') {
      if (!SNOOZED) { var u2 = card(ctx.tone, 'lesson', 'lesson-end'); var pw = ctx.prose.getBoundingClientRect().width;
        if (pw > 300) { u2.style.maxWidth = Math.round(pw) + 'px'; u2.style.marginLeft = 'auto'; u2.style.marginRight = 'auto'; }   // same width as the lesson text
        ctx.prose.parentNode.insertBefore(u2, ctx.prose.nextSibling); units.push(u2); }
    } else if (/^\/learn\/?$/.test(path)) {
      var course = $('section.course'); if (course && !SNOOZED) { var u3 = card('p', 'lesson', 'learn-hub'); course.parentNode.insertBefore(u3, course.nextSibling); units.push(u3); }
    } else if (/^\/news\/?$/.test(path)) {
      var chips = $('.nb-chips'); if (chips && !SNOOZED) { var u4 = card('o', 'news', 'news-top', true); chips.parentNode.insertBefore(u4, chips.nextSibling); units.push(u4); }
    } else if (path === '/' || path === '/index.html') {
      var blog = $('#blog'); if (blog && !SNOOZED) { var u5 = card('y', 'any', 'home-blog'); u5.style.maxWidth = '760px'; u5.style.margin = '28px auto'; blog.parentNode.insertBefore(u5, blog.nextSibling); units.push(u5); }
    } else if (/^\/blog\//.test(path)) {
      retitle(/meta-ads|growth/.test(path) ? 'o' : /ai-design|adobe/.test(path) ? 'p' : /branding|design-news/.test(path) ? 'y' : 'o',
              /meta-ads|growth/.test(path) ? 'o' : /ai-design|adobe/.test(path) ? 'p' : /branding|design-news/.test(path) ? 'y' : /brand-stories|global/.test(path) ? 'story' : 'any');
    }
    if (units.length) { addCss(); units.forEach(seen); }
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', place); else place();
  window.NMX_SIGNUP = { lines: LINES, place: place };
})();
