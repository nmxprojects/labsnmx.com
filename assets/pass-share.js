/* NMX Labs, v149: the pass comes up, turns to its back, and goes out to Instagram or LinkedIn. Loaded by pass-room.js when somebody asks for it.
   Every pass has a referral ID (Code-Blog v57). It stands in the link that's shared, never the email address. The studio's system counts who comes through
   it; the first visitor from Instagram or LinkedIn opens Premium by itself. The picture is drawn on this device and goes only where its owner sends it. */
(function () {
  'use strict';
  var D = document, W = window, N = W.NMXPass, SITE = 'https://labsnmx.com', d = null, K = null, file = null, me = null, net = '', tick = 0, till = 0;
  if (!N) return;
  function $(s, r) { return (r || d || D).querySelector(s); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ev(t, x) { try { if (W.nmxEvent) W.nmxEvent(t, x || ''); } catch (e) {} }
  var touch = matchMedia('(pointer:coarse)').matches, IC = {
    linkedin: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M5.2 8.5a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM3.5 10h3.4v10.5H3.5V10Zm5.5 0h3.3v1.4h.1a3.6 3.6 0 0 1 3.2-1.7c3.4 0 4 2.2 4 5v5.8h-3.4v-5.1c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7v5.2H9V10Z"/></svg>',
    instagram: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7.2 2.5h9.6a4.7 4.7 0 0 1 4.7 4.7v9.6a4.7 4.7 0 0 1-4.7 4.7H7.2a4.7 4.7 0 0 1-4.7-4.7V7.2a4.7 4.7 0 0 1 4.7-4.7Zm0 2.1a2.6 2.6 0 0 0-2.6 2.6v9.6a2.6 2.6 0 0 0 2.6 2.6h9.6a2.6 2.6 0 0 0 2.6-2.6V7.2a2.6 2.6 0 0 0-2.6-2.6H7.2Z"/><path fill="currentColor" d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10Zm0 2.1a2.9 2.9 0 1 1 0 5.8 2.9 2.9 0 0 1 0-5.8ZM17.4 5.8a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4Z"/></svg>' };
  function prem() { return N.premium(); }
  function code() { return (N.get() || {}).c || ''; }
  function link() { return SITE + '/learn/pass/' + (code() ? '?by=' + code() : ''); }
  function text(k) {
    return (prem() ? 'I’ve got the Premium pass at @' + tag(k) + ': complete courses on Claude, ChatGPT, 3D and video, practised right on the page.' : 'I’ve just picked up my Workshop pass at @' + tag(k) + ': short lessons on AI, design and video that you practise right on the page.') +
      '\n\nHave a look: ' + link().replace('https://', k === 'instagram' ? '' : 'https://') + (prem() ? '' : '\n\n(Sharing my pass opens their premium courses for me.)');
  }
  function tag(k) { return k === 'instagram' ? '_nmxlabs' : 'NMX Labs'; }
  function copy(t, b, said) {
    var ok = function () { if (!b) return; var was = b.getAttribute('data-was') || b.textContent; b.setAttribute('data-was', was); b.textContent = said || 'Copied'; clearTimeout(b._t); b._t = setTimeout(function () { b.textContent = was; }, 1900); };
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(t).then(ok, function () { old(t); ok(); }); old(t); ok(); return Promise.resolve();
  }
  function old(t) { var a = D.createElement('textarea'); a.value = t; a.style.cssText = 'position:fixed;left:-999px;top:0'; (d || D.body).appendChild(a); a.select(); try { D.execCommand('copy'); } catch (e) {} a.remove(); }

  /* the picture of the pass, ready before anybody presses: a phone hands it to another app only inside the tap itself */
  function paint() { if (!K || file) return; try { K.picture().toBlob(function (b) { if (!b) return; try { file = new File([b], 'nmx-labs-' + (prem() ? 'premium' : 'workshop') + '-pass.png', { type: 'image/png' }); } catch (e) { return; } if (d) d.classList.add('has-pic'); }, 'image/png'); } catch (e) {} }
  function sheet(o) { return !!(file && navigator.canShare && navigator.canShare({ files: [file] })) && navigator.share(Object.assign({ files: [file] }, o || {})).then(function () { return 1; }, function () { return 0; }); }
  function keep(b) { if (!file) return; if (touch && navigator.canShare && navigator.canShare({ files: [file] })) { sheet(); return; } var a = D.createElement('a'); a.href = URL.createObjectURL(file); a.download = file.name; D.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 6000); if (b) { var was = b.textContent; b.textContent = 'Saved'; setTimeout(function () { b.textContent = was; }, 1900); } }

  /* what the studio's system knows: the ID, who has come, and whether Premium is open */
  function ask() {
    if (!N.has()) return Promise.resolve(null); return N.api({ action: 'learn_me', pass: N.get().t, ig: net === 'instagram' || /Instagram/.test((me || {}).shared || '') ? '1' : '' }).then(function (r) {
      if (!r || !r.ok) return null; me = r; if (r.code) N.set('c', r.code); var was = prem(); if (r.premium && !was) { N.set('q', 1); done(); } else if (d) say(); return r;
    }, function () { return null; });
  }
  function watch() { clearInterval(tick); till = Date.now() + 15 * 6e4; tick = setInterval(function () { if (!d || Date.now() > till || prem()) return clearInterval(tick); if (!D.hidden) ask(); }, 30000); }
  D.addEventListener('visibilitychange', function () { if (d && net && !D.hidden && !prem()) ask(); });
  function auto() { return !me || me.opened !== undefined; }                         // a studio script from before v57 can't watch the link; then the link to the post is needed

  /* ---------------- the window */
  function first() {
    net = ''; $('.psd-t').innerHTML = prem() ? '<h2 id="psd-h" tabindex="-1">Show it to your friends</h2><p>Your link brings them to Learn, where they can make a pass of their own.</p>' + nets() :
      '<h2 id="psd-h" tabindex="-1">Share it and go straight to Premium</h2><p data-psd-p>Show your Workshop pass to your network on Instagram or LinkedIn, and tag NMX Labs. When the first person comes through your link, all ten premium courses open by themselves.</p>' + nets() + '<p class="psd-s">You don’t have to share it. Five finished lessons open Premium, too.</p>';
    if (!auto()) say();
  }
  function nets() { return '<div class="psd-n"><button type="button" data-net="instagram">' + IC.instagram + '<span>Share on Instagram</span></button><button type="button" data-net="linkedin">' + IC.linkedin + '<span>Share on LinkedIn</span></button></div>'; }
  function steps(k) {
    var ig = k === 'instagram', L = ig ? [
      !file ? ['Make a story or a post', 'A photo of your screen with the pass on it works well.'] : touch ? ['Choose Instagram', 'As a story or as a post. The picture of your pass is ready.'] : ['Put the picture on Instagram', 'We’ve saved the picture of your pass on this computer. Use it for a story or a post.'],
      ['Tag @_nmxlabs on the picture', 'In a post, use “Tag people”. In a story, use the mention sticker.'],
      ['Add your link', 'In a story, use the link sticker. In a post, paste our text; your link is in it.']] : [
      touch ? ['Paste the text', 'We’ve copied it for you. Your link is in it.'] : ['Your text is in the post', 'If the box is empty, just paste. We’ve copied the text and your link.'],
      ['Make the tag work', 'Delete “@NMX Labs”, type it again and choose us from the list.'],
      ['Post it', 'A picture of the pass shows up under the text by itself.']];
    $('.psd-t').innerHTML = '<h2 id="psd-h" tabindex="-1">' + (ig ? 'Now on Instagram' : 'Now on LinkedIn') + '</h2><ol class="psd-l">' + L.map(function (x) { return '<li><b>' + x[0] + '</b><span>' + x[1] + '</span></li>'; }).join('') + '</ol>' +
      '<div class="psd-b"><button type="button" class="w" data-psd="again">' + (ig ? touch && file ? 'Open Instagram' : 'Open instagram.com' : 'Open LinkedIn') + '</button><button type="button" data-psd="text">Copy the text</button><button type="button" data-psd="link">Copy my link</button><button type="button" data-psd="pic" class="pic">Save the picture</button></div>' +
      (prem() ? '' : '<p class="psd-w" data-psd-say role="status" aria-live="polite"></p><form class="psd-f" novalidate><label for="psd-i">Posted it already, and nothing happens? Paste the link to your post.</label><div><input id="psd-i" type="url" inputmode="url" autocomplete="off" placeholder="' + (ig ? 'https://www.instagram.com/p/…' : 'https://www.linkedin.com/posts/…') + '"><button type="submit">Send</button></div><p data-psd-err role="status" aria-live="polite"></p></form>') +
      '<button type="button" class="psd-x" data-psd="back">Choose another network</button>'; say(); var f = $('form'); if (f) f.addEventListener('submit', send);
    var h = $('#psd-h'); if (h) h.focus({ preventScroll: true }); $('.psd-t').scrollTop = 0; if (innerWidth < 900) $('.psd-t').scrollIntoView({ block: 'nearest' });
  }
  function say() {
    var s = $('[data-psd-say]'), p = $('[data-psd-p]'); if (p && !auto()) p.textContent = 'Show your Workshop pass to your network on Instagram or LinkedIn, and tag NMX Labs. Then send us the link to your post, and we’ll open all ten premium courses.'; if (!s || !net) return; var o = (me || {}).opened, nm = net === 'instagram' ? 'Instagram' : 'LinkedIn';
    s.innerHTML = '<i aria-hidden="true"></i><span>' + (!auto() ? me && me.work === 'waiting' ? 'We have the link to your post. We’ll take a look and write to you.' : 'When it’s posted, send us the link to your post below.' : me && me.work === 'waiting' ? 'We have the link to your post. Premium opens as soon as somebody comes through your link, or when we’ve looked at the post.' : o && o.Elsewhere ? 'Your link has been opened, but not from ' + nm + ' yet. Premium opens with the first visitor from there.' : 'We’re watching your link. Premium opens with the first visitor from ' + nm + ', and we’ll email you.') + '</span>';
  }
  function go(k, again) {
    net = k; copy(text(k)); if (!again) { N.api({ action: 'learn_shared', pass: N.get().t, net: k }).then(function (r) { if (r && r.code) N.set('c', r.code); }).catch(function () {}); ev('pass_share', k); }
    if (k === 'linkedin') W.open(touch ? 'https://www.linkedin.com/sharing/share-offsite/?url=' + encodeURIComponent(link()) : 'https://www.linkedin.com/feed/?shareActive=true&text=' + encodeURIComponent(text(k)), '_blank', 'noopener');
    else if (touch && file && sheet()) {} else { if (!again) keep(); if (again || !file) W.open('https://www.instagram.com/', '_blank', 'noopener'); }
    if (!again) { steps(k); if (!prem()) watch(); }
  }
  var LINK = /^(https?:\/\/)?([a-z]{2,3}\.|m\.)?(linkedin\.com\/(posts\/.{8,}|feed\/update\/urn:li:(activity|share|ugcPost):\d+|pulse\/.{5,})|lnkd\.in\/.{4,}|instagram\.com\/([\w.]+\/)?(p|reel|reels|tv)\/[\w-]{6,})/i,
    WHY = { post: net_('post'), used: 'Somebody has already sent us this post. Please paste the link to your own.', busy: 'That was a few tries in a row. Please come back tomorrow.' };
  function net_() { return 'That isn’t the link to a post. On LinkedIn, open the three dots on your post and choose “Copy link to post”. On Instagram, tap the share symbol and choose “Copy link”. For a story you don’t need this.'; }
  function send(e) {
    e.preventDefault(); var i = $('#psd-i'), b = $('.psd-f button'), er = $('[data-psd-err]'), v = i.value.trim(); if (!LINK.test(v)) { i.setAttribute('aria-invalid', 'true'); er.textContent = WHY.post; i.focus(); return; }
    i.removeAttribute('aria-invalid'); b.disabled = true; er.textContent = 'Sending…'; N.api({ action: 'learn_work', pass: N.get().t, link: v, ig: /instagram/i.test(v) ? '1' : '' }).then(function (r) {
      b.disabled = false; if (!r.ok) { er.textContent = WHY[r.error] || 'The studio didn’t answer. Your link is still here; please try again in a minute.'; return; } er.textContent = ''; ev('premium_work', net); if (r.premium) { N.set('q', 1); done(); return; } me = me || {}; me.work = 'waiting'; $('.psd-f').hidden = true; say(); ask();
    }, function () { b.disabled = false; er.textContent = 'We couldn’t reach the studio. Your link is still here; please try again.'; });
  }
  /* Premium has opened while they were looking */
  function done() { clearInterval(tick); if (d) { var x = d; d = null; K = null; x.close(); x.remove(); } N.show(); file = null; if (W.NMXRoom && W.NMXRoom.blue) W.NMXRoom.blue((N.get() || {}).f || (N.get() || {}).n || '', 'share'); }
  function shut() { clearInterval(tick); if (!d) return; var x = d; d = null; K = null; file = null; if (x.open && x.close) x.close(); x.remove(); }

  function open() {
    if (d) return; me = null; file = null; var p = N.get() || {}, kind = prem() ? 'master' : 'house'; d = D.createElement('dialog'); d.className = 'psd'; d.setAttribute('aria-labelledby', 'psd-h');
    d.innerHTML = '<button type="button" class="psd-c" data-psd="shut" aria-label="Close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button><div class="psd-i"><div class="psd-v"><div class="psd-k" data-key3="' + kind + '"><img src="/assets/keys/' + kind + '-back.webp?v=150" alt="The back of your pass, with the NMX Labs logo and a share sign" width="1000" height="760"></div><button type="button" class="psd-u" data-psd="flip" hidden>Turn it over</button></div><div class="psd-t"></div></div>';
    D.body.appendChild(d); first(); d.addEventListener('cancel', function (e) { e.preventDefault(); shut(); }); if (d.showModal) d.showModal(); else d.setAttribute('open', ''); ev('pass_share_open', location.pathname);
    d.addEventListener('click', function (e) {
      var b = e.target.closest('[data-net]'); if (b) return go(b.getAttribute('data-net')); b = e.target.closest('[data-psd]'); if (!b) return; var a = b.getAttribute('data-psd');
      if (a === 'shut') shut(); else if (a === 'back') { clearInterval(tick); first(); } else if (a === 'text') copy(text(net), b); else if (a === 'link') copy(link(), b); else if (a === 'pic') keep(b); else if (a === 'again') go(net, 1); else if (a === 'flip' && K) K.flip();
    });
    ask(); var box = $('.psd-k'), mine = d; W.NMXRoom.lib().then(function () { return W.NMXKey.mount(box, kind, { zone: d, name: p.f || p.n || '', share: sign }); }).then(function (k) { if (d !== mine) return; K = k; box.classList.add('is3d'); $('.psd-u').hidden = false; setTimeout(function () { if (d === mine) k.flip(true); }, 1100); setTimeout(paint, 400); }).catch(function () {});
  }
  /* the sign on the back: a phone shows its own list of apps; elsewhere the two networks step forward */
  function sign() { if (touch && file) { copy(text(net || 'instagram')); if (sheet(net === 'linkedin' ? { text: text('linkedin') } : null)) { ev('pass_share', 'sheet'); return; } } if (net) first(); var n = $('.psd-n'); if (!n) return; n.classList.remove('hey'); void n.offsetWidth; n.classList.add('hey'); $('button', n).focus({ preventScroll: true }); if (innerWidth < 900) n.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
  W.NMXShare = { open: open };
})();
