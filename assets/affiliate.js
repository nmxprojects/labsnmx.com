/* v166 (2 Jan 2027): a brand's box, in an article, in a lesson and on the affiliate page: as wide as the text, in the shape of our newsletter box, with the brand's logo and colours, two lines at
   the most, and one of our own cartoons looking over it. One drawing for the private page (/dashboard/affiliate/), the page a brand gets to see (/sample/), the Affiliate section
   and the Creator's preview; the public pages get the same markup from scripts/affiliate_v162.py. Copies a code, remembers nothing about anybody, and counts a copied code or an
   opened shop the way the site counts everything else. */
(function () {
  'use strict';
  /* our cartoons: the pictures in /assets/mascots/, as the build lists them. A public page never asks for the list, its box is finished */
  var CAST = ['chirpy_blue_bird_variant', 'dada_dev', 'kabir', 'young_man_coral_hoodie'].map(function (n) { return '/assets/mascots/small/' + n + '.webp'; }), ASKED = 0;
  function cast() {
    if (!ASKED) { ASKED = 1; try { fetch('/assets/mascots/cast.json', { cache: 'no-cache' }).then(function (r) { return r.json(); }).then(function (j) { if (j && j.cast && j.cast.length && String(j.cast) !== String(CAST)) { CAST = j.cast; document.dispatchEvent(new CustomEvent('nmx-cast')); } }).catch(function () {}); } catch (x) {} }
    return CAST.filter(function (u) { return !/-xmas\./i.test(u); });
  }
  function nick(u) { return u.replace(/^.*\/|\.\w+$/g, ''); }
  function who(k, c) { var L = cast(), n = 0, i, f = L.filter(function (u) { return c && nick(u) === c; })[0]; if (c === 'none' || f || !L.length) return f || ''; k = String(k || ''); for (i = 0; i < k.length; i++) n = (n * 31 + k.charCodeAt(i)) % 9973; return L[n % L.length]; }   // the same one for the same article, another one for the next
  var MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  function e(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;' }[c]; }); }
  function day(d) { var m = /^(\d{4})-(\d\d)-(\d\d)/.exec(String(d || '')); return m ? Number(m[3]) + ' ' + MON[Number(m[2]) - 1] + ' ' + m[1] : ''; }
  function today() { return new Date(Date.now() + 198e5).toISOString().slice(0, 10); }
  function host(u) { var m = /^https?:\/\/(?:www\.)?([^\/?#:]+)/i.exec(String(u || '')); return m ? m[1].toLowerCase() : ''; }
  function col(c, d) { return /^#[0-9a-f]{6}$/i.test(c || '') ? c : d; }
  function short(d) { var x = day(d).split(' '); return x[1] ? x[0] + ' ' + x[1].slice(0, 3) : ''; }
  function gift(b) { var g = String(b.gives || '').trim(); return /^(?:flat\s+)?(?:[₹$€£]\s?[\d.,]+|[\d.,]+\s?%)$/i.test(g) ? g + ' off' : g; }          // “20%” reads “20% off”
  function on(b) { return !b.until || b.until >= today(); }                       // a code that has run out is no longer offered

  /* what a press does for this brand, chosen in the Affiliate section: 'code' (a discount code), 'link' (the brand's own affiliate link), 'both', 'mark' (its page with our name
     at the end of the address) or 'plain'. deal() leaves only what belongs to that choice; the site gets the brand after deal(), so the build needs to know nothing about it */
  function kind(b) { return /^(code|link|both|mark|plain)$/.test(b.how || '') ? b.how : b.link && b.code ? 'both' : b.link ? 'link' : b.code ? 'code' : 'plain'; }
  function deal(b) {
    var k = kind(b), o = Object.assign({}, b); if (k !== 'code' && k !== 'both') { o.code = o.gives = o.until = ''; } if (k !== 'link' && k !== 'both') o.link = '';
    if (k === 'mark') { var m = String(b.mark || 'utm_source=nmxlabs&utm_medium=affiliate').trim().replace(/^[?&\s]+|\s+/g, ''), h = (/^https?:\/\/[^\/?#]+/i.exec(b.url || '') || [])[0]; if (m && h) o.link = h + '/?' + m; } o.how = ''; return o;
  }
  /* the address that counts for us. b.link is what the brand gave: a link to its own shop with something at the end (?ref=…), a discount link, or a link of a tracking service */
  function plain(u) { u = String(u || ''); var m = /^(https?:\/\/[^\/]+)\/discount\/[^?#\/]+(?:\?(?:.*&)?redirect=([^&#]+))?/i.exec(u); return m ? m[1] + (m[2] ? decodeURIComponent(m[2]) : '/') : u; }
  function way(b) {
    b = deal(b); var l = String(b.link || '').trim(), m; if (!l) return b.code && b.shopify && on(b) ? 'discount' : ''; if (host(l) !== host(b.url)) return 'one'; if ((m = /\/discount\/([^?#\/]+)/i.exec(l))) return 'discount'; return (/\?([^#]+)/.exec(l) || [])[1] ? 'end' : 'one';
  }
  function strip(b, u) { b = deal(b); u = plain(u); if (way(b) !== 'end') return u; var q = /\?([^#]+)/.exec(b.link)[1]; return u.replace(new RegExp('[?&]' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?=$|[&#])'), ''); }
  function buy(b, u) {
    b = deal(b); u = strip(b, u || b.url); var w = way(b), m; if (w === 'one') return b.link; if (w === 'end') return u.replace(/(#.*)?$/, function (h) { return (u.split('#')[0].indexOf('?') > -1 ? '&' : '?') + /\?([^#]+)/.exec(b.link)[1] + h; });
    if (w === 'discount') { m = /^(https?:\/\/[^\/]+)(\/.*)?$/i.exec(u); var c = (/\/discount\/([^?#\/]+)/i.exec(b.link || '') || [])[1] || encodeURIComponent(b.code); return m[1] + '/discount/' + c + (m[2] && m[2] !== '/' ? '?redirect=' + encodeURIComponent(m[2]).replace(/%2F/g, '/') : ''); } return u;
  }
  function light(c) { return (parseInt(c.slice(1, 3), 16) * 299 + parseInt(c.slice(3, 5), 16) * 587 + parseInt(c.slice(5, 7), 16) * 114) / 1000; }
  /* how it looks. The default is the brand's own: its two colours, as wide as the text, soft corners, no border, any of our cartoons on the left. b.look (the brand) and l (one
     article) change single things: "pal:dark;side:right;w:small;line:2;round:32;c:kabir". scripts/affiliate_v162.py reads the same words */
  var LOOK = { pal: /^(?:brand|soft|dark|white|#[0-9a-f]{6}-#[0-9a-f]{6})$/i, c: /^[a-z0-9_-]{1,60}$/i, side: /^(?:left|right)$/, w: /^(?:full|small)$/, line: /^[0-6]$/, round: /^(?:[0-9]|[1-3][0-9])$/ };
  function look() { var o = {}; [].forEach.call(arguments, function (t) { String(t || '').split(';').forEach(function (x) { var i = x.indexOf(':'), k = x.slice(0, i), v = x.slice(i + 1); if (i > 0 && LOOK.hasOwnProperty(k) && LOOK[k].test(v)) o[k] = v; }); }); return o; }
  function mix(c, k) { return '#' + [1, 3, 5].map(function (i) { var v = parseInt(c.slice(i, i + 2), 16); return ('0' + Math.floor(v + (255 - v) * k + 0.5).toString(16)).slice(-2); }).join(''); }
  function vars(b, l) {
    var o = look(b.look, l), f = col(b.bg, '#e4e7f2'), i = col(b.ink, '#000f52'), p = o.pal || 'brand', t, n = o.line || (p === 'white' ? '2' : '0');
    if (p === 'dark') { t = f; f = i; i = t; } if (p === 'soft') f = mix(f, 0.55); if (p === 'white') f = '#ffffff'; if (p.charAt(0) === '#') { f = p.slice(0, 7).toLowerCase(); i = p.slice(8).toLowerCase(); }
    return '--sf:' + f + ';--si:' + i + ';--sw:' + (light(i) < 150 ? '#ffffff' : '#111110') + (n !== '0' ? ';--sb:' + n + 'px' : '') + (o.round && o.round !== '20' ? ';--sr:' + o.round + 'px' : '') + (o.w === 'small' ? ';--sx:520px' : '') + (o.side === 'right' ? ';--kl:auto;--kr:28px' : '') + (o.c === 'none' ? ';--kp:0px' : '') +
      (light(f) < 120 ? ';--sc:#ffffff;--lb:' + col(b.bg, '#e4e7f2') + ';--lp:5px 10px;--lr:10px' : light(f) > 246 ? ';--sc:' + mix(i, 0.92) : '');          // on a dark box the logo keeps a light plate, on a white one the code gets a tint
  }
  var PIC = /^(?:\/assets\/[\w\/.-]+\.(?:webp|png|jpe?g)(?:\?v=\w+)?|data:image\/(?:webp|png|jpeg);base64,[A-Za-z0-9+\/=]+)$/;
  function logo(b, c) { return PIC.test(b.logo || '') ? '<img class="' + c + '" src="' + e(b.logo) + '" alt="' + e(b.name) + '" decoding="async">' : ''; }
  function out(b, id, u) { return 'href="' + e(buy(b, u)) + '" target="_blank" rel="sponsored noopener" data-aff="' + e(b.id + '|' + id) + '"'; }
  /* the box. o.h and o.s are the headline and the line written for this one article, o.c is the cartoon he chose for it, o.k is the page it stands on. Without words of its own
     the brand's two lines stand there. A line too long for the box is left out, never cut */
  function fits(t, n) { t = String(t || '').replace(/\s+/g, ' ').trim(); return t.length <= n ? t : ''; }
  function card(b, id, o) {
    b = deal(b); o = o || {}; var shop = id === 'shop', p = shop ? { id: 'shop', name: b.name, url: b.url } : (b.products || []).filter(function (x) { return x.id === id; })[0]; if (!p) return '';
    var m = who((o.k || '') + b.id, o.c || look(b.look, o.l).c), h = fits(o.h, 48) || (shop && fits(b.bh, 48)) || p.name, w = fits(o.s, 72) || (shop ? fits(b.bs, 72) || fits(b.what, 72) : fits(p.price ? p.price + (p.on ? ' on ' + day(p.on) : '') : p.what, 72)), c = b.code && on(b), t = c && b.until ? 'until ' + short(b.until) : '', a = out(b, p.id, p.url);
    return (m ? '<img class="prd-k" src="' + e(m) + '" alt="" loading="lazy" decoding="async">' : '') + '<div class="prd-b"><div class="prd-t">' + (logo(b, 'prd-l') || '<span class="prd-m">' + e(b.name) + '</span>') + '<span class="prd-g">Affiliate</span></div><p class="prd-h">' + e(h) + '</p>' + (w ? '<p class="prd-s">' + e(w) + '</p>' : '') + '<div class="prd-f">' +
      (c ? '<button type="button" class="prd-c" data-code="' + e(b.code) + '" data-brand="' + e(b.id) + '"><strong>' + e(b.code) + '</strong><span>' + e(gift(b) || 'our code') + (t ? '<i> ' + e(t) + '</i>' : '') + '</span><em data-say aria-live="polite">Copy</em></button>' : '<a class="prd-c" tabindex="-1" aria-hidden="true" ' + a + '>' + e(host(p.url)) + '</a>') +
      '<a class="prd-a" ' + a + '>Visit<span> ' + e(b.name) + '</span></a></div></div>';
  }
  /* on the affiliate page: the same box, and beside it what doesn't belong into it */
  function shelf(b, used) {
    used = used || []; var c = card(b, 'shop', { k: 'page' });
    return '<section class="af-i" id="' + e(b.id) + '" aria-label="' + e(b.name) + '">\n<aside class="prd" style="' + vars(b) + '">' + c + '</aside>\n<div class="af-u">' + (b.what ? '<p>' + e(b.what) + '</p>' : '') + (b.tried ? '<p>' + e(b.tried) + '</p>' : '') +
      (used.length ? '<p>We wrote about it:</p><ul class="af-a">' + used.slice(0, 3).map(function (u) { return '<li><a href="' + e(u.path) + '">' + (u.pic ? '<img src="' + e(u.pic) + '" alt="" loading="lazy" decoding="async">' : '') + '<span>' + e(u.title) + '</span></a></li>'; }).join('') + '</ul>' : '') + '</div>\n</section>';
  }
  /* the line above an article or a lesson, under its buttons. It may be said with a smile, but it has to say that the brand pays us, and it may only stand for brands that do */
  function label(L) {
    L = L.map(deal); var N = L.map(function (b) { return e(b.name); }), n = N.length > 1 ? N.slice(0, -1).join(', ') + ' and ' + N[N.length - 1] : N[0], C = L.filter(function (b) { return b.code && on(b); });
    return '<p class="ptn" id="affiliate-label"><a href="/affiliate/">Affiliate</a><span>Buy something through our ' + n + ' links and they pay for our chai. It won’t cost you a rupee more, and our opinion isn’t on the menu.' +
      C.map(function (b) { return ' <strong>' + e(b.code) + '</strong> gets you ' + (e(gift(b)) || 'a discount') + (L.length > 1 ? ' at ' + e(b.name) : '') + (b.until ? ' until ' + day(b.until) : '') + '.'; }).join('') + '</span></p>';
  }
  /* does a press on a link in the text count for us? */
  function counts(b) { b = deal(b); return !!(way(b) || (b.code && on(b))); }
  function at(b, u) { var h = host(u), m = host(b.url); return !!h && (h === m || h.slice(-m.length - 1) === '.' + m || (b.link && u === b.link)); }
  /* a whole article with everything on it, for the previews. off() takes off what the build has put on; fill() puts it on for these brands, live or not. The same steps as in the build */
  var HEAD = /<div class="byline">[\s\S]*?<\/div>(?:\s*<div class="tools"[^>]*>[\s\S]*?<\/div>)?/, SRC = /<p class="sources">[\s\S]*?<\/p>|<li id="note-\d+">[\s\S]*?<\/li>|<blockquote class="source-quote">[\s\S]*?<\/blockquote>|<(?:cite|figcaption)\b[\s\S]*?<\/(?:cite|figcaption)>/g, SLOT = /<aside class="prd"[^>]*?data-prd="([a-z0-9-]+)\/([a-z0-9-]+)"[^>]*>[\s\S]*?<\/aside>/gi;
  function un(t) { return String(t || '').replace(/&quot;/g, '"').replace(/&#(?:x27|39);/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&'); }
  function words(t) { var h = / data-h="([^"]*)"/.exec(t), s = / data-s="([^"]*)"/.exec(t), c = / data-c="([^"]*)"/.exec(t), l = / data-l="([^"]*)"/.exec(t); return { h: h ? un(h[1]) : '', s: s ? un(s[1]) : '', c: c ? un(c[1]) : '', l: l ? un(l[1]) : '' }; }
  function off(html) {
    html = html.replace(/<aside class="prd" data-prd="[^"]*" data-auto[^>]*>[\s\S]*?<\/aside>\n?/g, '').replace(/\n?[ \t]*<p class="ptn" id="affiliate-label">[\s\S]*?<\/p>/, '');
    return html.replace(/<a\b[^>]*\bdata-aff="[a-z0-9-]+\|text"[^>]*>/gi, function (t) { var to = / data-to="([^"]*)"/.exec(t); if (to) t = t.replace(/\bhref="[^"]*"/, 'href="' + to[1] + '"'); return t.replace(/ data-(?:aff|to)="[^"]*"/g, '').replace(/ rel="sponsored ?([^"]*)"/, function (m, r) { return r ? ' rel="' + r + '"' : ''; }); });
  }
  function spot(h, L) {                                                            // after the part in which the brand is first linked; not in the opening if it comes up again later
    var f = h.search(/<h2 id="(?!kt"|faq"|notes")/), i = L.filter(function (x) { return x > f; })[0]; if (i == null) i = L[0]; var r = h.slice(i).search(/<h2\b|<section\b/), p = h.indexOf('</p>', i); return r > -1 ? i + r : p > -1 ? p + 4 : h.length;
  }
  function links(html, b) {                                                        // where the text links to the brand. Sources and quotes don't count
    var a = html.indexOf('<article'), z = html.lastIndexOf('</article>'), t = html.replace(SRC, function (m) { return m.replace(/[\s\S]/g, ' '); }), L = [], re = /<a\b[^>]*\bhref="(https?:[^"]*)"[^>]*>/gi, m; if (a < 0 || z < a) { a = 0; z = html.length; }
    while ((m = re.exec(t))) if (m.index > a && m.index < z && !/ class="/.test(m[0]) && at(b, un(m[1]))) L.push(m.index); return L;
  }
  function fill(html, B) {
    var got = {}, key = (/<link rel="canonical" href="[^"]*\/([a-z0-9-]+)\/"/.exec(html) || [])[1] || ''; html = off(html); B = B.filter(function (b) { return b && b.id && b.name && b.url; });
    B.forEach(function (b) { if (!counts(b)) return; var L = links(html, b); if (!L.length) return; got[b.id] = 1; if (b.box !== 'off' && html.indexOf('data-prd="' + b.id + '/') < 0) { var i = spot(html, L); html = html.slice(0, i) + '<aside class="prd" data-prd="' + b.id + '/shop" data-auto></aside>\n' + html.slice(i); } });
    html = html.replace(SLOT, function (m, x, i) { var b = B.filter(function (y) { return y.id === x.toLowerCase(); })[0], w = words(m.split('>')[0]), c = b ? card(b, i.toLowerCase(), Object.assign(w, { k: key })) : ''; if (c) got[b.id] = 1; return m.split('>')[0].replace(/ style="[^"]*"| aria-label="[^"]*"/g, '') + (c ? ' style="' + vars(b, w.l) + '" aria-label="Affiliate link"' : '') + '>' + c + '</aside>'; });
    var L = B.filter(function (b) { return got[b.id]; }); if (!L.length) return html;
    if (html.indexOf('/assets/affiliate.css') < 0) html = html.replace('</head>', '<link rel="stylesheet" href="/assets/affiliate.css?v=166"></head>'); if (html.indexOf('/assets/affiliate.js') < 0) html = html.replace('</body>', '<script src="/assets/affiliate.js?v=166"><\/script></body>');          // the code can be copied in a preview too
    var up = L.every(function (b) { return b.live || b.state === 'live'; }); return html.replace(HEAD, function (m) { return m + '\n  ' + (up ? label(L) : label(L).replace('"/affiliate/"', '"/dashboard/affiliate/"')); });
  }
  window.NMX_SHELF = { shelf: shelf, card: card, deal: deal, off: off, fill: fill, links: links, words: words, light: light, look: look, kind: kind, label: label, counts: counts, at: at, vars: vars, logo: logo, cast: cast, nick: nick, buy: buy, strip: strip, way: way, day: day, on: on };

  function ev(t, d) { try { if (typeof window.nmxEvent === 'function') window.nmxEvent(t, d); } catch (x) {} }
  document.addEventListener('click', function (x) {
    var t = x.target, b = t.closest && t.closest('button[data-code]'), a;
    if (b) {
      var c = b.getAttribute('data-code'), say = b.querySelector('[data-say]'), was = say.getAttribute('data-was') || say.textContent; say.setAttribute('data-was', was);
      var ok = function () { say.textContent = 'Copied'; b.classList.remove('on'); void b.offsetWidth; b.classList.add('on'); clearTimeout(b.__t); b.__t = setTimeout(function () { say.textContent = was; b.classList.remove('on'); }, 2600); ev('aff_copy', b.getAttribute('data-brand') + '|' + c); }, no = function () { say.textContent = 'Write it down: ' + c; };
      var old = function () {                                              // a browser that keeps the clipboard shut: the way that always worked
        var i = document.createElement('textarea'), done = false; i.value = c; i.setAttribute('readonly', ''); i.style.cssText = 'position:fixed;left:-99px;top:0;width:1px;height:1px;opacity:0;font-size:16px'; document.body.appendChild(i); i.select(); i.setSelectionRange(0, c.length); try { done = document.execCommand('copy'); } catch (q) {} i.remove(); b.focus({ preventScroll: true }); if (done) ok(); else no();
      };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(c).then(ok, old); else old(); return;
    }
    a = t.closest && t.closest('a[data-aff]'); if (a) { ev('aff_click', a.getAttribute('data-aff')); return; }
  });
})();
