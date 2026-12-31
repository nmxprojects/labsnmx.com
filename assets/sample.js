/* v151: opens a private preview with the key in the link (labsnmx.com/sample/#…). The key never leaves this page except to our own backend,
   and nothing on this page counts visitors or loads ads. */
(function () {
  'use strict';
  var D = document, box = D.getElementById('smp'), api = D.body.getAttribute('data-api'), key = (/^#([0-9a-f]{32})$/.exec(location.hash) || [])[1] || '', own = '';
  try { own = localStorage.getItem('nmxp-session') ? '1' : ''; } catch (e) {}
  function el(t, c, x) { var n = D.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; }
  function say(b, t) { box.textContent = ''; var p = el('p', 'smp-wait'); p.appendChild(el('b', '', b)); p.appendChild(D.createTextNode(t)); box.appendChild(p); }
  function post(o) { return fetch(api, { method: 'POST', body: new URLSearchParams(o), referrerPolicy: 'no-referrer' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  function day(t) { return new Date(t).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }); }
  /* only plain article tags come through, and only links and pictures that are safe */
  var OK = { P: 1, H2: 1, H3: 1, H4: 1, UL: 1, OL: 1, LI: 1, A: 1, STRONG: 1, B: 1, EM: 1, I: 1, BR: 1, BLOCKQUOTE: 1, FIGURE: 1, FIGCAPTION: 1, IMG: 1, TABLE: 1, THEAD: 1, TBODY: 1, TR: 1, TH: 1, TD: 1, SUP: 1 };
  function clean(from, to) {
    Array.prototype.forEach.call(from.childNodes, function (n) {
      if (n.nodeType === 3) return void to.appendChild(D.createTextNode(n.nodeValue)); if (n.nodeType !== 1 || /^(SCRIPT|STYLE|IFRAME|OBJECT|TEMPLATE|SVG|FORM)$/i.test(n.tagName)) return;
      if (n.tagName === 'FIGURE' && n.getAttribute('data-video')) { var v = video(n.getAttribute('data-video'), n.getAttribute('data-tall') === '1', ''); if (v) to.appendChild(v); return; }
      if (n.tagName === 'DIV' && n.getAttribute('data-gap')) return void to.appendChild(el('p', 'smp-gap', n.getAttribute('data-gap')));
      if (!OK[n.tagName]) return clean(n, to); var c = D.createElement(n.tagName), u;
      if (n.tagName === 'A') { u = n.getAttribute('href') || ''; if (/^(https?:\/\/|\/)/i.test(u)) { c.href = u; c.target = '_blank'; c.rel = 'noopener noreferrer'; } }
      if (n.tagName === 'IMG') { u = n.getAttribute('src') || ''; if (!/^(data:image\/(jpeg|png|webp);base64,|https:\/\/labsnmx\.com\/|\/assets\/)/.test(u)) return; c.src = u; c.alt = n.getAttribute('alt') || ''; c.loading = 'lazy'; }
      if (/^T[HD]$/.test(n.tagName)) ['colspan', 'rowspan'].forEach(function (k) { if (/^\d+$/.test(n.getAttribute(k) || '')) c.setAttribute(k, n.getAttribute(k)); });
      clean(n, c); to.appendChild(c);
    });
  }
  function video(id, tall, title) {                                    // youtube:<id> or drive:<id>
    var m = /^(youtube|drive):([\w-]{6,80})$/.exec(id || ''); if (!m) return null; var f = el('figure', 'video smp-vid'), w = el('div', 'video-frame'), i = el('iframe');
    if (tall) { w.style.aspectRatio = '9/16'; w.style.maxWidth = '360px'; w.style.margin = '0 auto'; } i.src = m[1] === 'youtube' ? 'https://www.youtube-nocookie.com/embed/' + m[2] : 'https://drive.google.com/file/d/' + m[2] + '/preview';
    i.title = title || 'The video'; i.loading = 'lazy'; i.allowFullscreen = true; i.setAttribute('allow', 'fullscreen; encrypted-media; picture-in-picture'); i.referrerPolicy = 'strict-origin-when-cross-origin'; f.setAttribute('data-link', m[1] === 'youtube' ? 'https://youtu.be/' + m[2] : 'https://drive.google.com/file/d/' + m[2] + '/view'); w.appendChild(i); f.appendChild(w); return f;
  }
  function show(j) {
    var P = j.page || {}, facts = (P.facts || []).filter(function (f) { return f && f.v; }), marks = {}; box.textContent = ''; D.title = P.title + ' | A private preview'; D.getElementById('smpPdf').hidden = false;
    var top = el('p', 'smp-for'); top.appendChild(el('b', '', 'A private preview for ' + j.brand + '. ')); top.appendChild(D.createTextNode((P.by || 'Neeraj') + ' from NMX Labs made this page for you. It isn’t public yet, so please keep the link to yourselves. It works until ' + day(j.until) + '.')); box.appendChild(top);
    var a = el('article'), h = el('header', 'article-head'); a.id = 'article'; h.appendChild(el('h1', '', P.title)); if (P.dek) h.appendChild(el('p', 'dek', P.dek));
    if (P.byline) h.appendChild(el('div', 'byline', P.byline)); if (P.line) { var l = el('p', 'ptn'); l.appendChild(el('b', '', P.word || 'Partnership')); l.appendChild(D.createTextNode(' ' + P.line)); h.appendChild(l); } a.appendChild(h);
    if (facts.length) a.appendChild(list());                             // first: it's what they came for
    if (/^(data:image\/(jpeg|png|webp);base64,|\/assets\/)/.test(P.pic || '')) { var g = el('figure', 'post-hero'), im = el('img'); im.src = P.pic; im.alt = P.pic_alt || ''; g.appendChild(im); a.appendChild(g); }
    var vid = P.video && video(P.video.id, P.video.tall, P.video.title); if (vid) { var vb = el('div', 'smp-box'); vb.appendChild(vid); a.appendChild(vb); }
    function list() {
      var s = el('section', 'smp-box'); s.appendChild(el('h2', '', 'Please check these facts')); s.appendChild(el('p', '', 'This is what we’re going to publish about ' + j.brand + '. One tap for each is enough.'));
      var ul = el('ul', 'smp-f'); facts.forEach(function (f, i) {
        var li = el('li'), d = el('div'), yn = el('div', 'smp-yn'), ta = el('textarea'); d.appendChild(el('span', '', f.k || 'Fact')); d.appendChild(el('strong', '', f.v)); ta.hidden = true; ta.rows = 2; ta.placeholder = 'What should it say?'; ta.setAttribute('aria-label', 'What should it say: ' + (f.k || f.v));
        yn.setAttribute('role', 'group'); yn.setAttribute('aria-label', f.k || f.v); [['ok', 'Right'], ['no', 'Needs a change']].forEach(function (b) { var n = el('button', '', b[1]); n.type = 'button'; n.setAttribute('aria-pressed', 'false'); n.addEventListener('click', function () { marks[i] = b[0]; Array.prototype.forEach.call(yn.children, function (x) { x.setAttribute('aria-pressed', String(x === n)); }); ta.hidden = b[0] !== 'no'; if (!ta.hidden) ta.focus(); word(); }); yn.appendChild(n); });
        f.ta = ta; li.appendChild(d); li.appendChild(yn); li.appendChild(ta); ul.appendChild(li);
      }); s.appendChild(ul); return s;
    }
    if (P.aff && window.NMX_SHELF) {                                      // v163: how a brand stands on the affiliate page, and inside an article
      var S = window.NMX_SHELF, w = el('div', 'af-s smp-aff'); w.innerHTML = S.shelf(P.aff); a.appendChild(w); a.appendChild(el('p', 'smp-in', 'And inside an article:')); var ca = el('aside', 'prd'); ca.setAttribute('style', S.vars(P.aff)); ca.innerHTML = S.card(P.aff, 'shop'); a.appendChild(ca);
    }
    if (P.html) { var pr = el('div', 'prose'), doc = new DOMParser().parseFromString('<body>' + P.html + '</body>', 'text/html'); clean(doc.body, pr); a.appendChild(pr); }
    box.appendChild(a);
    var z = el('section', 'smp-say'), fm = el('form'), t1 = el('textarea'), t2 = el('input'), hp = el('input'), go = el('button', 'smp-go'), st = el('p', 'smp-st'), lab = function (x, n) { var L = el('label', '', x); L.appendChild(n); return L; };
    z.appendChild(el('h2', '', 'Your answer')); z.appendChild(el('p', '', (j.answered ? 'You sent an answer on ' + day(j.answered) + '. You can send another one. ' : '') + 'You’re checking the facts. What we think of the product stays our own, the good and the not so good.'));
    t1.rows = 3; t2.type = 'text'; t2.autocomplete = 'given-name'; t2.maxLength = 60; hp.type = 'text'; hp.tabIndex = -1; hp.autocomplete = 'off'; hp.name = 'website'; hp.className = 'smp-hp'; hp.setAttribute('aria-hidden', 'true'); go.type = 'submit'; st.setAttribute('role', 'status');
    fm.appendChild(lab('Anything else we should know?', t1)); fm.appendChild(lab('Your name', t2)); fm.appendChild(hp); fm.appendChild(go); fm.appendChild(st); z.appendChild(fm); box.appendChild(z);
    function wrong() { return facts.some(function (f, i) { return marks[i] === 'no'; }); } function word() { go.textContent = wrong() ? 'Send the changes' : facts.length ? 'The facts are right' : 'Send'; } word();
    t1.addEventListener('input', word);
    fm.addEventListener('submit', function (ev) {
      ev.preventDefault(); var L = facts.map(function (f, i) { return marks[i] === 'no' ? (f.k || 'Fact') + ': we wrote “' + f.v + '”. ' + (f.ta.value.trim() ? 'It should say: ' + f.ta.value.trim() : 'They say it’s wrong, without the right words.') : ''; }).filter(Boolean); if (t1.value.trim()) L.push(t1.value.trim());
      go.disabled = true; st.textContent = 'Sending…'; post({ action: 'sample_say', k: key, v: wrong() || (t1.value.trim() && !facts.length) ? 'change' : 'ok', text: L.join('\n').slice(0, 4000), name: t2.value.trim(), website: hp.value }).then(function (r) {
        go.disabled = false; if (r && r.ok) { fm.hidden = true; var th = el('p', 'smp-st', 'Thank you' + (t2.value.trim() ? ', ' + t2.value.trim() : '') + '. ' + (P.by || 'Neeraj') + ' has your answer.'); th.tabIndex = -1; z.appendChild(th); th.focus(); } else st.textContent = r && r.error === 'closed' ? 'This preview has been closed in the meantime. Please answer the mail instead.' : 'That didn’t go through. Please try again in a few minutes, or answer the mail.';
      }).catch(function () { go.disabled = false; st.textContent = 'That didn’t go through. Please check your connection and try again.'; });
    });
  }
  function open() {
    if (!key) return say('This link isn’t complete', 'Please open the whole link from our mail. It ends in a long row of letters and numbers.');
    post({ action: 'sample', k: key, own: own }).then(function (j) {
      if (j && j.ok && j.page) return show(j); var e = j && j.error;
      if (e === 'closed') say('This preview is closed', 'We’ve taken it down, most likely because the piece is live. You’ll find it on labsnmx.com.'); else if (e === 'over') say('This preview has run out', 'Answer our mail and we’ll open it again.'); else if (e === 'none') say('We can’t find this preview', 'Please check that the whole link was opened, or answer our mail.'); else say('The preview didn’t open just now', 'Please try again in a few minutes, or answer our mail.');
    }).catch(function () { say('The preview didn’t open', 'Please check your connection and reload the page.'); });
  }
  D.getElementById('smpPdf').addEventListener('click', function () { window.print(); }); window.addEventListener('hashchange', function () { location.reload(); }); open();
})();
