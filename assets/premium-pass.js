/* NMX Labs, v143, v145: /learn/premium-pass/. Two ways to the Premium card: two people who finish a lesson, or a post that tags the studio. */
(function () {
  'use strict';
  var D = document, N = window.NMXPass, $ = function (s) { return D.querySelector(s); }, desk = $('[data-pp-desk]'), have = $('[data-pp-have]'), msg = $('[data-pp-msg]'), form = $('[data-pp-work]'), asked = 0, busy = false;
  if (!N || !desk) return;
  function ev(t, d) { try { if (window.nmxEvent) window.nmxEvent(t, d || ''); } catch (e) {} }
  function open_() { have.hidden = false; desk.hidden = true; }
  function draw(r) {
    if (r.premium) { if (!N.premium()) { N.set('q', 1); N.show(); ev('premium_open', 'pass'); } return open_(); }
    if (N.premium()) N.set('q', 0); have.hidden = true; desk.hidden = false; msg.textContent = '';
    var link = 'https://labsnmx.com/learn/?by=' + r.code, text = 'I’m learning AI, design and video with these short lessons, and I think you’d like them. This is my personal link. If you finish a lesson, it also helps me get the Premium card to the premium courses: ' + link;
    $('[data-pp-link]').value = link; $('[data-pp-wa]').href = 'https://wa.me/?text=' + encodeURIComponent(text); $('[data-pp-mail]').href = 'mailto:?subject=' + encodeURIComponent('Lessons you might like') + '&body=' + encodeURIComponent(text);
    D.querySelectorAll('[data-pp-people] i').forEach(function (i, k) { i.className = k < r.ready ? 'on' : k < r.joined ? 'half' : ''; }); $('[data-pp-ready]').textContent = Math.min(r.ready, r.need) + ' of ' + r.need;
    $('[data-pp-joined]').textContent = !r.joined ? 'Nobody has joined yet.' : r.joined > r.ready ? (r.joined === 1 ? 'One person has joined' : r.joined + ' people have joined') + '. They count when they’ve finished a lesson.' : 'finished a lesson.';
    $('[data-pp-wait]').hidden = r.work !== 'waiting'; form.hidden = r.work === 'waiting'; var n = $('[data-pp-note]'); n.hidden = r.work !== 'again'; n.textContent = r.work === 'again' ? 'We looked for your post. ' + (r.note || 'We couldn’t see it.') + ' You can send the link again.' : '';
  }
  function ask() {
    if (!N.has() || busy) return; busy = true; if (!asked++) { if (N.premium() && N.get().q === undefined) open_(); else { desk.hidden = false; msg.textContent = 'One moment…'; } }
    N.api({ action: 'learn_me', pass: N.get().t }).then(function (r) { busy = false; if (r.ok) return draw(r); if (r.error === 'Unknown action') { if (N.premium()) return open_(); msg.textContent = 'The desk for the Premium card opens shortly. Your lessons are open already.'; return; } if (r.error === 'pass') { msg.textContent = 'This card doesn’t work any more. Please reload the page and type your email address again.'; try { localStorage.removeItem('nmx-studio-pass'); } catch (e) {} return; } msg.textContent = 'The studio didn’t answer. Please try again in a minute.'; },
      function () { busy = false; if (have.hidden) msg.textContent = 'We couldn’t reach the studio. Check your connection and reload the page.'; });
  }
  addEventListener('nmx-pass', function (e) { var t = (e.detail || {}).type; if ((t === 'open' || t === 'lessons') && !asked) ask(); });
  D.addEventListener('visibilitychange', function () { if (!D.hidden && !desk.hidden) ask(); });

  var cp = $('[data-pp-copy]'), li = $('[data-pp-link]'); li.addEventListener('focus', function () { li.select(); });
  cp.addEventListener('click', function () { var ok = function () { cp.textContent = 'Copied'; ev('premium_link', 'copy'); setTimeout(function () { cp.textContent = 'Copy the link'; }, 1800); }; if (navigator.clipboard) navigator.clipboard.writeText(li.value).then(ok, function () { li.select(); }); else li.select(); });
  ['wa', 'mail'].forEach(function (k) { $('[data-pp-' + k + ']').addEventListener('click', function () { ev('premium_link', k); }); });

  /* the post: which network, a text to start with, and the link */
  var net = 'linkedin', tx = $('[data-pp-text]'), typed = false, NET = {
    linkedin: { at: 'NMX Labs', url: 'https://www.linkedin.com/company/nmxlabs', go: 'https://www.linkedin.com/feed/', b: 'Open LinkedIn', ph: 'https://www.linkedin.com/posts/…' },
    instagram: { at: '@_nmxlabs', url: 'https://www.instagram.com/_nmxlabs/', go: 'https://www.instagram.com/', b: 'Open Instagram', ph: 'https://www.instagram.com/p/…' } };
  function text() { return 'I’ve started learning AI, design and video with @' + (net === 'linkedin' ? 'NMX Labs' : '_nmxlabs') + '. The lessons are short, and you try everything right on the page.\n\nMy favourite so far: \n\nlabsnmx.com/learn\n\n(This post gets me the Premium card to their premium courses.)'; }
  function choose(k) { net = k; var x = NET[k]; D.querySelectorAll('[data-pp-net]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-pp-net') === k)); }); var a = $('[data-pp-tag]'), g = $('[data-pp-go]'); a.textContent = x.at; a.href = x.url; g.textContent = x.b; g.href = x.go; form.link.placeholder = x.ph; if (!typed) tx.value = text(); else tx.value = tx.value.replace(k === 'linkedin' ? '@_nmxlabs' : '@NMX Labs', k === 'linkedin' ? '@NMX Labs' : '@_nmxlabs'); }
  D.querySelectorAll('[data-pp-net]').forEach(function (b) { b.addEventListener('click', function () { choose(b.getAttribute('data-pp-net')); }); }); tx.addEventListener('input', function () { typed = true; }); choose('linkedin');
  var ct = $('[data-pp-ct]'); ct.addEventListener('click', function () { var ok = function () { ct.textContent = 'Copied'; ev('premium_text', net); setTimeout(function () { ct.textContent = 'Copy the text'; }, 1800); }; if (navigator.clipboard) navigator.clipboard.writeText(tx.value).then(ok, function () { tx.select(); }); else tx.select(); });
  var err = $('[data-pp-err]'); function say(t, ok) { err.textContent = t || ''; err.classList.toggle('ok', !!ok); }
  var LINK = /^(https?:\/\/)?([a-z]{2,3}\.|m\.)?(linkedin\.com\/(posts\/.{8,}|feed\/update\/urn:li:(activity|share|ugcPost):\d+|pulse\/.{5,})|lnkd\.in\/.{4,}|instagram\.com\/([\w.]+\/)?(p|reel|reels|tv)\/[\w-]{6,})/i;
  var WHY = { post: 'That isn’t the link to a post. On LinkedIn, open the three dots on your post and choose “Copy link to post”. On Instagram, tap the share symbol and choose “Copy link”.', used: 'Somebody has already sent us this post. Please paste the link to your own.', busy: 'That was a few tries in a row. Please come back tomorrow.', how: 'The desk for posts opens shortly. Please try again a little later.', proof: 'The desk for posts opens shortly. Please try again a little later.' };
  form.link.addEventListener('input', function () { form.link.removeAttribute('aria-invalid'); say(''); });
  form.addEventListener('submit', function (e) {
    e.preventDefault(); var link = form.link.value.trim(), b = form.querySelector('[type=submit]'); if (!LINK.test(link)) { form.link.setAttribute('aria-invalid', 'true'); form.link.focus(); return say(WHY.post); }
    b.disabled = true; say('Sending…', true);
    N.api({ action: 'learn_work', pass: N.get().t, link: link }).then(function (r) { b.disabled = false; if (r.ok) { say(''); ev('premium_work', net); if (r.premium) return ask(); $('[data-pp-wait]').hidden = false; form.hidden = true; $('[data-pp-wait]').scrollIntoView({ block: 'center' }); return; } if (r.error === 'post' || r.error === 'used') form.link.setAttribute('aria-invalid', 'true'); say(WHY[r.error] || 'The studio didn’t answer. Please try again in a minute; your link is still here.'); },
      function () { b.disabled = false; say('We couldn’t reach the studio. Your link is still here; please try again.'); });
  });
  function start() { if (N.has()) ask(); }                       // the backend's address comes from nmx.js, which loads after this file
  if (window.NMX_CFG || D.readyState === 'complete') start(); else D.addEventListener('DOMContentLoaded', start);
})();
