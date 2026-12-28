/* NMX Labs, v143: /learn/premium-pass/. Two ways to the Premium pass: two people who finish a lesson, or a piece of your own work. */
(function () {
  'use strict';
  var D = document, N = window.NMXPass, $ = function (s) { return D.querySelector(s); }, desk = $('[data-pp-desk]'), have = $('[data-pp-have]'), msg = $('[data-pp-msg]'), form = $('[data-pp-work]'), pic = '', asked = 0, busy = false;
  if (!N || !desk) return;
  function ev(t, d) { try { if (window.nmxEvent) window.nmxEvent(t, d || ''); } catch (e) {} }
  function open_() { have.hidden = false; desk.hidden = true; }
  function draw(r) {
    if (r.premium) { if (!N.premium()) { N.set('q', 1); N.show(); ev('premium_open', 'pass'); } return open_(); }
    if (N.premium()) N.set('q', 0); have.hidden = true; desk.hidden = false; msg.textContent = '';
    var link = 'https://labsnmx.com/learn/?by=' + r.code, text = 'I’m learning AI, design and video with these short lessons, and I think you’d like them. This is my personal link. If you finish a lesson, it also helps me to open the premium courses: ' + link;
    $('[data-pp-link]').value = link; $('[data-pp-wa]').href = 'https://wa.me/?text=' + encodeURIComponent(text); $('[data-pp-mail]').href = 'mailto:?subject=' + encodeURIComponent('Lessons you might like') + '&body=' + encodeURIComponent(text);
    D.querySelectorAll('[data-pp-people] i').forEach(function (i, k) { i.className = k < r.ready ? 'on' : k < r.joined ? 'half' : ''; }); $('[data-pp-ready]').textContent = Math.min(r.ready, r.need) + ' of ' + r.need;
    $('[data-pp-joined]').textContent = !r.joined ? 'Nobody has joined yet.' : r.joined > r.ready ? (r.joined === 1 ? 'One person has joined' : r.joined + ' people have joined') + '. They count when they’ve finished a lesson.' : 'finished a lesson.';
    $('[data-pp-wait]').hidden = r.work !== 'waiting'; form.hidden = r.work === 'waiting'; var n = $('[data-pp-note]'); n.hidden = r.work !== 'again'; n.textContent = r.work === 'again' ? 'We looked at your work. ' + (r.note || 'Something was missing.') + ' You can send it again.' : '';
  }
  function ask() {
    if (!N.has() || busy) return; busy = true; if (!asked++) { if (N.premium() && N.get().q === undefined) open_(); else { desk.hidden = false; msg.textContent = 'One moment…'; } }
    N.api({ action: 'learn_me', pass: N.get().t }).then(function (r) { busy = false; if (r.ok) return draw(r); if (r.error === 'Unknown action') { if (N.premium()) return open_(); msg.textContent = 'The desk for the Premium pass opens shortly. Your lessons are open already.'; return; } if (r.error === 'pass') { msg.textContent = 'This pass isn’t active any more. Please reload the page and type your email address again.'; try { localStorage.removeItem('nmx-studio-pass'); } catch (e) {} return; } msg.textContent = 'The studio didn’t answer. Please try again in a minute.'; },
      function () { busy = false; if (have.hidden) msg.textContent = 'We couldn’t reach the studio. Check your connection and reload the page.'; });
  }
  addEventListener('nmx-pass', function (e) { var t = (e.detail || {}).type; if ((t === 'open' || t === 'lessons') && !asked) ask(); });
  D.addEventListener('visibilitychange', function () { if (!D.hidden && !desk.hidden) ask(); });

  var cp = $('[data-pp-copy]'), li = $('[data-pp-link]'); li.addEventListener('focus', function () { li.select(); });
  cp.addEventListener('click', function () { var ok = function () { cp.textContent = 'Copied'; ev('premium_link', 'copy'); setTimeout(function () { cp.textContent = 'Copy the link'; }, 1800); }; if (navigator.clipboard) navigator.clipboard.writeText(li.value).then(ok, function () { li.select(); }); else li.select(); });
  ['wa', 'mail'].forEach(function (k) { $('[data-pp-' + k + ']').addEventListener('click', function () { ev('premium_link', k); }); });

  /* the picture is made smaller here, before it leaves the device; that also takes the place and the camera data out of it */
  form.pic.addEventListener('change', function () {
    var f = form.pic.files[0], lab = $('[data-pp-pic]'), pv = $('[data-pp-prev]'); pic = ''; pv.hidden = true; lab.textContent = 'Add a picture'; if (!f) return; var u = URL.createObjectURL(f), im = new Image();
    im.onload = function () { var k = Math.min(1, 1500 / Math.max(im.naturalWidth, im.naturalHeight)), c = D.createElement('canvas'); c.width = Math.max(1, Math.round(im.naturalWidth * k)); c.height = Math.max(1, Math.round(im.naturalHeight * k)); var x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height); var q = .84; do { pic = c.toDataURL('image/jpeg', q); q -= .14; } while (pic.length > 1200000 && q > .3); URL.revokeObjectURL(u); pv.src = pic; pv.hidden = false; lab.textContent = 'Change the picture'; say(''); };
    im.onerror = function () { URL.revokeObjectURL(u); say('This picture can’t be read here. Please save it as a JPG or take a screenshot of it.'); }; im.src = u;
  });
  var err = $('[data-pp-err]'); function say(t, ok) { err.textContent = t || ''; err.classList.toggle('ok', !!ok); }
  var WHY = { how: 'Please write two or three sentences about what you made and what you changed.', proof: 'Please add a picture or a link, so that we can see it.', link: 'The link should begin with https://.', img: 'We couldn’t use this picture. Please try another one.', busy: 'That was a few tries in a row. Please come back tomorrow.' };
  form.addEventListener('submit', function (e) {
    e.preventDefault(); var how = form.how.value.trim(), link = form.link.value.trim(), b = form.querySelector('[type=submit]'); [form.how, form.link].forEach(function (x) { x.removeAttribute('aria-invalid'); });
    if (how.length < 40) { form.how.setAttribute('aria-invalid', 'true'); form.how.focus(); return say(WHY.how); } if (link && !/^https:\/\/\S+\.\S+$/.test(link)) { form.link.setAttribute('aria-invalid', 'true'); form.link.focus(); return say(WHY.link); } if (!pic && !link) return say(WHY.proof);
    b.disabled = true; say('Sending…', true);
    N.api({ action: 'learn_work', pass: N.get().t, lesson: form.lesson.value, how: how, link: link, img: pic, show: form.show.checked ? '1' : '0' }).then(function (r) { b.disabled = false; if (r.ok) { say(''); ev('premium_work', form.lesson.value.slice(0, 60)); if (r.premium) return ask(); $('[data-pp-wait]').hidden = false; form.hidden = true; $('[data-pp-wait]').scrollIntoView({ block: 'center' }); return; } say(WHY[r.error] || 'The studio didn’t answer. Please try again in a minute; what you wrote is still here.'); },
      function () { b.disabled = false; say('We couldn’t reach the studio. What you wrote is still here; please try again.'); });
  });
  function start() { if (N.has()) ask(); }                       // the backend's address comes from nmx.js, which loads after this file
  if (window.NMX_CFG || D.readyState === 'complete') start(); else D.addEventListener('DOMContentLoaded', start);
})();
