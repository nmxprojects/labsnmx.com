/* v163 (31 Dec 2026): a brand on the affiliate page, and the product cards. One drawing for his private page (/dashboard/affiliate/), the page a brand gets to see
   (/sample/) and the Creator's preview; the public pages get the same markup from scripts/affiliate_v162.py, which reads the bottle and jar shapes from here. Copies a code, remembers
   nothing about anybody, and counts a copied code or an opened shop the way the site counts everything else. */
(function () {
  'use strict';
  var SHAPES = /*SHAPES*/{
    "jar": "<rect class=\"a\" x=\"24\" y=\"88\" width=\"72\" height=\"22\" rx=\"5\"/><path class=\"b\" d=\"M20 110h80v34a12 12 0 0 1-12 12H32a12 12 0 0 1-12-12z\"/><rect class=\"c\" x=\"34\" y=\"122\" width=\"52\" height=\"20\" rx=\"2\"/>",
    "tube": "<path class=\"b\" d=\"M28 22h64l-9 108H37z\"/><path class=\"a\" d=\"M26 14h68v10H26zM40 130h40v20a6 6 0 0 1-6 6H46a6 6 0 0 1-6-6z\"/><path class=\"c\" d=\"M39 52h42l-3.500 44H42.500z\"/>",
    "dropper": "<path class=\"a\" d=\"M52 18a8 8 0 0 1 16 0v18H52z\"/><rect class=\"a\" x=\"45\" y=\"36\" width=\"30\" height=\"18\" rx=\"3\"/><path class=\"b\" d=\"M46 54h28v5c8 3 12 8 12 16v69a12 12 0 0 1-12 12H46a12 12 0 0 1-12-12V75c0-8 4-13 12-16z\"/><rect class=\"c\" x=\"42\" y=\"92\" width=\"36\" height=\"40\" rx=\"2\"/>",
    "pump": "<path class=\"a\" d=\"M36 14h32a6 6 0 0 1 6 6v6H64v16h-9V26H36zM46 42h28v16H46z\"/><path class=\"b\" d=\"M42 58h36c6 0 10 4 10 10v76a12 12 0 0 1-12 12H44a12 12 0 0 1-12-12V68c0-6 4-10 10-10z\"/><rect class=\"c\" x=\"41\" y=\"84\" width=\"38\" height=\"46\" rx=\"2\"/>",
    "spray": "<path class=\"a\" d=\"M44 24a8 8 0 0 1 8-8h16a8 8 0 0 1 8 8v32H44z\"/><path class=\"b\" d=\"M40 56h40c4 0 6 2 6 6v82a12 12 0 0 1-12 12H46a12 12 0 0 1-12-12V62c0-4 2-6 6-6z\"/><rect class=\"c\" x=\"42\" y=\"80\" width=\"36\" height=\"50\" rx=\"2\"/>",
    "stick": "<path class=\"a\" d=\"M46 40a6 6 0 0 1 6-6h16a6 6 0 0 1 6 6v44H46z\"/><path class=\"b\" d=\"M43 84h34v66a6 6 0 0 1-6 6H49a6 6 0 0 1-6-6z\"/><rect class=\"c\" x=\"50\" y=\"100\" width=\"20\" height=\"36\" rx=\"2\"/>",
    "set": "<path class=\"a\" d=\"M23 52h16v14H23zM76 84h34v12H76z\"/><path class=\"b\" d=\"M20 66h22c5 0 8 3 8 8v72a10 10 0 0 1-10 10H22a10 10 0 0 1-10-10V74c0-5 3-8 8-8zM72 96h42v50a10 10 0 0 1-10 10H82a10 10 0 0 1-10-10z\"/><path class=\"a\" d=\"M54 108h14v48H54z\"/><path class=\"c\" d=\"M19 88h24v38H19zM80 110h26v24H80z\"/>",
    "box": "<path class=\"b\" d=\"M18 62h84v94H18z\"/><path class=\"a\" d=\"M12 44h96v20H12z\"/><path class=\"c\" d=\"M52 44h16v112H52z\"/>",
    "book": "<path class=\"b\" d=\"M28 40h64a4 4 0 0 1 4 4v108a4 4 0 0 1-4 4H28z\"/><path class=\"a\" d=\"M20 46a6 6 0 0 1 6-6h8v116h-8a6 6 0 0 1-6-6z\"/><path class=\"c\" d=\"M46 62h38v30H46z\"/>",
    "app": "<rect class=\"b\" x=\"16\" y=\"68\" width=\"88\" height=\"88\" rx=\"22\"/><path class=\"c\" d=\"M38 98h44v10H38zM38 118h28v10H38z\"/>",
    "bag": "<path class=\"a\" d=\"M38 64V48a22 22 0 0 1 44 0v16h-9V48a13 13 0 0 0-26 0v16z\"/><path class=\"b\" d=\"M22 62h76l7 94H15z\"/><rect class=\"c\" x=\"41\" y=\"94\" width=\"38\" height=\"30\" rx=\"2\"/>",
    "thing": "<path class=\"b\" d=\"M60 40c26 0 44 22 44 58 0 34-18 58-44 58s-44-24-44-58c0-36 18-58 44-58z\"/><path class=\"c\" d=\"M36 92h48v16H36z\"/>"
  }/*END*/;
  var MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  function e(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;' }[c]; }); }
  function day(d) { var m = /^(\d{4})-(\d\d)-(\d\d)/.exec(String(d || '')); return m ? Number(m[3]) + ' ' + MON[Number(m[2]) - 1] + ' ' + m[1] : ''; }
  function today() { return new Date(Date.now() + 198e5).toISOString().slice(0, 10); }
  function host(u) { var m = /^https?:\/\/(?:www\.)?([^\/?#:]+)/i.exec(String(u || '')); return m ? m[1].toLowerCase() : ''; }
  function col(c, d) { return /^#[0-9a-f]{6}$/i.test(c || '') ? c : d; }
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
  function draw(k) { return '<svg viewBox="0 0 120 160" aria-hidden="true" focusable="false">' + (SHAPES[k] || SHAPES.thing) + '</svg>'; }
  function vars(b) { return '--sf:' + col(b.bg, '#e4e7f2') + ';--si:' + col(b.ink, '#000f52') + ';--s1:' + col(b.c1, col(b.ink, '#000f52')) + ';--s2:' + col(b.c2, '#8a93c9') + ';--s3:' + col(b.c3, '#ffffff'); }
  function pic(b, p) { return /^\/assets\/[\w\/.-]+\.(?:webp|png|jpe?g)$/.test(p.img || '') ? '<img src="' + e(p.img) + '" alt="" loading="lazy" decoding="async">' : draw(p.kind); }
  function out(b, id, u) { return 'href="' + e(buy(b, u)) + '" target="_blank" rel="sponsored noopener" data-aff="' + e(b.id + '|' + id) + '"'; }
  function tag(b) {
    b = deal(b); var g = b.gives ? e(b.gives) : '', t = b.until && on(b) ? (g ? ' until ' : 'Until ') + day(b.until) : '';
    return b.code && on(b) ? '<button type="button" class="tg" data-code="' + e(b.code) + '" data-brand="' + e(b.id) + '"><span class="tg-b"><span class="tg-g">' + (g + t || 'Our code') + '</span><strong>' + e(b.code) + '</strong><span class="tg-s" data-say aria-live="polite">Tap to copy</span></span></button>' : '';
  }
  /* one brand: who it is, its code if there is one, and the way to its own page. A press anywhere on it goes there */
  function shelf(b, used) {
    return '<section class="sf" id="' + e(b.id) + '" style="' + vars(b) + '" aria-labelledby="sf-' + e(b.id) + '">\n<div class="sf-n"><h2 id="sf-' + e(b.id) + '">' + e(b.name) + '</h2>' + (b.what ? '<p>' + e(b.what) + '</p>' : '') + (b.tried ? '<p class="sf-t">' + e(b.tried) + '</p>' : '') + '<p class="sf-w"><a class="sf-go" ' + out(b, 'shop', b.url) + '>Visit ' + e(b.name) + '</a></p></div>' + tag(b) + '\n' +
      ((used || []).length ? '<p class="sf-u">Where we wrote about it: ' + used.map(function (u) { return '<a href="' + e(u.path) + '">' + e(u.title) + '</a>'; }).join(', ') + '</p>\n' : '') + '</section>';
  }
  function card(b, id) {
    b = deal(b); var shop = id === 'shop', p = shop ? { id: 'shop', name: b.name, what: b.what, kind: 'bag', url: b.url } : (b.products || []).filter(function (x) { return x.id === id; })[0]; if (!p) return '';
    return '<span class="prd-v">' + pic(b, p) + '</span><div class="prd-x"><p class="prd-n">' + e(p.name) + '</p>' + (p.what ? '<p class="prd-w">' + e(p.what) + '</p>' : '') + (p.price ? '<p class="prd-p">' + e(p.price) + ' at ' + e(b.name) + (p.on ? ' on ' + day(p.on) : '') + '</p>' : '') + '<p class="prd-b"><a ' + out(b, p.id, p.url) + '>' + (shop ? 'Visit ' : 'See it at ') + e(b.name) + '</a>' + (b.code && on(b) ? '<button type="button" data-code="' + e(b.code) + '" data-brand="' + e(b.id) + '"><span data-say aria-live="polite">Copy code ' + e(b.code) + '</span></button>' + (b.gives ? '<span>' + e(b.gives) + '</span>' : '') : '') + '</p><p class="prd-s">Affiliate link. If you buy through it, ' + e(b.name) + ' pays us a small commission.</p></div>';
  }
  /* the line above an article or a lesson. "pays" is about a sale, so it may only stand for brands that pay per sale */
  function label(L, lesson) {
    L = L.map(deal); var N = L.map(function (b) { return e(b.name); }), n = N.length > 1 ? N.slice(0, -1).join(', ') + ' and ' + N[N.length - 1] : N[0], C = L.filter(function (b) { return b.code && on(b); });
    return '<p class="ptn" id="affiliate-label"><b>Affiliate</b> This ' + (lesson ? 'lesson' : 'article') + ' has affiliate links to ' + n + '. If you buy through one, ' + (L.length > 1 ? 'that' : 'the') + ' brand pays us a small commission. You don’t pay more, and what we think of it is our own.' +
      C.map(function (b) { return ' With the code <strong>' + e(b.code) + '</strong> you get ' + (b.gives ? e(b.gives) : 'a discount') + ' at ' + e(b.name) + (b.until ? ' until ' + day(b.until) : '') + '.'; }).join('') + '</p>';
  }
  /* does a press on a link in the text count for us? */
  function counts(b) { b = deal(b); return !!(way(b) || (b.code && on(b))); }
  function at(b, u) { var h = host(u), m = host(b.url); return !!h && (h === m || h.slice(-m.length - 1) === '.' + m || (b.link && u === b.link)); }
  window.NMX_SHELF = { shelf: shelf, card: card, deal: deal, kind: kind, label: label, counts: counts, at: at, vars: vars, draw: draw, buy: buy, strip: strip, way: way, day: day, on: on, kinds: Object.keys(SHAPES) };

  function ev(t, d) { try { if (typeof window.nmxEvent === 'function') window.nmxEvent(t, d); } catch (x) {} }
  document.addEventListener('click', function (x) {
    var t = x.target, b = t.closest && t.closest('button[data-code]'), a;
    if (b) {
      var c = b.getAttribute('data-code'), say = b.querySelector('[data-say]'), was = say.getAttribute('data-was') || say.textContent; say.setAttribute('data-was', was);
      var ok = function () { say.textContent = 'Copied'; b.classList.remove('on'); void b.offsetWidth; b.classList.add('on'); clearTimeout(b.__t); b.__t = setTimeout(function () { say.textContent = was; b.classList.remove('on'); }, 2600); ev('aff_copy', b.getAttribute('data-brand') + '|' + c); }, no = function () { say.textContent = 'Write it down: ' + c; };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(c).then(ok, no); else no(); return;
    }
    a = t.closest && t.closest('a[data-aff]'); if (a) { ev('aff_click', a.getAttribute('data-aff')); return; }
  });
})();
