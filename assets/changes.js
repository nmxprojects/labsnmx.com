/* v167 (2 Jan 2027): what somebody changed in a text, word by word. The first-look page (assets/sample.js) uses it to show people their own changes, the Creator
   (dashboard/creator/edits.js) to show them to Neeraj and to put the ones he keeps into the article, without losing a link, a bold word or a source mark.
   No network, nothing is remembered here. window.NMX_CH. */
(function () {
  'use strict';
  var D = document, SKIP = 'sup,.sr-only,script,style,svg,button,.fl-x';
  /* the words of an element as people read them: one space between two words, source marks left out. map[i] says in which text node character i stands */
  function read(root, cites) {
    var W = D.createTreeWalker(root, 5, { acceptNode: function (n) { return n.nodeType === 1 ? (n.matches(SKIP) ? 2 : n.tagName === 'BR' ? 1 : 3) : 1; } }), n, raw = '', at = [], L = [], i, off = {};
    while ((n = W.nextNode())) { if (n.nodeType === 1) { raw += '\n'; at.push(null); continue; } for (i = 0; i < n.data.length; i++) at.push([n, i]); raw += n.data; L.push(n); }
    if (cites) raw.replace(/\s*\[\d{1,2}\](?!\()/g, function (m, p) { for (var k = p; k < p + m.length; k++) off[k] = 1; return m; });          // the Creator writes a source as [3]
    var s = '', map = [], gap = false; for (i = 0; i < raw.length; i++) { if (off[i]) continue; if (/\s/.test(raw[i])) { gap = s.length > 0 ? (gap || [at[i]]) : false; continue; } if (gap) { s += ' '; map.push(gap[0]); gap = false; } s += raw[i]; map.push(at[i]); }
    return { s: s, map: map, nodes: L };
  }
  function norm(t) { return String(t == null ? '' : t).replace(/\u200b|\ufeff/g, '').replace(/\s+/g, ' ').trim(); }
  function plain(html, cites) { var d = D.createElement('template'); d.innerHTML = String(html || ''); var b = D.createElement('div'); b.appendChild(d.content); return read(b, cites).s; }

  /* ---- the difference between two texts: [{ at, del, ins }], at counts in the old one */
  var TOK = /[\p{L}\p{M}\p{N}]+(?:[’'.,:/-][\p{L}\p{M}\p{N}]+)*|\s|[^\s\p{L}\p{M}\p{N}]/gu;
  function diff(a, b) {
    a = norm(a); b = norm(b); if (a === b) return []; var A = a.match(TOK) || [], B = b.match(TOK) || [], p = 0, e = 0, i, j; while (p < A.length && p < B.length && A[p] === B[p]) p++; while (e < A.length - p && e < B.length - p && A[A.length - 1 - e] === B[B.length - 1 - e]) e++;
    var X = A.slice(p, A.length - e), Y = B.slice(p, B.length - e), n = X.length, m = Y.length, ops = [];
    if (n * m > 4e6) ops = [['d', X.join('')], ['i', Y.join('')]];
    else {
      var w = m + 1, T = new Uint16Array((n + 1) * w); for (i = n - 1; i >= 0; i--) for (j = m - 1; j >= 0; j--) T[i * w + j] = X[i] === Y[j] ? T[(i + 1) * w + j + 1] + 1 : Math.max(T[(i + 1) * w + j], T[i * w + j + 1]);
      i = j = 0; while (i < n || j < m) { if (i < n && j < m && X[i] === Y[j]) { ops.push(['=', X[i]]); i++; j++; } else if (j >= m || (i < n && T[(i + 1) * w + j] >= T[i * w + j + 1])) ops.push(['d', X[i++]]); else ops.push(['i', Y[j++]]); }
    }
    /* two changes with only a space or one short word between them read better as one */
    var G = [], g; ops.forEach(function (o) { g = G[G.length - 1]; if (g && g[0] === o[0]) g[1] += o[1]; else G.push([o[0], o[1]]); });
    var H = [], at = A.slice(0, p).join('').length, cur = null, tail = ''; G.forEach(function (o) {
      if (o[0] === '=') { if (cur) tail = o[1]; else at += o[1].length; if (cur && (o[1].trim().length > 3 || (o[1].match(/\s/g) || []).length > 2)) { H.push(cur); at = cur.at + cur.del.length + o[1].length; cur = null; tail = ''; } return; }
      if (!cur) cur = { at: at, del: '', ins: '' }; if (tail) { cur.del += tail; cur.ins += tail; tail = ''; } if (o[0] === 'd') cur.del += o[1]; else cur.ins += o[1];
    }); if (cur) H.push(cur); return H;
  }
  function apply(a, H) { a = norm(a); H.slice().sort(function (x, y) { return y.at - x.at; }).forEach(function (h) { a = a.slice(0, h.at) + h.ins + a.slice(h.at + h.del.length); }); return norm(a); }

  function up(n, sel, root) { for (n = n && n.parentNode; n && n !== root; n = n.parentNode) if (n.nodeType === 1 && n.matches(sel)) return n; return null; }
  function spot(R, i, root) {                                                      // where new words go: behind the character before them, but not into a link that has ended
    var b = R.map[i - 1], f = R.map[i]; if (b && !(up(b[0], 'a', root) && (!f || up(f[0], 'a', root) !== up(b[0], 'a', root)))) return [b[0], b[1] + 1]; return f ? [f[0], f[1]] : b ? [b[0], b[1] + 1] : null;
  }
  function cutAt(pos) { var n = pos[0]; if (pos[1] <= 0) return n; if (pos[1] >= n.data.length) return n.nextSibling; return n.splitText(pos[1]); }

  /* ---- the changes shown in the text itself. show: [{ at, del, ins, cls, id }] over the words the element has now */
  function weave(root, show, cites) {
    show.slice().sort(function (x, y) { return y.at - x.at; }).forEach(function (h) {
      var R = read(root, cites), i = h.at, j = h.at + h.del.length, parts = {}, order = [], k, q; for (k = i; k < j; k++) { q = R.map[k]; if (!q) continue; if (!parts[order.length - 1] || order[order.length - 1] !== q[0]) { order.push(q[0]); parts[order.length - 1] = [q[1], q[1]]; } parts[order.length - 1][1] = q[1]; }
      var made = null; if (h.ins) { made = D.createElement('ins'); made.textContent = h.ins; if (h.cls) made.className = h.cls; if (h.id != null) made.setAttribute('data-h', h.id); }
      if (!h.del) { var sp = spot(R, i, root); if (made) { if (!sp) root.appendChild(made); else { var par = sp[0].parentNode, ref = cutAt(sp); par.insertBefore(made, ref); } } return; }
      var last = null; for (k = order.length - 1; k >= 0; k--) { var t = order[k], a = parts[k][0], z = parts[k][1] + 1, d = D.createElement('del'); if (h.cls) d.className = h.cls; if (h.id != null) d.setAttribute('data-h', h.id); if (z < t.data.length) t.splitText(z); if (a > 0) t = t.splitText(a); t.parentNode.insertBefore(d, t); d.appendChild(t); if (!last) last = d; }
      if (made) { if (last) last.parentNode.insertBefore(made, last.nextSibling); else root.appendChild(made); }
    });
  }
  /* ---- the same changes, put into a piece of the article for good. Gives back its HTML */
  function patch(html, H, cites) {
    var tp = D.createElement('template'), root = D.createElement('div'); tp.innerHTML = String(html || ''); root.appendChild(tp.content);
    H.slice().sort(function (x, y) { return y.at - x.at; }).forEach(function (h) {
      var R = read(root, cites), i = h.at, j = h.at + h.del.length, first = h.del && R.map[i], k, q, del = {}, L = []; if (!first) { var sp = spot(R, i, root); if (!sp) { root.appendChild(D.createTextNode(h.ins)); return; } sp[0].data = sp[0].data.slice(0, sp[1]) + h.ins + sp[0].data.slice(sp[1]); return; }
      for (k = i; k < j; k++) { q = R.map[k]; if (q) L.push(q); } L.reverse().forEach(function (q) { q[0].data = q[0].data.slice(0, q[1]) + q[0].data.slice(q[1] + 1); }); first[0].data = first[0].data.slice(0, first[1]) + h.ins + first[0].data.slice(first[1]);
    });
    var more = true; while (more) { more = false; Array.prototype.forEach.call(root.querySelectorAll('a,strong,em,b,i,mark,span'), function (x) { if (!x.textContent && !x.children.length && !x.id) { x.remove(); more = true; } }); }          // a link whose words are all gone goes too
    var out = root.innerHTML; if (cites) out = out.replace(/(\[\d{1,2}\])((?:<[^>]+>)*)(?=[\p{L}\p{N}(“"‘₹$€£])/gu, '$1 $2');
    return out.replace(/[ \t]{2,}/g, ' ').replace(/ ([.,;:!?])(?=\s|<|$)/g, '$1').trim();
  }
  /* ---- the parts of an article somebody can change. A part is called after its words, so its name survives when other parts change */
  var PARTS = '.article-head h1,.article-head .dek,.takeaways li,.prose p,.prose h2,.prose h3,.prose h4,.prose li,.prose td,.prose th,.prose figcaption', NOT = '.prd,.prd-n,.toc,.dv,.sx-embed,.notes,.notes-h,.img-credits,.notes-meta,.fl-x,.smp-say,nav,.sources,#faq,.tried-label,.pov-by,#notes,.af-i,.crumbs,.tools,.quick-summary,.likes,.rb,.related-reading,.post-tags,.comments,.article-foot,.newsletter,.nl,.byline';
  function hash(t) { var a = 5381, b = 52711, i; for (i = 0; i < t.length; i++) { a = (a * 33 ^ t.charCodeAt(i)) >>> 0; b = (b * 33 ^ t.charCodeAt(i) * 7) >>> 0; } return (a.toString(36) + b.toString(36)).slice(0, 11); }
  function mark(root) {
    var seen = {}, L = []; Array.prototype.forEach.call(root.querySelectorAll(PARTS + ',.post-hero img,.prose figure img'), function (x) {
      if (x.closest(NOT) || x.closest('.sr-only') || x.querySelector(PARTS)) return; var pic = x.tagName === 'IMG', t = pic ? (x.getAttribute('alt') || 'picture') + '|' + L.filter(function (o) { return o.pic; }).length : read(x).s; if (!pic && !t) return;
      var id = (pic ? 'p' : 'b') + hash(t); seen[id] = (seen[id] || 0) + 1; if (seen[id] > 1) id += '-' + seen[id]; x.setAttribute('data-b', id); L.push({ id: id, el: x, pic: pic, was: pic ? x.getAttribute('alt') || '' : t, html: pic ? '' : x.innerHTML });
    }); return L;
  }
  window.NMX_CH = { mark: mark, read: read, norm: norm, plain: plain, diff: diff, apply: apply, weave: weave, patch: patch };
})();
