/* NMX Labs v135, v138, v143, v145, v148, v149: two passes. The Workshop pass (email, name, phone; "studio pass" until v144) opens every lesson (learn-shop.js). The Master
   Key opens the premium courses; somebody earns it on /learn/premium-pass/ (assets/premium-pass.js).
   v145: a request that fails for a reason of ours is sent again by itself, twice. If the desk still doesn't answer, the details go in with the enquiries
   and the lessons open here, so nobody stands before a closed door at the last step.
   v143: the form asks for the email first. If we know it, the lessons open at once and nothing else is asked. The backend (Code-Blog v52) then gives a
   second key that shows no name and no number. With an older backend everything works as before: one pass, and it opens the premium courses too.
   v144: the address is checked with a six-digit code (Code-Blog v53). With an older backend that step is left out.
   The premium lessons aren't in this website's files. They come from the backend against a pass, one course at a time.
   This browser keeps: the pass, the first name and the last two digits (localStorage), finished lessons, and the open course (sessionStorage).
   v138: nobody stands before a closed door. If the backend doesn't know the pass yet, the details go in with the enquiries, the lessons open in
   this browser, and the pass itself is asked for again, quietly, on the next visit. */
(function () {
  'use strict';
  var doc = document, KEY = 'nmx-studio-pass', BY = 'nmx-by', DONE = 'nmx-prem-done', WAIT = 'nmx-pass-wait', CODE = 'nmx-code', root_ = doc.documentElement;
  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function load(k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } }
  function save(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function track(n, p) { try { if (window.nmxTrack) window.nmxTrack(n, p || {}); } catch (e) {} }
  function count(t, d) { try { if (window.nmxEvent) window.nmxEvent(t, d); } catch (e) {} }
  function tell(type, more) { var d = { type: type }; for (var k in more || {}) d[k] = more[k]; dispatchEvent(new CustomEvent('nmx-pass', { detail: d })); }
  var mem = null, pass = function () { return mem || (mem = load(KEY, null)); };
  function setPass(p) { mem = p; save(KEY, p); }
  function prem() { var p = pass(); return !!(p && p.t && p.q !== 0); }                 // 0 = studio pass only; not set = a pass from before 28 December 2026, which keeps the premium courses
  /* v148: five finished lessons turn the grey pass blue. The studio counts (Code-Blog v56); this browser only shows the count */
  var NEED = 5; function count_() { var p = pass() || {}, n = 0, d = load(DONE, {}).path || {}; for (var k in d) n++; return Math.max(p.d || 0, n); }
  function marks_() { if (window.NMXRoom && window.NMXRoom.marks && pass() && pass().t && !prem()) window.NMXRoom.marks(Math.min(count_(), NEED), NEED); }
  function did(slug) { api({ action: 'learn_done', pass: pass().t, course: 'path', lesson: slug }).then(function (r) { var p = pass(); if (!r || !r.ok || !p || !r.need) return; NEED = r.need; p.d = r.done; if (r.premium && !prem()) { p.q = 1; setPass(p); show(false, 'five'); if (window.NMXRoom) window.NMXRoom.blue(p.f || p.n || ''); return; } setPass(p); if (prem()) return; marks_(); if (window.NMXRoom) window.NMXRoom.stamp(r.done, r.need); }).catch(function () {}); }
  function level(r) { return r && r.premium === false ? 0 : r && r.premium === true ? 1 : undefined; }
  window.NMXPass = { count: count_, has: function () { return !!(pass() && pass().t); }, premium: prem, get: pass, set: function (k, v) { var p = pass(); if (!p) return; p[k] = v; setPass(p); }, api: function (o) { return api(o); }, show: function () { show(true); } };
  /* v149: a shared pass is counted when somebody really looks at the page: only that it was opened, and whether from Instagram, LinkedIn or elsewhere. Once per browser, and never for the person whose pass it is */
  var came = ''; function seen_() {
    if (!came || (pass() || {}).c === came || load('nmx-seen', '') === came) return; var r = document.referrer || '', u = navigator.userAgent || '', from = /instagram/i.test(u) || /^https?:\/\/([\w-]+\.)*instagram\.com\//i.test(r) ? 'instagram' : /linkedinapp/i.test(u) || /^https?:\/\/(([\w-]+\.)*linkedin\.com|lnkd\.in)\//i.test(r) || /^android-app:\/\/com\.linkedin/i.test(r) ? 'linkedin' : '', sent = 0;
    function go() { if (sent || doc.hidden) return; sent = 1; api({ action: 'learn_seen', by: came, from: from, pass: (pass() || {}).t || '' }).then(function (x) { if (x && x.ok) save('nmx-seen', came); }).catch(function () {}); }
    var id = setTimeout(go, 5000); ['pointerdown', 'scroll', 'keydown', 'touchstart'].forEach(function (k) { addEventListener(k, function f() { removeEventListener(k, f); clearTimeout(id); setTimeout(go, 900); }, { passive: true }); }); doc.addEventListener('visibilitychange', function () { if (!doc.hidden) setTimeout(go, 1500); });
  }
  // a personal link: labsnmx.com/learn/pass/?by=n1234567. Kept until the pass is made, so the friend may look around first
  (function () { var m = /[?&]by=(n[a-f0-9]{7})(&|$)/.exec(location.search); if (!m) return; if (!pass()) save(BY, m[1]); came = m[1]; var q = location.search.replace(/([?&])by=n[a-f0-9]{7}(&|$)/, function (x, a, b) { return b ? a : ''; }); try { history.replaceState(null, '', location.pathname + q + location.hash); } catch (e) {} })();
  function api(o) {
    var u = (window.NMX_CFG || {}).BACKEND_URL || ''; if (!/\/exec$/.test(u)) return Promise.reject(new Error('off'));
    var c = window.AbortController ? new AbortController() : null, t = setTimeout(function () { if (c) c.abort(); }, 30000);
    return fetch(u, { method: 'POST', body: new URLSearchParams(o), signal: c ? c.signal : undefined }).then(function (r) { return r.json(); }).then(function (d) { clearTimeout(t); return d || {}; }, function (e) { clearTimeout(t); throw e; });
  }
  /* what the backend may say on purpose; everything else is our problem, and worth another try */
  var SAID = /^(email|phone|name|agree|busy|ticket|mail|wrong|old|code|premium|pass|course|lesson|key|post|used|Unknown action)$/;
  function sure(o, n, wait) { return api(o).then(function (r) { if (r.ok || SAID.test(r.error || '') || !n) return r; return new Promise(function (go) { setTimeout(go, wait || 2200); }).then(function () { return sure(o, n - 1, 4500); }); }); }
  function code_(r) { return r && r.why ? ' (' + r.why + ')' : ''; }
  /* the pass turns once before the door opens (assets/pass-room.js) */
  function turn(f, then) { var g = f && f.closest && f.closest('.psc'); if (window.NMXRoom && g) window.NMXRoom.turn(g).then(then, then); else then(); }
  var NOT_YET = 'The pass desk isn’t answering right now. What you typed is still here; please try again in a minute.', OFFLINE = 'We couldn’t reach the studio. Check your connection and try again; what you typed is still here.', LATER = 'Every lesson is open in this browser.', OPENED = 'Every lesson is open.', ALL = 'Every lesson is open, and so are the premium courses.';

  /* ---------------- everything on the page that shows the pass */
  function show(now, by) {
    var p = pass(), on = !!(p && (p.t || p.l && !main)); $$('[data-pass-ask]').forEach(function (e) { e.hidden = on; }); $$('[data-pass-done]').forEach(function (e) { e.hidden = !on; });
    if (on) { $$('[data-pass-hello]').forEach(function (e) { e.textContent = p.n ? 'Welcome in, ' + p.n : 'Welcome in'; }); face({ name: p.f || p.n, email: true, phone: p.p || '' }); $$('[data-pass-text]').forEach(function (e) { if (!p.t || !e.getAttribute('data-said')) e.textContent = !p.t ? LATER : prem() ? ALL : OPENED; }); $$('[data-pass-done] ul').forEach(function (e) { e.hidden = !prem(); }); $$('[data-prem-ask]').forEach(function (e) { e.hidden = !p.t || prem(); }); var b = $('[data-open-btn]'); if (b) { b.textContent = prem() || !p.t ? 'Start reading' : 'Get the Premium pass'; b.setAttribute('href', prem() || !p.t ? '#lesson-1' : '/learn/premium-pass/'); } }
    var hb = null; if (hb) { hb.textContent = on && prem() ? 'Open your courses' : on ? 'Get the Premium pass' : 'Get your Workshop pass'; if (on && !prem()) hb.setAttribute('href', '/learn/premium-pass/'); }
    document.documentElement.classList.toggle('has-premium', prem()); if (on) tell(prem() ? 'open' : 'lessons', { now: !!now, by: by || '' });   // 'open' also lifts the ropes in the 3D studio
    marks_(); var nx = load(DONE, {}).path || {}; $$('[data-next-lesson]').forEach(function (a) { var s = (a.getAttribute('data-next-lesson') || '').split(' ').filter(function (x) { return x && !nx[x]; })[0]; if (s) a.setAttribute('href', '/learn/' + s + '/'); });
    shut();
  }
  function shut() { var p = pass(); root_.classList.toggle('nopass', !(p && (p.t || p.l))); root_.classList.toggle('noprem', !prem()); }      // which pass screens stand in the page (assets/pass-room.css)
  function face(d) {
    tell('typing', d);
  }

  /* ---------------- the form: one question at a time */
  var MAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  function digits(s) { return String(s || '').replace(/\D/g, ''); }
  var STEPS = {};
  function form(f) {
    // the four questions: 0 email, 1 code, 2 name, 3 phone
    var at = 0, tick = '', wait = 0, S = $$('.spf-s', f), dots = $$('.spf-dots li', f), msg = $('.spf-m', f), next = $('[data-next]', f), back = $('[data-back]', f), re = $('[data-resend]', f), where = f.getAttribute('data-pass-form');
    function say(t, ok) { msg.textContent = t || ''; msg.classList.toggle('ok', !!ok); }
    function mail() { return f.email.value.trim(); }
    function step(k) { var w = ['', 'mail', 'code', 'name'][k]; if (w && !STEPS[w]) { STEPS[w] = 1; count('pass_step', w + '|' + location.pathname); } }      // v168: how far people get, never what they typed
    function now() { var d = digits(f.phone.value); return { name: f.name.value.trim().replace(/\s+/g, ' '), email: at > 0 || MAIL.test(mail()), phone: d.length >= 7 ? d.slice(-2) : '' }; }
    function go(n, quiet) {
      if (!quiet) for (var k = at + 1; k <= n; k++) step(k);
      at = n; S.forEach(function (s, i) { s.hidden = i !== n; }); dots.forEach(function (d, i) { d.classList.toggle('on', i <= n); }); var w = f.closest('[data-pass-ask]'); if (w) w.classList.toggle('at-2', n === 3); back.hidden = n === 0; back.textContent = n === 1 ? 'Other address' : 'Back'; next.textContent = n === 3 ? 'Make my pass' : n === 1 ? 'Check the code' : n ? 'Next' : 'Continue'; say('');
      if (n === 1) { $('[data-mail]', f).textContent = mail(); cool(); }
      if (!quiet) { var i = $('input', S[n]); if (i) i.focus({ preventScroll: true }); tell('step', { n: Math.max(0, n - 1) }); }
    }
    function bad(i, t) { say(t); $$('input', f).forEach(function (x) { x.removeAttribute('aria-invalid'); }); i.setAttribute('aria-invalid', 'true'); i.focus({ preventScroll: true }); return false; }
    function ok() {
      if (at === 0 && !MAIL.test(mail())) return bad(f.email, 'That email doesn’t look complete. It should be like name@example.com.');
      if (at === 1 && digits(f.otp.value).length !== 6) return bad(f.otp, 'The code has six digits.');
      if (at === 2) { var n = f.name.value.trim(); if (n.length < 2 || !/[^\d\s\W]|[^\x00-\x7F]/.test(n)) return bad(f.name, 'Please type your name.'); }
      if (at === 3) { var d = digits(f.phone.value).replace(/^0+/, ''), cc = f.code.value; if (cc === '+91' && d.length === 12 && d.slice(0, 2) === '91') d = d.slice(2); if (cc === '+91' ? !/^[6-9]\d{9}$/.test(d) : (d.length < 7 || d.length > 15)) return bad(f.phone, cc === '+91' ? 'An Indian mobile number has ten digits.' : 'Please check the number.'); if (!f.ok.checked) { say('Please tick the first box so we can give you access.'); f.ok.focus({ preventScroll: true }); return false; } }
      $$('input', f).forEach(function (x) { x.removeAttribute('aria-invalid'); }); return true;
    }
    $$('input', f).forEach(function (i) { i.addEventListener('input', function () { i.removeAttribute('aria-invalid'); face(now()); }); });
    f.otp.addEventListener('input', function () { var d = digits(f.otp.value).slice(0, 6); if (f.otp.value !== d) f.otp.value = d; if (d.length === 6 && !next.disabled) check(); });
    back.addEventListener('click', function () { if (at === 1) stamp(null); go(at === 1 || at === 2 ? 0 : at - 1); });
    /* the code: asked for, checked, asked for again */
    function stamp(v) { try { if (v) sessionStorage.setItem(CODE, JSON.stringify({ e: v, at: Date.now() })); else sessionStorage.removeItem(CODE); } catch (e) {} }   // the mail app is another app: if the page is loaded again meanwhile, the question for the code is still there
    function cool() { clearInterval(wait); var s = 30; re.disabled = true; re.textContent = 'Send a new code in 30 s'; wait = setInterval(function () { s--; if (s > 0) { re.textContent = 'Send a new code in ' + s + ' s'; return; } clearInterval(wait); re.disabled = false; re.textContent = 'Send a new code'; }, 1000); }
    re.addEventListener('click', function () { send(true); });
    function send(more) {
      next.disabled = true; say(more ? 'Sending it again…' : 'One moment…', true);
      sure({ action: 'learn_code', email: mail(), website: '' }, 1).then(function (r) {
        next.disabled = false; if (r.error === 'Unknown action') return known(); if (r.error === 'busy') return say('That was a few tries in a row. Please wait an hour.'); if (r.error === 'email') return bad(f.email, 'That email doesn’t look right. Please check it.'); if (!r.ok) return say(NOT_YET + code_(r));
        if (r.sent) { stamp(mail()); f.otp.value = ''; if (more) { cool(); say('Sent. Look in your spam folder, too.', true); f.otp.focus({ preventScroll: true }); } else go(1); return; }
        tick = r.ticket || ''; go(2);                                                  // no email left for today: the lessons open without the code
      }, function () { next.disabled = false; say(OFFLINE); });
    }
    function check() {
      next.disabled = true; say('Checking…', true);
      sure({ action: 'learn_verify', email: mail(), code: digits(f.otp.value) }, 2).then(function (r) {
        next.disabled = false; if (r.error === 'wrong') return bad(f.otp, 'That isn’t the code. ' + (r.left === 1 ? 'One try is left.' : r.left + ' tries are left.')); if (r.error === 'old') return bad(f.otp, 'This code doesn’t work any more. Please ask for a new one.'); if (r.error === 'busy') return say('That was a few tries in a row. Please wait an hour.'); if (!r.ok) return say(NOT_YET + code_(r));
        stamp(null); clearInterval(wait); if (!r.found) { tick = r.ticket; return go(2); }
        enter({ t: r.pass, n: r.first || '', f: r.first || '', p: r.tail || '', q: level(r), at: Date.now() });
      }, function () { next.disabled = false; say(OFFLINE); });
    }
    function enter(p) {                                                                // we have met before
      setPass(p); save(WAIT, null); count('learn_back', location.pathname); say('Welcome back' + (p.n ? ', ' + p.n : '') + '.', true); face({ name: p.f || p.n, email: true, phone: p.p || '' }); turn(f, function () { show(false, where); $$('[data-pass-hello]').forEach(function (e) { e.textContent = 'Welcome back' + (p.n ? ', ' + p.n : ''); }); if (course) course.open(true); });
    }
    function known() {                                                                 // a backend from before the code
      next.disabled = true; say('One moment…', true);
      api({ action: 'learn_back', email: mail(), website: '' }).then(function (r) {
        next.disabled = false; if (r.error === 'busy') return say('That was a few tries in a row. Please wait an hour.'); if (r.error === 'email') return bad(f.email, 'That email doesn’t look right. Please check it.');
        if (!r.ok || !r.found || !r.pass) return go(2);
        enter({ t: r.pass, n: '', f: '', p: '', q: level(r), at: Date.now() });
      }, function () { next.disabled = false; say(OFFLINE); });
    }
    f.addEventListener('submit', function (e) {
      e.preventDefault(); if (next.disabled || !ok()) return; if (at === 0) return send(); if (at === 1) return check(); if (at === 2) return go(3);
      next.disabled = true; say('Printing your pass…', true);
      var d = digits(f.phone.value).replace(/^0+/, ''); if (f.code.value === '+91' && d.length === 12 && d.slice(0, 2) === '91') d = d.slice(2);
      var full = f.name.value.trim().replace(/\s+/g, ' ');
      sure({ action: 'learn_join', ticket: tick, by: load(BY, '') || '', name: full, email: mail(), phone: f.code.value + ' ' + d, ok: '1', more: f.more.checked ? '1' : '0', page: location.pathname, website: '' }, 2).then(function (r) {
        next.disabled = false;
        if (r.error === 'Unknown action' || !SAID.test(r.error || '') && !(r.ok && r.pass)) return later({ k: tick, why: r.why || String(r.error || 'empty').slice(0, 40), name: full, email: mail(), phone: f.code.value + ' ' + d, more: f.more.checked ? '1' : '0', page: location.pathname }, say, next, where);
        if (r.error === 'ticket') { tick = ''; go(0); return say('That took a while, so we need to check your email address again.'); }
        if (r.error === 'mail') return say('We know this address, but we can’t send you a code right now. Use the link in our first email, or try again tomorrow.');
        if (!r.ok || !r.pass) return say(r.error === 'email' ? 'That email doesn’t look right. Go back and check it.' : r.error === 'phone' ? 'Please check the phone number.' : r.error === 'busy' ? 'That was a few tries in a row. Please wait an hour and try again.' : NOT_YET + code_(r));
        setPass({ t: r.pass, n: full.split(' ')[0], f: full, p: d.slice(-2), q: level(r), m: r.mailed ? 1 : 0, at: Date.now() }); save(WAIT, null); save(BY, null); track('Lead', { content_name: 'Workshop pass', content_category: 'learn' }); track('StudioPass', { page: location.pathname }); count('learn_pass', location.pathname);
        $$('[data-pass-text]').forEach(function (x) { x.setAttribute('data-said', '1'); x.textContent = (prem() ? ALL : OPENED) + ' On another device, just type ' + mail() + ' again.'; });
        say('Here it is.', true); turn(f, function () { show(false, where); if (course) course.open(true); });
      }, function () { next.disabled = false; say(OFFLINE); });
    });
    go(0, true);
    try { var o = JSON.parse(sessionStorage.getItem(CODE)); if (o && o.e && Date.now() - o.at < 9 * 6e4 && !(pass() && pass().t)) { f.email.value = o.e; go(1, true); re.disabled = false; } } catch (e) {}
  }

  /* the backend doesn't know the pass yet: the details go in with the enquiries, and the lessons open here */
  function later(w, say, next, by) {
    next.disabled = true; api({ action: 'lead', name: w.name, contact: w.email, message: 'Workshop pass for Learn' + (w.why ? ' (the pass desk didn’t answer: ' + w.why + ')' : '') + '. Phone: ' + w.phone + '. 18 or older and agreed that we use name, email and phone to give access. News of courses and offers: ' + (w.more === '1' ? 'yes' : 'no') + '.', path: w.page, vid: '' }).then(function (r) {
      next.disabled = false; if (!r.ok) return say(NOT_YET);
      count('learn_later', String(w.why || 'old').slice(0, 40)); w.at = Date.now(); save(WAIT, w); setPass({ t: '', l: 1, n: w.name.split(' ')[0], f: w.name, p: digits(w.phone).slice(-2), at: Date.now() }); track('Lead', { content_name: 'Workshop pass', content_category: 'learn' }); count('learn_pass', location.pathname);
      if (main) { say('Thank you. Your pass isn’t finished yet, but every lesson in Learn is open for you already. We’ll write to you about the courses.', true); return; } show(false, by);
    }, function () { next.disabled = false; say(OFFLINE); });
  }
  function again() {                                                               // once per visit, without a word
    var w = load(WAIT, null), p = pass(); if (!w || !p || p.t) return; if (Date.now() - (w.at || 0) > 60 * 864e5) return save(WAIT, null);
    try { if (sessionStorage.getItem(WAIT)) return; sessionStorage.setItem(WAIT, '1'); } catch (e) {}
    api({ action: 'learn_join', ticket: w.k || '', by: load(BY, '') || '', name: w.name, email: w.email, phone: w.phone, ok: '1', more: w.more, page: w.page, website: '' }).then(function (r) { if (!r.ok || !r.pass) return; save(WAIT, null); p.t = r.pass; p.l = 0; p.q = level(r); p.at = Date.now(); setPass(p); show(true); if (course) course.open(); }, function () {});
  }

  /* ---------------- a course page */
  var course = null, main = $('[data-course]');
  if (main) course = (function () {
    var slug = main.getAttribute('data-course'), list = $('[data-list]', main), reader = $('[data-reader]', main), L = null, busy = false, CK = 'nmx-course-' + slug;
    var ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>', TICK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
    function want() { var m = /^#lesson-(\d+)$/.exec(location.hash); return m ? Number(m[1]) - 1 : -1; }
    function marks() { var d = load(DONE, {})[slug] || {}; $$('.pl li', list).forEach(function (li, i) { li.classList.toggle('done', !!d[i]); $('.pl-i', li).innerHTML = d[i] ? TICK : ARROW; }); }
    function finish(i) { var d = load(DONE, {}); d[slug] = d[slug] || {}; if (d[slug][i]) return; d[slug][i] = 1; save(DONE, d); marks(); count('premium_done', slug + '|' + (i + 1)); api({ action: 'learn_done', pass: pass().t, course: slug, lesson: String(i + 1) }).catch(function () {}); }
    function read(i) {
      var x = L[i]; if (!x) return; list.hidden = true; reader.hidden = false; var n = L.length;
      reader.innerHTML = '<div class="reader-top"><button type="button" data-all>All lessons</button><span>Lesson ' + (i + 1) + ' of ' + n + ', ' + x.m + ' min</span></div><h1>' + esc(x.t) + '</h1><p class="dek">' + esc(x.d) + '</p>' + x.h +
        '<section class="lesson-check"><h2>Check yourself</h2><div data-q></div></section><div class="reader-nav">' + (i ? '<a class="btn btn--ghost" href="#lesson-' + i + '">Previous lesson</a>' : '') + (i + 1 < n ? '<a class="btn" href="#lesson-' + (i + 2) + '">Next: ' + esc(L[i + 1].t) + '</a>' : '<a class="btn" href="/learn/#all">Choose another course</a>') + '</div>';
      $('[data-all]', reader).addEventListener('click', function () { history.pushState(null, '', location.pathname); close(true); });
      $$('.pr-copy', reader).forEach(function (b) { b.addEventListener('click', function () { var t = $('pre', b.parentNode).textContent.replace(/\u00a0/g, ' '); (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(function () { b.textContent = 'Copied'; }, function () { var r = doc.createRange(); r.selectNodeContents($('pre', b.parentNode)); var s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = 'Selected'; }); setTimeout(function () { b.textContent = 'Copy'; }, 1800); }); });
      if (window.NMXQuiz) window.NMXQuiz.mount($('[data-q]', reader), { id: 'p-' + slug + '-' + (i + 1), questions: x.q, next: i + 1 < n ? { href: '#lesson-' + (i + 2), label: 'Next lesson' } : null, onDone: function () { finish(i); } });
      if ('IntersectionObserver' in window) new IntersectionObserver(function (e, o) { if (e[0].isIntersecting) { o.disconnect(); finish(i); } }, { threshold: .3 }).observe($('.lesson-check', reader));
      reader.scrollIntoView({ block: 'start' }); scrollBy(0, -84); reader.focus({ preventScroll: true }); track('PremiumLesson', { course: slug, lesson: i + 1 });
    }
    function close(jump) { reader.hidden = true; reader.innerHTML = ''; list.hidden = false; marks(); if (jump) { list.scrollIntoView({ block: 'start' }); scrollBy(0, -84); } }
    function route() { var i = want(); if (i < 0) { if (!reader.hidden) close(false); return; } if (!prem()) { close(false); $('#open').scrollIntoView({ block: 'start', behavior: 'smooth' }); history.replaceState(null, '', location.pathname); return; } if (L) read(i); else get().then(function () { read(i); }, function () {}); }
    function get() {
      if (L) return Promise.resolve(); try { var c = JSON.parse(sessionStorage.getItem(CK)); if (c && c.t === pass().t) { L = c.l; return Promise.resolve(); } } catch (e) {}
      if (busy) return busy; list.hidden = true; reader.hidden = false; reader.innerHTML = '<p class="pc-wait" role="status">Fetching your lessons…</p>';
      busy = sure({ action: 'learn_course', pass: pass().t, course: slug }, 1).then(function (r) { busy = false; if (r.ok && r.lessons && r.lessons.length) { L = r.lessons; try { sessionStorage.setItem(CK, JSON.stringify({ t: pass().t, l: L })); } catch (e) {} return; }
        close(false); if (r.error === 'premium') { var q = pass(); q.q = 0; setPass(q); main.classList.remove('unlocked'); show(true); } else if (r.error === 'pass') { gone(); main.classList.remove('unlocked'); note('This pass doesn’t work any more. Please get a new one; it takes a minute.'); } else note('The studio isn’t answering right now. Please tap the lesson again in a minute.'); throw new Error('x'); },
        function (e) { busy = false; if (!L) { close(false); note('We couldn’t reach the studio. Check your connection and tap the lesson again.'); } throw e; });
      return busy;
    }
    function note(t) { var o = $('.pc-wait', list); if (!o) { o = doc.createElement('p'); o.className = 'pc-wait'; o.setAttribute('role', 'status'); list.appendChild(o); } o.textContent = t; }
    list.addEventListener('click', function (e) { var a = e.target.closest('a[href^="#lesson-"]'); if (a && a.getAttribute('href') === location.hash) { e.preventDefault(); route(); } });
    addEventListener('hashchange', route);
    return { open: function (go) { if (!prem()) return; main.classList.add('unlocked'); marks(); if (go) { list.scrollIntoView({ block: 'start', behavior: 'smooth' }); } }, start: function () { if (window.NMXPass.has()) this.open(); route(); } };
  })();

  function gone() { setPass(null); mem = null; tell('close'); $$('[data-pass-ask]').forEach(function (e) { e.hidden = false; }); $$('[data-pass-done],[data-prem-ask]').forEach(function (e) { e.hidden = true; }); shut(); }
  /* ---------------- links in the email: #pass-xxxx opens this browser, #leave-xxxx deletes the details */
  function links() {
    var m = /^#(pass|leave)-([a-f0-9]{24,64})$/.exec(location.hash); if (!m) return false; history.replaceState(null, '', location.pathname);
    var host = $('main'); if (!host) return false; var b = doc.createElement('div'); b.className = 'leave'; b.setAttribute('role', 'status'); host.insertBefore(b, host.firstChild); setTimeout(function () { b.scrollIntoView({ block: 'center' }); }, 350);
    if (m[1] === 'pass') {
      b.innerHTML = '<p>Checking your pass…</p>'; api({ action: 'learn_open', pass: m[2] }).then(function (r) { if (!r.ok || !r.pass) { b.innerHTML = '<p>This link doesn’t work any more. You can get a new pass below.</p>'; return; } setPass({ t: r.pass, n: r.first || '', f: r.first || '', p: r.tail || '', q: level(r), at: Date.now() }); show(true); b.innerHTML = '<p>Welcome in' + (r.first ? ', ' + esc(r.first) : '') + '. ' + (prem() ? ALL : OPENED) + '</p>'; if (course) course.open(); }, function () { b.innerHTML = '<p>' + OFFLINE.replace('; what you typed is still here', '') + '</p>'; });
    } else {
      b.innerHTML = '<h2>Delete your details?</h2><p class="st-d">We’ll delete your name, email and phone number from our list, and your pass stops working.</p><div class="st-cta"><button type="button" class="btn">Delete my details</button><button type="button" class="btn btn--ghost">Keep my pass</button></div>'; var q = $$('button', b);
      q[1].addEventListener('click', function () { b.remove(); }); q[0].addEventListener('click', function () { q[0].disabled = true; api({ action: 'learn_leave', key: m[2] }).then(function (r) { if (r.ok && r.gone) { gone(); b.innerHTML = '<p>Done. Your details are deleted.</p>'; } else b.innerHTML = '<p>There’s nothing left to delete for this link.</p>'; }, function () { q[0].disabled = false; $('.st-d', b).textContent = OFFLINE.replace('; what you typed is still here', ''); }); });
    }
    return true;
  }

  /* a finished practice piece counts against the pass, once */
  doc.addEventListener('nmx-lab', function (e) { var p = pass(), s = String(e.detail && e.detail.slug || e.detail || ''), d = load(DONE, {}); if (!p || !p.t || !/^[a-z0-9-]{3,80}$/.test(s)) return; d.path = d.path || {}; if (d.path[s]) return; d.path[s] = 1; save(DONE, d); did(s); });

  /* v143: a finished story or written lesson counts too */
  doc.addEventListener('nmx-lesson', function (e) { var p = pass(), s = String(e.detail || ''); if (p && p.t && /^[a-z0-9-]{3,80}$/.test(s)) did(s); });

  $$('[data-pass-form]').forEach(form); if (window.NMXPass.has() || (pass() && pass().l)) show(true);
  function boot() { links(); if (course) course.start(); again(); seen_(); }                         // needs the backend's address from nmx.js, which loads after this file
  if (window.NMX_CFG || doc.readyState === 'complete') boot(); else doc.addEventListener('DOMContentLoaded', boot);
  addEventListener('nmx-studio-ready', function () { var p = pass(); if (p) face({ name: p.f || p.n, email: true, phone: p.p || '' }); });

  /* ---------------- the studio itself: loaded late, only where it can run */
  var root = $('[data-studio]');
  if (root) {
    root.addEventListener('st-at', function (e) { $$('[data-rail]').forEach(function (a) { a.classList.toggle('on', a.getAttribute('data-rail') === e.detail); }); });
    var c = navigator.connection || {}, light = c.saveData || /(^|-)2g$/.test(c.effectiveType || '') || (navigator.deviceMemory && navigator.deviceMemory < 2), gl = false;
    try { var t = doc.createElement('canvas'); gl = !!(window.WebGL2RenderingContext && t.getContext('webgl2')); } catch (e) {}
    if (light || !gl) { root.classList.add('no3d'); root.setAttribute('data-why', light ? 'data' : 'webgl'); }
    else { var go = function () { var s = doc.createElement('script'); s.src = '/assets/studio.js?v=' + root.getAttribute('data-v'); s.onerror = function () { root.classList.add('no3d'); }; doc.body.appendChild(s); }; var first = go; if (root.hasAttribute('data-inner') && window.IntersectionObserver) first = function () { var o = new IntersectionObserver(function (e) { if (e[0].isIntersecting) { o.disconnect(); go(); } }, { rootMargin: '1600px 0px' }); o.observe(root); };      // v141: it waits further down the page, so it is fetched when the reader comes near
      if (doc.readyState === 'complete') setTimeout(first, 60); else addEventListener('load', function () { setTimeout(first, 60); }); }
  }
})();
