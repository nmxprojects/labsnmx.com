/* NMX Labs · what a reader can do after reading (v131, 25 Dec 2026).
   People read our posts to the end and then leave without a heart, because the heart sat under the notes and the share button under the
   related reading. This file puts both where the reading ends, and asks once.
   1. Right after the last line of the story: the heart, and one line on who would want this, with WhatsApp first.
   2. A small bar with the heart and Send at the bottom left, once a third is read. It steps aside while you scroll on.
   3. A highlighted line can be sent on its own (tap it; on a computer, select any line). The link opens the page at that line.
   4. The story as a picture for a WhatsApp Status or an Instagram Story, with the link copied.
   5. After a heart or a send: one place to follow. Each place is offered once, one per visit, and "no thanks" is kept for a month.
   Nothing covers the reading and nothing asks twice. Every step is counted for the dashboard through window.nmxEvent.
   Loaded by likes.js on posts, by school.js on lessons, and by the news story pages (/news/<id>/). The line in 1 comes from <meta name="nmx:send">, written for each post. */
(function () {
  'use strict';
  var D = document, W = window, path = location.pathname, news = /^\/news\//.test(path), lesson = /^\/learn\//.test(path);
  var art = news ? D.querySelector('article.ns-a') : D.getElementById('article'), prose = news ? art : art && art.querySelector('.prose');
  var slug = (/\/(?:blog|learn|news)\/([a-z0-9-]+)\//.exec(path) || [])[1];
  if (W.NMX_AFTER || !prose || !slug || /\/amp\//.test(path)) return;

  /* ---------------------------------------------------------------- small helpers */
  function q(s, c) { return (c || D).querySelector(s); }
  function all(s, c) { return [].slice.call((c || D).querySelectorAll(s)); }
  function rd(k) { try { return JSON.parse(localStorage.getItem(k) || '{}') || {}; } catch (e) { return {}; } }
  function wr(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function visit(k, v) { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v); } catch (e) {} return null; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function meta(p) { var m = q('meta[property="' + p + '"],meta[name="' + p + '"]'); return m ? m.getAttribute('content') || '' : ''; }
  function ev(t, d) { try { if (W.nmxEvent) W.nmxEvent(t, d); } catch (e) {} }
  function mq(s) { return !!(W.matchMedia && matchMedia(s).matches); }
  var phone = mq('(pointer:coarse)'), calm = mq('(prefers-reduced-motion: reduce)');
  var canon = q('link[rel="canonical"]'), ADDR = canon ? canon.href : location.origin + path;
  var h1 = q('.article-head h1', art) || q('h1'), TITLE = ((h1 && h1.textContent) || meta('og:title') || D.title).replace(/\s+/g, ' ').trim();
  function link(net, at) { return ADDR + '?utm_source=' + net + '&utm_medium=social&utm_campaign=share' + (at || ''); }
  function wa(t) { return 'https://wa.me/?text=' + encodeURIComponent(t); }
  function copy(t) {
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(t);
    return new Promise(function (ok, no) {
      var a = D.createElement('textarea'), y = false; a.value = t; a.style.cssText = 'position:fixed;opacity:0'; D.body.appendChild(a); a.select();
      try { y = D.execCommand('copy'); } catch (e) {} a.remove(); if (y) ok(); else no();
    });
  }
  function sent(how) { ev('share', how + '|' + path); try { if (W.nmxTrack) W.nmxTrack('Share', { method: how, item_id: path }); } catch (e) {} setTimeout(function () { next('send'); }, 900); }

  var IC = {
    copy: '<path d="M9.5 14.5l5-5M8 11l-2.3 2.3a3.5 3.5 0 0 0 5 5L13 16M11 8l2.3-2.3a3.5 3.5 0 0 1 5 5L16 13"/>',
    pic: '<rect x="5" y="3.5" width="14" height="17" rx="3"/><path d="M5.5 16.5l4-4 3.5 3.5 2-2 3.5 3.5"/><circle cx="14.5" cy="8.5" r="1.3"/>',
    send: '<path d="M12 15V4M8 7.5L12 3.5l4 4M5.5 12.5v5A2.5 2.5 0 0 0 8 20h8a2.5 2.5 0 0 0 2.5-2.5v-5"/>',
    star: '<path d="M12 3.8l2.5 5.2 5.7.8-4.1 4 1 5.7-5.1-2.7-5.1 2.7 1-5.7-4.1-4 5.7-.8z"/>',
    x: '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
    heart: '<path d="M12 20.6s-7.6-4.6-9.4-9.3C1.4 8.1 3.4 4.6 6.9 4.6c2.1 0 3.6 1.2 5.1 3 1.5-1.8 3-3 5.1-3 3.5 0 5.5 3.5 4.3 6.7-1.8 4.7-9.4 9.3-9.4 9.3z"/>'
  };
  function ic(n) { return '<svg viewBox="0 0 24 24" aria-hidden="true">' + IC[n] + '</svg>'; }
  function logo(n) { return '<span class="af-lg" style="--l:url(/assets/icons/brand/' + n + '.svg)" aria-hidden="true"></span>'; }

  /* ---------------------------------------------------------------- 1. the block where the reading ends */
  function whoLine() {                                                    // for a post without a line of its own
    var s = (meta('article:section') + ' ' + TITLE).toLowerCase();
    if (lesson) return 'Learning this with someone? Send them the lesson.';
    if (news) return 'Know someone who should hear about this? Send it to them.';
    if (/meta ads|growth|seo|search|budget|campaign/.test(s)) return 'Send it to the person who runs your ads or your website.';
    if (/ai design|adobe|canva|figma|\bai\b/.test(s)) return 'Know someone working this out right now? Send it to them.';
    return 'Did you think of someone while reading this? Send it to them.';
  }
  var likes = q('[data-likes]'), box = D.createElement('section');
  if (!likes) {                                                           // lessons and story pages had no heart at all; a story shares its hearts with news60
    likes = D.createElement('section'); likes.className = 'likes likes--end'; likes.setAttribute('data-likes', ''); likes.setAttribute('data-slug', ((lesson ? 'learn-' : news ? 'news-' : '') + slug).slice(0, 120)); likes.setAttribute('aria-label', 'Feedback');
    likes.innerHTML = '<p class="likes-h">' + (lesson ? 'Did this lesson help?' : 'Was this worth knowing?') + '</p><div class="likes-row"><button type="button" class="like-btn" data-like-btn aria-pressed="false" aria-label="Give this a heart"><span class="like-btn-label">Give it a heart</span></button><p class="like-say" data-like-say></p></div>';
  }
  box.className = 'af'; box.setAttribute('aria-label', 'Give it a heart or send it to someone');
  box.innerHTML = '<div class="af-l"></div><div class="af-s"><p class="af-w">' + esc(meta('nmx:send') || whoLine()) + '</p><div class="af-r">' +
    '<a class="af-b go" data-af="whatsapp" target="_blank" rel="noopener" href="' + esc(wa(TITLE + '\n' + link('whatsapp'))) + '">' + logo('whatsapp') + '<span>WhatsApp</span></a>' +
    '<button type="button" class="af-b" data-af="card">' + ic('pic') + '<span>' + (phone ? 'For Status' : 'As a picture') + '</span></button>' +
    '<button type="button" class="af-b" data-af="copy">' + ic('copy') + '<span>Copy link</span></button>' +
    '<button type="button" class="af-b" data-af="more">' + ic('send') + '<span>More</span></button></div></div><div class="af-n" aria-live="polite" hidden></div>';
  function mount() {
    var stop = null;
    all(':scope > *', prose).some(function (el) {
      var head = /^H[23]$/.test(el.tagName) ? el : el.tagName === 'DETAILS' ? q('summary', el) : null;                 // on a phone these sections are folded
      if (el === likes || (head && /^(quick answers|notes|sources|image credits)\b/i.test((head.textContent || '').trim())) || el.matches('.sx-people,.faq,.notes,.notes-meta,.img-credits,p.sources,.ns-earlier,.ns-go')) { stop = el; return true; }
      return false;
    });
    prose.insertBefore(box, stop);
    q('.af-l', box).appendChild(likes);
    if (!q('script[src*="/assets/likes.js"]')) { var s = D.createElement('script'); s.src = '/assets/likes.js'; D.body.appendChild(s); }
  }

  /* ---------------------------------------------------------------- 5. one place to follow */
  var PLACES = [
    ['instagram', 'We post stories like this on Instagram', 'With the pictures, a few times a week.', 'Follow', 'https://www.instagram.com/_nmxlabs/'],
    ['youtube', 'Would you rather watch?', 'We tell some of these stories on YouTube in a minute.', 'Subscribe', 'https://www.youtube.com/channel/UC-Y-8OmJ7tm285GW8VNRBwQ?sub_confirmation=1'],
    ['google', 'See us sooner on Google', 'Add NMX Labs to your favourites and Google can show you our stories more often.', 'Add to favorites', 'https://www.google.com/preferences/favorites?q=labsnmx.com']
  ], KEY = 'nmx-after';
  function next(why) {
    var st = rd(KEY), n = q('.af-n', box), g;
    if (!n.hidden || visit('nmx-after') || Date.now() - (st.no || 0) < 30 * 864e5) return;
    g = PLACES.filter(function (x) { return !st[x[0]]; })[0]; if (!g) return;
    visit('nmx-after', '1'); st[g[0]] = Date.now(); wr(KEY, st); ev('follow_shown', g[0] + '|' + why + '|' + path);
    n.innerHTML = (g[0] === 'google' ? ic('star') : logo(g[0])) + '<div><b>' + g[1] + '</b><span>' + g[2] + '</span></div><a class="af-b go" href="' + g[4] + '" target="_blank" rel="noopener" data-af="follow" data-k="' + g[0] + '">' + g[3] + '</a>' +
      '<button type="button" class="af-x" data-af="no" aria-label="No thanks">' + ic('x') + '</button>';
    n.hidden = false; if (!calm) n.classList.add('in');
  }
  function regular() {                                                    // someone who has finished three of our stories can be asked without a heart first
    if (news) return;
    var st = rd(KEY); st.read = (st.read || []).filter(function (s) { return s !== slug; }).concat(slug).slice(-12); wr(KEY, st);
    if (st.read.length >= 3) next('regular');
  }

  /* ---------------------------------------------------------------- 2. the bar */
  var bar = D.createElement('div'), on = false, lastY = 0, idle = 0, counted = false;
  bar.className = 'af-bar'; bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', 'Give it a heart or send it');
  bar.innerHTML = '<button type="button" data-af="heart" aria-pressed="false" aria-label="Give this a heart">' + ic('heart') + '<span class="af-c"></span></button><i aria-hidden="true"></i><button type="button" data-af="send">' + ic('send') + '<span>Send</span></button>';
  function liked() { var b = q('.like-btn', likes); return !!b && b.getAttribute('aria-pressed') === 'true'; }
  function paint() {
    var b = q('[data-af="heart"]', bar), y = liked(), c = q('.like-count', likes);
    b.setAttribute('aria-pressed', String(y)); b.setAttribute('aria-label', y ? 'You gave this a heart' : 'Give this a heart'); q('.af-c', bar).textContent = c ? (c.textContent.match(/\d+/) || [''])[0] : '';
  }
  function show(v) {
    if (v === on) return; on = v; bar.classList.toggle('on', v);
    if (v) { paint(); if (!counted) { counted = true; ev('after_bar', path); } }
  }
  function place() {
    var top = prose.getBoundingClientRect().top, end = box.getBoundingClientRect().top, y = W.pageYOffset, down = y > lastY + 4;
    var read = (innerHeight * 0.75 - top) / Math.max(1, end - top), busy = q('.nmx-cc,.nx-sheet:not([hidden]),.nx-panel:not([hidden]),.nx-pill:not([hidden])') || D.documentElement.classList.contains('nx-menu-open');
    lastY = y; clearTimeout(idle);
    if (read < 0.33 || end < innerHeight - 40 || busy || end - top < innerHeight * 1.5) return show(false);   // a page of a screen or two needs no bar
    if (down) { show(false); idle = setTimeout(place, 700); } else show(true);
  }

  /* ---------------------------------------------------------------- 3. one line, on its own */
  var tip = null, words = '';
  function plain(node) { var c = node.cloneNode(true); all('sup,.af-m,script,style', c).forEach(function (x) { x.remove(); }); return (c.textContent || '').replace(/\[\d+\]/g, '').replace(/\s+/g, ' ').trim(); }
  function at(t) {                                                        // the part of the address that opens the page at this line
    var w = t.split(' '), e = function (x) { return encodeURIComponent(x).replace(/-/g, '%2D'); };
    return '#:~:text=' + (w.length > 9 ? e(w.slice(0, 4).join(' ')) + ',' + e(w.slice(-4).join(' ')) : e(t));
  }
  function noTip() { if (tip) { tip.remove(); tip = null; } }
  function line(t, r) {
    noTip(); if (t.length < 18 || t.length > 320) return; words = t;
    tip = D.createElement('div'); tip.className = 'af-tip'; tip.setAttribute('role', 'group'); tip.setAttribute('aria-label', 'Send this line');
    tip.innerHTML = '<a data-af="line" target="_blank" rel="noopener" href="' + esc(wa('“' + t + '”\n' + link('whatsapp', at(t)))) + '">' + logo('whatsapp') + 'Send this line</a>' +
      '<button type="button" data-af="linecopy" aria-label="Copy the line and its link">' + ic('copy') + '</button><button type="button" data-af="linecard" aria-label="Make a picture of it">' + ic('pic') + '</button>';
    D.body.appendChild(tip);
    var w = tip.offsetWidth, h = tip.offsetHeight, x = Math.max(10, Math.min(D.documentElement.clientWidth - w - 10, r.left + r.width / 2 - w / 2)), y = r.top > h + 90 ? r.top - h - 10 : r.bottom + 12;
    tip.style.left = Math.round(x + W.pageXOffset) + 'px'; tip.style.top = Math.round(y + W.pageYOffset) + 'px'; ev('line_open', path);
  }
  all('mark', prose).filter(function (m) { return !m.closest('a') && plain(m).length > 17 && !box.contains(m); }).slice(0, 4).forEach(function (m) {   // the marked lines get a small sign that they can be sent
    var b = D.createElement('button'); b.type = 'button'; b.className = 'af-m'; b.setAttribute('aria-label', 'Send this line'); b.innerHTML = ic('send'); m.appendChild(D.createTextNode('\u2060')); m.appendChild(b);
  });

  /* ---------------------------------------------------------------- 4. the story, or one line of it, as a picture */
  function img(u) { return new Promise(function (ok) { if (!u) return ok(null); var i = new Image(); i.onload = function () { ok(i); }; i.onerror = function () { ok(null); }; i.src = String(u).replace(/^https:\/\/(www\.)?labsnmx\.com/, ''); }); }
  function rows(g, t, w) { var o = [], l = ''; t.split(' ').forEach(function (x) { var n = l ? l + ' ' + x : x; if (l && g.measureText(n).width > w) { o.push(l); l = x; } else l = n; }); if (l) o.push(l); return o; }
  function picture(t) {                                                   // 1080 × 1920, clear at the top and bottom where the apps put their own buttons
    var hero = q('.post-hero img,.ns-fig img', art), F = D.fonts && D.fonts.load ? Promise.all([D.fonts.load('400 90px Liliana', 'Aa'), D.fonts.load('500 60px Inter', 'Aa'), D.fonts.load('600 40px Inter', 'Aa')]).catch(function () {}) : null;
    return Promise.all([img(meta('og:image') || (hero && (hero.currentSrc || hero.src))), img('/assets/nmx-logo.png'), F]).then(function (A) {
      var c = D.createElement('canvas'), g = c.getContext('2d'), p = A[0], y = 270, w = 920, h = 517; c.width = 1080; c.height = 1920;
      g.fillStyle = '#faf9f6'; g.fillRect(0, 0, 1080, 1920);
      if (p && p.naturalWidth) {
        var k = Math.max(w / p.naturalWidth, h / p.naturalHeight), dw = p.naturalWidth * k, dh = p.naturalHeight * k;
        g.save(); g.beginPath(); if (g.roundRect) g.roundRect(80, y, w, h, 44); else g.rect(80, y, w, h); g.clip(); g.drawImage(p, 80 + (w - dw) / 2, y + (h - dh) / 2, dw, dh); g.restore(); y += h + 70;
      } else y = 460;
      var s = t ? 72 : 104, face = t ? '500 ' : '400 ', fam = t ? 'px Inter, sans-serif' : 'px Liliana, Inter, sans-serif', L, room = 1480 - y - (t ? 130 : 0);
      for (;; s -= 4) { g.font = face + s + fam; L = rows(g, t ? '“' + t + '”' : TITLE, w); if (L.length * s * 1.2 <= room || s <= 38) break; }
      g.fillStyle = '#111110'; g.textBaseline = 'alphabetic'; L.forEach(function (x) { y += s * 1.2; g.fillText(x, 80, y - s * 0.22); });
      if (t) { g.font = '400 34px Inter, sans-serif'; g.fillStyle = '#6f6d67'; y += 34; rows(g, TITLE, w).slice(0, 2).forEach(function (x) { y += 46; g.fillText(x, 80, y); }); }
      g.fillStyle = '#ff5a2b'; g.fillRect(80, 1520, 96, 10); g.fillStyle = '#111110'; g.font = '600 40px Inter, sans-serif'; g.fillText('Read it on labsnmx.com', 80, 1596);
      if (A[1] && A[1].naturalWidth) g.drawImage(A[1], 1000 - 206, 1562, 206, 38);
      return new Promise(function (ok, no) { c.toBlob(function (b) { if (b) ok(b); else no(new Error('no picture')); }, 'image/jpeg', 0.92); });
    });
  }
  var made = {};
  function get(t) { var k = t || '*'; if (!made[k]) made[k] = picture(t).catch(function (e) { delete made[k]; throw e; }); return made[k]; }
  function card(t, b) {
    var s = b && q('span', b), was = s ? s.textContent : '';
    function say(m) { if (b) b.disabled = false; if (s) { s.textContent = m || was; if (m) setTimeout(function () { s.textContent = was; }, 2800); } }
    if (b) b.disabled = true; if (s) s.textContent = 'Making it…';
    return get(t).then(function (blob) {
      var f = new File([blob], slug.slice(0, 50) + '.jpg', { type: 'image/jpeg' }), how = t ? 'line_picture' : 'picture';
      copy(link('status')).catch(function () {});
      if (phone && navigator.canShare && navigator.canShare({ files: [f] })) return navigator.share({ files: [f] }).then(function () { say('Link copied too'); sent(how); }, function (e) { say(e && e.name === 'NotAllowedError' ? 'Ready, tap again' : ''); });
      var a = D.createElement('a'); a.href = W.URL.createObjectURL(blob); a.download = f.name; D.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { W.URL.revokeObjectURL(a.href); }, 3e4); say('Saved, link copied'); sent(how);
    }).catch(function () { say('Try again'); });
  }

  function more() {
    if (phone && navigator.share) return navigator.share({ title: TITLE, url: link('phone') }).then(function () { sent('device'); }).catch(function () {});
    if (W.NMX_ENGAGE && W.NMX_ENGAGE.share) return W.NMX_ENGAGE.share();
    copy(link('copy')).then(function () { sent('copy'); });
  }
  function said(b, m, back) { var s = q('span', b); s.textContent = m; setTimeout(function () { s.textContent = back; }, 2200); }

  D.addEventListener('click', function (e) {
    var el = e.target.closest ? e.target : null; if (!el) return;
    var m = el.closest('.prose mark'), b = el.closest('[data-af]'), a = b && b.getAttribute('data-af'), st;
    if (!b) { if (m && !el.closest('a') && !box.contains(m)) return line(plain(m), m.getBoundingClientRect()); if (tip && !tip.contains(el)) noTip(); return; }
    if (a === 'whatsapp') sent('whatsapp');
    else if (a === 'copy') copy(link('copy')).then(function () { said(b, 'Copied', 'Copy link'); sent('copy'); }, function () { W.prompt('Copy this link:', ADDR); });
    else if (a === 'card') card('', b);
    else if (a === 'more' || a === 'send') more();
    else if (a === 'heart') { var h = q('.like-btn', likes); if (h) h.click(); if (liked() && !calm) { b.classList.remove('pop'); void b.offsetWidth; b.classList.add('pop'); } }
    else if (a === 'line') { sent('line_whatsapp'); setTimeout(noTip, 200); }
    else if (a === 'linecopy') copy('“' + words + '”\n' + link('copy', at(words))).then(function () { b.classList.add('ok'); sent('line_copy'); setTimeout(noTip, 700); }, noTip);
    else if (a === 'linecard') card(words, b).then(noTip);
    else if (a === 'follow') { ev('follow_tap', b.getAttribute('data-k') + '|after|' + path); setTimeout(function () { q('.af-n', box).hidden = true; }, 600); }
    else if (a === 'no') { st = rd(KEY); st.no = Date.now(); wr(KEY, st); ev('follow_no', path); q('.af-n', box).hidden = true; }
  });
  D.addEventListener('nmx:heart', function (e) { paint(); if (e.detail && e.detail.tap && e.detail.on) { ev('heart', path); setTimeout(function () { next('heart'); }, 700); } });
  D.addEventListener('keydown', function (e) { if (e.key === 'Escape') noTip(); });
  if (!phone) D.addEventListener('mouseup', function () {                 // a phone has its own menu for a selected line
    setTimeout(function () {
      var s = W.getSelection && getSelection(); if (!s || s.isCollapsed || !s.rangeCount || !prose.contains(s.anchorNode) || box.contains(s.anchorNode)) return;
      var r = s.getRangeAt(0); line(plain(r.cloneContents()), r.getBoundingClientRect());
    }, 10);
  });

  /* ---------------------------------------------------------------- looks */
  var css = D.createElement('style'); css.textContent = [
    '.nx-sharerow{display:none!important}',                               // one place to share, not two
    '.af{--b:#fff;--g:#efe9dd;--i:#111110;--m:#6f6d67;--k:#111110;--kt:#fff;margin:44px 0 40px;padding:26px;border-radius:28px;background:var(--g);color:var(--i);display:grid;gap:20px}',
    '.af *{box-sizing:border-box}',
    '.af .likes,.af .likes.likes--end{width:100%;margin:0;padding:0;border:0;display:flex;flex-wrap:wrap;gap:14px 18px;align-items:center;justify-content:space-between}',
    '.af .likes-h{flex:1 1 220px;margin:0;font-family:var(--font-display,inherit);font-weight:400;font-size:28px;line-height:1.12;letter-spacing:-.015em;color:var(--i)}',
    '.af .likes-row{flex:none;width:auto;gap:0}.af .like-say{display:none}',
    '.af-s{border-top:1px solid rgba(127,120,105,.26);padding-top:20px}.af .af-w{margin:0 0 14px;font-size:16px;line-height:1.5;color:var(--i)}',
    '.af-r{display:flex;flex-wrap:wrap;gap:8px}',
    '.af .af-b{appearance:none;border:0;font:600 14px/1 var(--font-body,Inter,sans-serif);display:inline-flex;align-items:center;justify-content:center;gap:9px;min-height:46px;padding:0 18px;border-radius:999px;background:var(--b);color:var(--i);text-decoration:none;cursor:pointer}',
    '.af .af-b.go{background:var(--k);color:var(--kt)}.af .af-b:disabled{opacity:.6;cursor:default}',
    '.af svg,.af-bar svg,.af-tip svg,.af-m svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;flex:none}.af .like-heart svg{stroke:none}.af .like-heart .lh-line{stroke:currentColor}',
    '.af-b:focus-visible,.af-bar button:focus-visible,.af-tip :focus-visible,.af-x:focus-visible,.af-m:focus-visible{outline:2px solid #ff5a2b;outline-offset:3px}',
    '.af-lg{width:20px;height:20px;flex:none;background:currentColor;-webkit-mask:var(--l) center/contain no-repeat;mask:var(--l) center/contain no-repeat}',
    '.af-n{display:grid;grid-template-columns:auto minmax(0,1fr) auto auto;gap:14px;align-items:center;background:var(--b);border-radius:22px;padding:14px 10px 14px 18px}.af-n[hidden]{display:none}.af-n>.af-lg,.af .af-n>svg{width:26px;height:26px}',
    '.af-n b{display:block;font-size:15.5px;line-height:1.35}.af-n div span{display:block;font-size:14px;line-height:1.45;color:var(--m)}',
    '.af-x{appearance:none;border:0;background:none;color:var(--m);width:40px;height:40px;border-radius:50%;display:grid;place-items:center;cursor:pointer}',
    '.af-n.in{animation:afIn .4s cubic-bezier(.2,.7,.2,1) both}@keyframes afIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}',
    '.af-bar,.af-tip{--p:#111110;--t:#fff;display:flex;align-items:center;gap:2px;padding:4px;border-radius:999px;background:var(--p);color:var(--t);box-shadow:0 12px 32px rgba(17,17,16,.28)}',
    '.af-bar{position:fixed;z-index:69;left:max(16px,env(safe-area-inset-left,0px));bottom:calc(16px + env(safe-area-inset-bottom,0px));opacity:0;visibility:hidden;transform:translateY(14px);transition:opacity .24s,transform .24s,visibility 0s .24s}',
    '.af-bar.on{opacity:1;visibility:visible;transform:none;transition:opacity .24s,transform .24s}body:has(.player:not([hidden])) .af-bar{bottom:calc(84px + env(safe-area-inset-bottom,0px))}',
    '.af-bar button,.af-tip a,.af-tip button{appearance:none;border:0;background:transparent;color:var(--t);text-decoration:none;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:7px;height:40px;min-width:40px;padding:0 12px;border-radius:999px;font:600 13px/1 var(--font-body,Inter,sans-serif)}',
    '.af-bar i{width:1px;height:18px;background:currentColor;opacity:.25}.af-c:empty{display:none}.af-bar [aria-pressed="true"] svg{fill:#ff5d76;stroke:#ff5d76}.af-bar .pop svg{animation:afPop .45s cubic-bezier(.2,1.6,.4,1)}@keyframes afPop{40%{transform:scale(1.45)}}',
    '.af-tip{position:absolute;z-index:71;animation:afIn .18s both}.af-tip .ok{background:rgba(127,127,127,.3)}.prose mark:has(.af-m){cursor:pointer}',
    '.af-m{appearance:none;border:0;background:none;color:inherit;padding:4px 2px 4px 6px;margin:-4px 0;cursor:pointer;vertical-align:-3px;opacity:.55;line-height:0}.af-m svg{width:16px;height:16px}.af-m:hover{opacity:1}',
    ':root[data-theme="dark"] .af{--g:#1f1d19;--b:#2c2a25;--i:#f1eee7;--m:#a7a49c;--k:#f1eee7;--kt:#161615}:root[data-theme="dark"] .af-bar,:root[data-theme="dark"] .af-tip{--p:#f1eee7;--t:#111110}:root[data-theme="dark"] .af-bar [aria-pressed="true"] svg{fill:#d8405a;stroke:#d8405a}',
    ':root[data-theme="dark"] .af .like-btn[aria-pressed="true"]{background:rgba(216,64,90,.16);border-color:rgba(216,64,90,.45);color:#ffb3c1}@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .af .like-btn[aria-pressed="true"]{background:rgba(216,64,90,.16);border-color:rgba(216,64,90,.45);color:#ffb3c1}}',
    '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .af{--g:#1f1d19;--b:#2c2a25;--i:#f1eee7;--m:#a7a49c;--k:#f1eee7;--kt:#161615}:root:not([data-theme="light"]) .af-bar,:root:not([data-theme="light"]) .af-tip{--p:#f1eee7;--t:#111110}}',
    '@media (max-width:640px){.af{margin:36px -6px 34px;padding:22px 18px 18px;border-radius:26px;gap:18px}.af .likes-h{font-size:25px;flex-basis:100%}.af-s{padding-top:18px}',
    '.af-r{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}.af-r .af-b{flex-direction:column;gap:8px;min-height:74px;padding:10px 4px;border-radius:20px;font-size:12.2px;line-height:1.2;text-align:center}',
    '.af-n{grid-template-columns:auto minmax(0,1fr) auto;padding:16px}.af-n .af-b{grid-column:1/-1;grid-row:2}.af-n .af-x{margin:-8px -8px 0 0;align-self:start}}',
    '@media print{.af,.af-bar,.af-tip,.af-m{display:none!important}}@media (prefers-reduced-motion:reduce){.af-bar,.af-bar.on{transition:none}.af-n.in,.af-tip,.af-bar .pop svg{animation:none}}'
  ].join('\n'); D.head.appendChild(css);

  mount(); D.body.appendChild(bar); paint(); place();
  addEventListener('scroll', place, { passive: true }); addEventListener('resize', place); addEventListener('nmx:consent', function () { setTimeout(place, 60); });
  if (W.IntersectionObserver) {
    new IntersectionObserver(function (en, ob) {                          // the end of the story is on screen
      if (!en[0].isIntersecting) return; ob.disconnect(); ev('after_seen', path); setTimeout(regular, 1500);
      if (phone && navigator.canShare) (W.requestIdleCallback || setTimeout)(function () { get('').catch(function () {}); });   // ready before it's asked for: a phone only shares right after a tap
    }, { threshold: 0.4 }).observe(box);
  }
  W.NMX_AFTER = { next: next, picture: picture, box: box };
})();
