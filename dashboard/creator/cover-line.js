/* NMX Labs · the headline and the logo on a cover (v170, 2 Jan 2027). window.NMX_LINE.
   The picture is measured, not guessed: a fine net over the crop says where it is calm and even, and the headline goes there as large as it
   fits, in white or black, whichever can be read at every point below it. The logo takes the calmest corner that lines up with it. Nothing is
   laid under the words: no gradient, no band, no blur. Both are drawn at the size of each file, so they are as sharp in the small thumbnail
   as on a large screen. The picture without words is kept beside it (<name>-clean.jpg), for Google and for the next change.
   P.hero.line: { on, mine, text, auto, logo: '' | 'no' | 'yes', ink: '' | 'white' | 'black', face: '' | 'plain', k: size, at: [x, y] or null, lat: [x, y] or null } */
(function () {
  'use strict';
  var N = window.NMX; if (!N) return;
  var INK = '#111110', FONT = 'Liliana', M = 0.05, LOGO = {}, MEM = {};
  var ROOM = 'ROOM FOR THE HEADLINE (strict): our tool sets a short headline and our logo on this picture, so plan the empty space first. One whole side of the frame, left or right, about 45% of the width from top to bottom, is a single calm, even surface that belongs to the scene: a plain wall, floor, sky, table top, cloth or deep shadow. One tone, clearly light or clearly dark, no pattern, no objects, no bright spots, nothing reaching into it. The subject and everything that matters stand in the other half, large and close. It is one continuous photograph: never a gradient, a band, a blur or a flat fill added afterwards. No words, letters, numbers or logos anywhere: we add them ourselves.';
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function str(s) { return String(s == null ? '' : s).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim(); }

  /* ---------------------------------------------------------------- the words */
  var WEAK = /^(?:a|an|the|of|to|in|on|at|for|by|and|or|but|as|is|are|it|its|it’s|with|from|your|our|that|this|than|only|not|no|how|why|what)$/i;
  function tidy(t) {
    t = str(t).replace(/'/g, '’').replace(/"([^"]*)"/g, '“$1”').replace(/[\s.,:;–—-]+$/, ''); var o = (t.match(/“/g) || []).length, c = (t.match(/”/g) || []).length;
    if (o === 1 && c === 1 && /^“[^”]*”$/.test(t)) t = t.slice(1, -1); else if (o !== c) t = t.replace(/^[“”"]+|[“”"]+$/g, ''); return t;
  }
  function up(t) { return t.charAt(0).toUpperCase() + t.slice(1); }
  function short(title) {                                                   // the title's own first thought, as long as it can be read in a second
    var t = tidy(title); if (!t) return ''; var n = function (s) { return s.split(/\s+/).length; }, good = function (s) { return n(s) >= 2 && n(s) <= 9 && s.length <= 46; }; if (good(t)) return t;
    var cut = str(title).split(/(?<=[.!?])\s+|:\s+|\s+[–—-]\s+|;\s+|\s*\|\s*/).map(tidy).filter(Boolean); if (cut[0] && good(cut[0])) return up(cut[0]);
    var a = (cut[0] || t).split(/,\s+|\s+(?=(?:because|when|while|which|and|but|so|after|before|with|without|beyond|since|until)\s)/i).map(tidy).filter(function (s) { return n(s) >= 3 && s.length <= 46; }), b = cut.slice(1).filter(good); return up(a[0] || b[0] || cut[0] || t);
  }
  function state(P) { var h = P.hero; if (!h.line || typeof h.line !== 'object') h.line = { on: true, mine: 0, text: '', auto: '', logo: '', ink: '', face: '', k: 1, at: null, lat: null }; return h.line; }
  function ours(P) { var c = str(P.hero.credit); return !c || /\bNMX\b/i.test(c); }
  function text(P) { var L = state(P); return L.mine ? tidy(L.text) : tidy(L.auto || (P.heroGen && P.heroGen.gline) || '') || short(P.title); }          // his own words, the AI's line for this picture, or the title's first thought
  function wants(P) { var L = state(P), t = L.on !== false ? text(P) : ''; return { text: t, logo: L.logo === 'yes' || (L.logo !== 'no' && ours(P)), L: L }; }
  function any(P) { if (!P || !P.hero || P.kind === 'news') return false; var w = wants(P); return !!(w.text || w.logo); }

  /* ---------------------------------------------------------------- what the picture is like: a net of 160 × 90 */
  var GW = 160, GH = 90;
  function lin(v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }
  function measure(cv) {
    var c = document.createElement('canvas'), W = GW * 2, H = GH * 2, g, d, i, x, y; c.width = W; c.height = H; g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(cv, 0, 0, W, H); d = g.getImageData(0, 0, W, H).data;
    var S = new Float32Array(W * H), Y = new Float32Array(W * H), R = new Float32Array(W * H), B = new Float32Array(W * H);
    for (i = 0; i < S.length; i++) { var r = d[i * 4], q = d[i * 4 + 1], b = d[i * 4 + 2]; Y[i] = 0.2126 * lin(r) + 0.7152 * lin(q) + 0.0722 * lin(b); S[i] = 0.299 * r + 0.587 * q + 0.114 * b; R[i] = r - q; B[i] = b - q; }
    var E = new Float32Array(GW * GH), Lm = new Float32Array(GW * GH), Lo = new Float32Array(GW * GH), Hi = new Float32Array(GW * GH), G = new Float32Array(GW * GH), C1 = new Float32Array(GW * GH), C2 = new Float32Array(GW * GH);
    for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
      var e = 0, s = 0, l = 0, lo = 9, hi = 0, k = y * GW + x, c1 = 0, c2 = 0;
      for (var yy = 0; yy < 2; yy++) for (var xx = 0; xx < 2; xx++) { var px = x * 2 + xx, py = y * 2 + yy, p = py * W + px, rgt = S[py * W + Math.min(W - 1, px + 1)], dwn = S[Math.min(H - 1, py + 1) * W + px]; e += Math.abs(S[p] - rgt) + Math.abs(S[p] - dwn) + 0.5 * (Math.abs(R[p] - R[py * W + Math.min(W - 1, px + 1)]) + Math.abs(B[p] - B[Math.min(H - 1, py + 1) * W + px])); s += S[p]; l += Y[p]; lo = Math.min(lo, Y[p]); hi = Math.max(hi, Y[p]); c1 += R[p]; c2 += B[p]; }
      E[k] = Math.min(60, Math.max(0, e / 4 - 2.5)); G[k] = s / 4; Lm[k] = l / 4; Lo[k] = lo; Hi[k] = hi; C1[k] = c1 / 4; C2[k] = c2 / 4;
    }
    var sum = function (f) { var T = new Float64Array((GW + 1) * (GH + 1)); for (var y = 0; y < GH; y++) { var row = 0; for (var x = 0; x < GW; x++) { row += f(y * GW + x); T[(y + 1) * (GW + 1) + x + 1] = T[y * (GW + 1) + x + 1] + row; } } return T; };
    return { E: sum(function (k) { return E[k]; }), HARD: sum(function (k) { return E[k] > 11 ? 1 : 0; }), G: sum(function (k) { return G[k]; }), G2: sum(function (k) { return G[k] * G[k]; }), C1: sum(function (k) { return C1[k]; }), C2: sum(function (k) { return C2[k]; }), CC: sum(function (k) { return C1[k] * C1[k] + C2[k] * C2[k]; }), Lo: Lo, Hi: Hi, Lm: Lm };
  }
  function area(T, r) { return T[r.b * (GW + 1) + r.r] - T[r.t * (GW + 1) + r.r] - T[r.b * (GW + 1) + r.l] + T[r.t * (GW + 1) + r.l]; }
  /* everything in parts of the picture's width (x, w) and height (y, h); pad in parts of the width */
  function look(Q, x, y, w, h, pad) {
    pad = pad || 0; var pv = pad * 16 / 9, r = { l: Math.max(0, Math.floor((x - pad) * GW)), r: Math.min(GW, Math.ceil((x + w + pad) * GW)), t: Math.max(0, Math.floor((y - pv) * GH)), b: Math.min(GH, Math.ceil((y + h + pv) * GH)) }; if (r.r <= r.l || r.b <= r.t) return null;
    var n = (r.r - r.l) * (r.b - r.t), g = area(Q.G, r) / n, v = Math.max(0, area(Q.G2, r) / n - g * g), a = area(Q.C1, r) / n, b = area(Q.C2, r) / n, cv = Math.max(0, area(Q.CC, r) / n - a * a - b * b), lo = [], hi = [];
    for (var yy = r.t; yy < r.b; yy += 2) for (var xx = r.l; xx < r.r; xx += 2) { lo.push(Q.Lo[yy * GW + xx]); hi.push(Q.Hi[yy * GW + xx]); } lo.sort(function (p, q) { return p - q; }); hi.sort(function (p, q) { return p - q; });
    return { busy: area(Q.E, r) / n, hard: area(Q.HARD, r) / n, sd: Math.sqrt(v), hue: Math.sqrt(cv), lo: lo[Math.floor(lo.length * 0.04)], hi: hi[Math.min(hi.length - 1, Math.floor(hi.length * 0.96))] };
  }
  var DARK = 0.2126 * lin(17) + 0.7152 * lin(17) + 0.0722 * lin(16), NAVY = 0.0722 * lin(82) + 0.7152 * lin(15);
  function reads(s, ink) { return ink === 'white' ? 1.05 / (s.hi + 0.05) : (s.lo + 0.05) / ((ink === 'navy' ? NAVY : DARK) + 0.05); }         // at the worst point below the words

  /* ---------------------------------------------------------------- lines */
  function ctx() { return ctx.c || (ctx.c = document.createElement('canvas').getContext('2d')); }
  function face(L, px) { return L && L.face === 'plain' ? '600 ' + px + 'px Inter, Arial, sans-serif' : '400 ' + px + 'px ' + FONT + ', Inter, Arial, sans-serif'; }
  function wide(g, t, L) { g.font = face(L, 200); if ('letterSpacing' in g) g.letterSpacing = L && L.face === 'plain' ? '-6px' : '-2px'; return g.measureText(t).width / 200; }
  function breaks(t, n, L0) {                                                   // the n lines that are closest to equally long, never ending on a small word
    var W = t.split(' '), g = ctx(), best = null; if (n > W.length) return null; var w = {}; function len(i, j) { var k = i + '-' + j; return w[k] || (w[k] = wide(g, W.slice(i, j).join(' '), L0)); }
    (function go(i, left, cut) {
      if (left === 1) { var C = cut.concat([W.length]), L = [], a = i0(C), bad = 0, mx = 0; a.forEach(function (p, q) { var z = len(p[0], p[1]); L.push(z); mx = Math.max(mx, z); if (q < a.length - 1 && WEAK.test(W[p[1] - 1])) bad += 0.5; if (/\d$/.test(W[p[1] - 1]) && q < a.length - 1) bad += 0.35; }); if (L.length > 1 && L[L.length - 1] < mx * 0.34) bad += 0.5; var s = mx + bad; if (!best || s < best.s) best = { s: s, w: mx, lines: a.map(function (p) { return W.slice(p[0], p[1]).join(' '); }) }; return; }
      for (var j = i + 1; j <= W.length - left + 1; j++) go(j, left - 1, cut.concat([j]));
    })(0, n, []); function i0(C) { var o = [], p = 0; C.forEach(function (c) { o.push([p, c]); p = c; }); return o; } return best;
  }

  /* ---------------------------------------------------------------- where both go */
  var LH = 1.06, CAP = 0.74, LW = 0.155, LR = 96 / 520;                     // line height, height of the capitals, the logo's width and shape
  function place(Q, t, logo, L) {
    var A = 16 / 9, MY = M * A, lw = LW, lh = lw * LR * A, all = [], n, best = null, P0 = (L.focus || [0.5, 0.5]), moved = Math.abs(P0[0] - 0.5) + Math.abs(P0[1] - 0.5) > 0.06;
    function logoAt(H) {                                                     // H: the headline's place, or nothing
      var spots = [[M, MY], [M, 1 - MY - lh], [1 - M - lw, MY], [1 - M - lw, 1 - MY - lh]]; if (H && H.x > M + 0.02) spots.push([H.x, MY], [H.x, 1 - MY - lh]); var top = null;
      spots.forEach(function (s) {
        if (s[0] + lw > 1 - M + 0.002) return; if (H && s[0] < H.x + H.w + 0.03 && s[0] + lw > H.x - 0.03 && s[1] < H.y + H.h + 0.05 * A && s[1] + lh > H.y - 0.05 * A) return;
        var q = look(Q, s[0], s[1], lw, lh, 0.012), w = reads(q, 'white'), k = reads(q, 'navy'), c = Math.max(w, k); var v = -q.busy * 0.16 - q.hard * 3.2 - Math.max(0, 4.2 - c) * 0.9 - (H && Math.abs(s[0] - H.x) > 0.004 ? 0.7 : 0) - (s[1] > 0.5 ? 0.12 : 0) - (s[0] > 0.5 && !H ? 0.3 : 0);
        if (!top || v > top.v) top = { v: v, x: s[0], y: s[1], w: lw, h: lh, ink: w >= k ? 'white' : 'navy', c: c, busy: q.busy };
      }); return top;
    }
    if (L.lat && logo) { var q0 = look(Q, L.lat[0], L.lat[1], lw, lh, 0.01); var fix = { x: L.lat[0], y: L.lat[1], w: lw, h: lh, ink: reads(q0, 'white') >= reads(q0, 'navy') ? 'white' : 'navy', c: Math.max(reads(q0, 'white'), reads(q0, 'navy')), v: 0, mine: 1 }; }
    if (!t) return { lines: [], logo: logo ? fix || logoAt(null) : null, ok: true };
    var words = t.split(' ').length, S = []; for (n = 1; n <= Math.min(5, words); n++) { var b = breaks(t, n, L); if (b) S.push(b); }
    var sizes = [0.112, 0.104, 0.096, 0.089, 0.082, 0.076, 0.070, 0.064, 0.058, 0.053, 0.048], k = L.k || 1;
    S.forEach(function (b) {
      sizes.forEach(function (fs0) {
        var fs = fs0 * k, w = b.w * fs, h = ((b.lines.length - 1) * LH + CAP + 0.2) * fs * A, side = w <= 0.56; if (w > 1 - 2 * M || h > 1 - 2 * MY || (w > 0.56 && b.lines.length > 2)) return;
        var X = L.at ? [L.at[0]] : side ? [M, 1 - M - w] : [M], Yy = L.at ? [L.at[1]] : []; if (!L.at) { for (var i = 0; i <= 6; i++) Yy.push(MY + (1 - 2 * MY - h) * i / 6); }
        X.forEach(function (x) { Yy.forEach(function (y, yi) {
          x = Math.min(Math.max(0.01, x), Math.max(0.01, 1 - w - 0.01)); y = Math.min(Math.max(0.01, y), Math.max(0.01, 1 - h - 0.01));
          var q = look(Q, x, y, w, h, 0.016); if (!q) return; var wh = reads(q, 'white'), bl = reads(q, 'black'), ink = L.ink || (wh * 1.12 >= bl || wh >= 4.6 && bl < 9 ? 'white' : 'black'), c = ink === 'white' ? wh : bl;
          var v = 2.6 * Math.log(Math.min(fs, 0.09) / 0.05) - q.busy * 0.34 - Math.sqrt(q.hard) * 6.5 - Math.max(0, q.sd - 10) * 0.05 - Math.max(0, q.hue - 12) * 0.03 - Math.max(0, 4.5 - c) * 1.5 - Math.max(0, 3 - c) * 3 - (b.lines.length === 1 && words > 3 ? 0.25 : 0) - (side ? 0 : 0.35);
          if (!L.at) v -= [0, 0.28, 0.18, 0.1, 0.18, 0.22, 0][yi]; if (moved && P0[0] > x - 0.02 && P0[0] < x + w + 0.02 && P0[1] > y && P0[1] < y + h) v -= 2.5;
          all.push({ v: v, x: x, y: y, w: w, h: h, fs: fs, lines: b.lines, ink: ink, c: c, q: q });
        }); });
      });
    });
    if (!all.length) { var one = S[S.length - 1]; if (!one) return { lines: [], logo: null, ok: false }; var f2 = Math.min(0.9 / one.w, 0.05); all.push({ v: -99, x: M, y: MY, w: one.w * f2, h: one.lines.length * LH * f2 * A, fs: f2, lines: one.lines, ink: L.ink || 'white', c: 0, q: { busy: 99, hard: 1, sd: 99 } }); }
    all.sort(function (a, b) { return b.v - a.v; });
    all.slice(0, L.at ? 1 : 60).forEach(function (a) { var g = logo ? fix || logoAt(a) : null, v = a.v + (logo ? (g ? g.v * 0.75 : -3) : 0); if (!best || v > best.v2) { best = a; best.v2 = v; best.logo = g; } });
    best.ok = best.c >= 3.6 && best.q.busy < 5 && best.q.hard < 0.1 && best.fs >= 0.05; return best;
  }

  /* ---------------------------------------------------------------- drawing */
  function img(u) { return LOGO[u] || (LOGO[u] = new Promise(function (ok, no) { var i = new Image(); i.crossOrigin = 'anonymous'; i.onload = function () { ok(i); }; i.onerror = function () { delete LOGO[u]; no(new Error('logo')); }; i.src = (/(^|\.)labsnmx\.com$/.test(location.hostname) ? '' : N.SITE || '') + u; })); }
  function mark(white) { return img('/assets/' + (white ? 'nmx-logo-white' : 'nmx-logo') + '.png'); }
  function fonts(t) { try { return document.fonts.load('400 100px ' + FONT, t || 'A').catch(function () {}); } catch (x) { return Promise.resolve(); } }
  function crop(a, W, H) {
    return (a.bitmap ? Promise.resolve(a.bitmap) : N.decode(a.blob)).then(function (bm) { a.bitmap = bm; var c = document.createElement('canvas'); c.width = W; c.height = H; var x = c.getContext('2d', { alpha: false }), s = Math.max(W / a.w, H / a.h), sw = W / s, sh = H / s, sx = Math.min(Math.max(0, a.fx * a.w - sw / 2), a.w - sw), sy = Math.min(Math.max(0, a.fy * a.h - sh / 2), a.h - sh); x.fillStyle = '#fff'; x.fillRect(0, 0, W, H); x.imageSmoothingQuality = 'high'; x.drawImage(bm, sx, sy, sw, sh, 0, 0, W, H); return c; });
  }
  function plan(P) {                                                        // worked out once for a picture, its crop and its words; every size is drawn from the same plan
    var a = P.hero.a, w = wants(P), L = w.L, sig = a.w + 'x' + a.h + ':' + ((a.blob && a.blob.size) || 0); if (L.pic && L.pic !== sig) { L.at = L.lat = null; } L.pic = sig;          // another picture: what he had moved by hand belonged to the old one
    var key = [sig, a.w, a.h, a.fx, a.fy, w.text, w.logo, L.ink, L.k, L.face, L.at, L.lat].join('|'); if (MEM.k === key) return MEM.p;
    MEM.k = key; return MEM.p = Promise.all([crop(a, 640, 360), fonts(w.text)]).then(function (r) { var z = place(measure(r[0]), w.text, w.logo, { ink: L.ink, k: L.k, face: L.face, at: L.at, lat: L.lat, focus: a.w / a.h > 1.7 && a.w / a.h < 1.85 ? [a.fx, a.fy] : null }); z.text = w.text; return z; });
  }
  function draw(P, W, H, type, q) {
    var L = state(P); return plan(P).then(function (z) {
      return Promise.all([crop(P.hero.a, W, H), z.logo ? mark(z.logo.ink === 'white').catch(function () { return null; }) : null]).then(function (r) {
        var c = r[0], g = c.getContext('2d'); if (z.lines && z.lines.length) {
          var fs = z.fs * W; g.font = face(L, fs); if ('letterSpacing' in g) g.letterSpacing = ((L.face === 'plain' ? -0.03 : -0.01) * fs) + 'px'; try { g.fontKerning = 'normal'; g.textRendering = 'geometricPrecision'; } catch (x) {} g.fillStyle = z.ink === 'white' ? '#fff' : INK; g.textBaseline = 'alphabetic'; g.strokeStyle = g.fillStyle; g.lineJoin = 'round'; g.lineWidth = fs * (L.face === 'plain' ? 0 : 0.024);
          z.lines.forEach(function (t, i) { var y = z.y * H + (CAP + i * LH) * fs; if (g.lineWidth && L.face !== 'plain') g.strokeText(t, z.x * W, y); g.fillText(t, z.x * W, y); });
        }
        if (r[1]) { var lw = z.logo.w * W; g.imageSmoothingQuality = 'high'; g.drawImage(r[1], z.logo.x * W, z.logo.y * H, lw, lw * LR); }
        return new Promise(function (ok, no) { c.toBlob(function (b) { b ? ok(b) : no(new Error('The cover couldn’t be drawn.')); }, type, q); });
      });
    });
  }
  /* what the page remembers of it: the headline itself, or 1 for a cover with only the logo (data-line on the picture) */
  function mark1(P) { var w = wants(P); return w.text || '1'; }
  function unmark(P, v) { var L = state(P); L.mine = 1; if (v === '1') { L.on = false; L.text = ''; } else L.text = v; }
  function clean(im) { var u = im.getAttribute('src') || ''; return im.hasAttribute('data-line') ? u.replace(/\.(?:webp|jpe?g|png)(?=$|\?)/i, '-clean.jpg') : u; }
  function make(P, W, H, type, q) { return any(P) ? draw(P, W, H, type, q) : N.renderCover(P.hero.a, W, H, type, q); }

  /* ---------------------------------------------------------------- the part under "Cover image" in a post */
  var BOX = {}, NO = 0;
  function put(t) { return navigator.clipboard.writeText(t); }
  function busy(v, t) { try { if (window.NMX_NR && window.NMX_NR.busy) window.NMX_NR.busy(v, t); } catch (x) {} }
  function html(P, H) {
    var L = state(P), id = 'l' + (++NO), w = wants(P), t = text(P), sw = function (k, on, n) { return '<button type="button" class="cvl-t" data-cvl="' + k + '" aria-pressed="' + !!on + '">' + n + '</button>'; }; BOX[id] = { P: P, H: H }; Object.keys(BOX).slice(0, -6).forEach(function (k) { delete BOX[k]; });
    var seg = function (k, v, O) { return '<div class="cvl-g" role="group" aria-label="' + k[1] + '">' + O.map(function (o) { return '<button type="button" data-cvl="' + k[0] + ':' + o[0] + '" aria-pressed="' + ((v || '') === o[0]) + '">' + o[1] + '</button>'; }).join('') + '</div>'; };
    return '<div class="cvl" data-cvlbox="' + id + '"><div class="cvl-s"><img id="crop1" alt="The finished cover"><i data-cvlh="t" title="Drag the headline" hidden></i><i data-cvlh="l" title="Drag the logo" hidden></i></div><div class="cvl-c">' +
      '<label class="f"><span>Headline on the cover <small>three to six words</small></span><input class="in" type="text" maxlength="90" data-cvl="text" value="' + esc(t) + '"' + (L.on === false ? ' disabled' : '') + '></label><p class="cvl-n" data-cvln></p>' +
      '<div class="cvl-r cvl-b">' + sw('on', L.on !== false, 'Headline') + sw('logo', w.logo, 'Logo') + '<button type="button" class="cvl-t" data-cvl="ai"' + (L.asking ? ' disabled' : '') + '>Ideas from AI</button>' + (L.on === false ? '' :
      seg(['ink', 'Colour of the headline'], L.ink, [['', 'Auto'], ['white', 'White'], ['black', 'Black']]) + seg(['face', 'Letters'], L.face, [['', 'Liliana'], ['plain', 'Inter']]) + '<div class="cvl-g" role="group" aria-label="Size of the headline"><button type="button" data-cvl="small" aria-label="Smaller">A−</button><button type="button" data-cvl="big" aria-label="Larger">A+</button></div>') + '</div>' +
      (L.ideas && L.ideas.length ? '<div class="cvl-i">' + L.ideas.map(function (x, i) { return '<button type="button" data-cvl="idea:' + i + '">' + esc(x) + '</button>'; }).join('') + '</div>' : '') +
      '<p class="cvl-w" data-cvlw role="status">Looking for the calm part of the picture…</p></div></div>';
  }
  function at(z) { var y = z.y + z.h / 2, x = z.x + z.w / 2; return (y < 0.38 ? 'top' : y > 0.62 ? 'bottom' : 'middle') + (x < 0.4 ? ' left' : x > 0.6 ? ' right' : ''); }
  function say(P, root) {                                                   // what it found, in a sentence, and the two places he can take hold of
    var b = root && root.querySelector('.cvl'), L = state(P); if (!b || !P.hero.a) return Promise.resolve();
    return plan(P).then(function (z) {
      if (!b.isConnected) return; var w = wants(P), q = b.querySelector('[data-cvlw]'), n = b.querySelector('[data-cvln]'), hands = L.at || L.lat, pos = function (k, r) { var i = b.querySelector('[data-cvlh="' + k + '"]'); i.hidden = !r; if (r) i.style.cssText = 'left:' + r.x * 100 + '%;top:' + r.y * 100 + '%;width:' + r.w * 100 + '%;height:' + r.h * 100 + '%'; };
      var inp = b.querySelector('input[data-cvl="text"]'); if (inp && !L.mine && document.activeElement !== inp && inp.value !== text(P)) inp.value = text(P);
      pos('t', z.lines && z.lines.length ? z : null); pos('l', z.logo); var t = w.text, k = t ? t.split(/\s+/).length : 0; n.textContent = t && (k > 8 || t.length > 44) ? 'That’s long for a cover. People see it for half a second, and Google prefers little text on a picture.' : ''; n.hidden = !n.textContent;
      var no = !ours(P) && L.logo === '' ? ' The picture is credited to somebody else, so our logo stays off it.' : '', low = z.c && z.c < 3.6;
      b.classList.toggle('bad', !!t && !z.ok);
      if (!t && !z.logo) q.innerHTML = 'The cover goes up as the plain picture.' + esc(no);
      else if (!t) q.innerHTML = 'Only the logo, ' + at(z.logo) + '.';
      else if (z.ok) q.innerHTML = (L.at ? 'The headline is where you put it' : 'The headline sits on the calm part, ' + at(z)) + (z.logo ? ', the logo ' + (L.lat ? 'where you put it' : at(z.logo)) : '') + '. Drag either to move it.' + esc(no) + (hands ? ' <button type="button" class="link" data-cvl="auto">Place them for me</button>' : '');
      else q.innerHTML = '<b>' + (low ? 'The headline is hard to read here.' : 'This picture has no calm part for a headline.') + '</b> ' + (L.at ? '<button type="button" class="link" data-cvl="auto">Place it for me</button> or let your image AI make room:' : 'Let your image AI make room, then upload the new one:') + '<span class="cvl-r"><button type="button" class="btn btn--sm btn--ink" data-cvl="pic">1. Copy the picture</button><button type="button" class="btn btn--sm" data-cvl="room">2. Copy the prompt</button></span>' + esc(no);
    }).catch(function () {});
  }
  function roomPrompt(P) {
    return ['I attached a cover picture. Make room in it for a headline, and change nothing else.', '', 'WHAT TO DO: frame the same scene again, 1200 × 675 pixels (16:9), so that the subject stands large in one half and the other half is empty. Move the camera or let the scene go on to that side; don’t shrink the subject to a small thing in the middle.', '', ROOM, '', 'KEEP EXACTLY: the subject, its pose and materials, the light and where it comes from, the colours, the grain and the camera’s height. Nobody’s face, no product and no brand mark is redrawn.', '', 'Before you send it: cover the busy half with your hand. Is the other half one even tone, with nothing in it? If not, make it again. Answer with the picture only.'].join('\n');
  }
  function linesPrompt(P) {
    var T = (P.takeaways || []).map(str).filter(Boolean).slice(0, 5).map(function (x) { return '- ' + x.replace(/\s*\[\d{1,2}\]/g, ''); });
    return ['Write six headlines for the cover picture of this article. They stand on the picture itself, in large letters, and are read in half a second.', '', 'THE ARTICLE: “' + str(P.title) + '”' + (str(P.dek) ? '\n' + str(P.dek) : ''), T.length ? 'WHAT IT SAYS:\n' + T.join('\n') : '', 'ON THE COVER NOW: “' + text(P) + '”', '',
      'THE RULES', '- Three to six words, 32 characters at most. A figure counts as one word.', '- The title stands right beside the picture, so don’t repeat it. Say the one thing that makes somebody want to know more.', '- True to the word. Nothing the article doesn’t show, no question it doesn’t answer.', '- The way a person would say it over tea: plain words, one clear thought. No slogan, no pun that needs explaining, nothing like “unlock”, “game changer”, “the future of”, “here’s why”.', '- Sentence case. No full stop, no colon, no dash, no hashtag, no emoji.', '- Six different ideas, not one idea in six versions. The strongest first.', '', 'Answer with this JSON:', '{ "lines": ["", "", "", "", "", ""] }'].filter(function (x) { return x !== undefined; }).join('\n');
  }
  function gate(o) { var L = o && Array.isArray(o.lines) ? o.lines.map(tidy).filter(Boolean) : []; if (!L.length) return { bad: 'There are no headlines in it.', fix: 'Send the whole JSON again, with six headlines in "lines".' }; var long = L.filter(function (x) { return x.length > 40 || x.split(/\s+/).length > 7; }); return long.length > 2 ? { bad: 'Most of them are too long for a cover.', fix: 'Too long: ' + long.slice(0, 3).map(function (x) { return '“' + x + '”'; }).join(', ') + '. Six new ones, three to six words and at most 32 characters each. Send the whole JSON again.' } : null; }
  function ask(B) {
    var R = window.NMX_NR, L = state(B.P); if (!R) return N.toast('The AI desk isn’t loaded yet.', true); if (L.asking) return; L.asking = true; redo(B);
    R.ask({ system: 'You write headlines for the covers of NMX Labs (labsnmx.com), an Indian site about AI, design and marketing. British and Indian spelling. You never invent a fact.', prompt: linesPrompt(B.P), search: 0, max: 600, title: 'Headlines for the cover', check: gate }).then(function (r) { L.asking = false; var j = R.parseJSON(r.text) || {}; L.ideas = (j.lines || []).map(tidy).filter(Boolean).slice(0, 6); redo(B); }, function (x) { L.asking = false; redo(B); if (!x || !x.stopped) N.toast((x && x.message) || 'That didn’t work.', true); });
  }
  function redo(B) { MEM.k = ''; B.H.redraw(); }
  function live(P) {                                                        // a cover that is on the site already: the clean picture when there is one, the cover itself otherwise
    var u = String(P.hero.url || ''), base = u.replace(/(?:-640|-1920)?\.(?:webp|jpe?g|png)(?:\?.*)?$/i, ''), same = /(^|\.)labsnmx\.com$/.test(location.hostname) ? '' : N.SITE, get = function (p) { return fetch(same + p, { cache: 'no-store' }).then(function (r) { if (!r.ok || !/^image\//.test(r.headers.get('content-type') || '')) throw new Error('no'); return r.blob(); }); };
    return get(base + '-clean.jpg').catch(function () { return get(base + '.jpg'); }).catch(function () { return get(u.split('?')[0]); }).then(function (b) { return N.makeAsset(b, base.split('/').pop() + '.jpg'); }).then(function (a) { P.hero.a = a; });
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button[data-cvl]'), box = b && b.closest('[data-cvlbox]'), B = box && BOX[box.getAttribute('data-cvlbox')]; if (!B) return; var P = B.P, L = state(P), a = b.getAttribute('data-cvl').split(':'), k = a[0];
    if (k === 'on') L.on = L.on === false; else if (k === 'logo') L.logo = wants(P).logo ? 'no' : ours(P) ? '' : 'yes'; else if (k === 'ink') L.ink = a[1]; else if (k === 'face') L.face = a[1]; else if (k === 'auto') { L.at = L.lat = null; L.k = 1; }
    else if (k === 'small' || k === 'big') L.k = Math.max(0.6, Math.min(1.7, Math.round((L.k || 1) * (k === 'big' ? 1.1 : 0.91) * 100) / 100)); else if (k === 'idea') { L.text = L.ideas[+a[1]]; L.mine = 1; L.on = true; } else if (k === 'ai') return ask(B);
    else if (k === 'room') return void put(roomPrompt(P)).then(function () { N.toast('Copied. Paste it in the same chat as the picture.'); }, function () { N.toast('This browser wouldn’t copy it.', true); });
    else if (k === 'pic') return void crop(P.hero.a, 1600, 900).then(function (c) { return navigator.clipboard.write([new ClipboardItem({ 'image/png': new Promise(function (ok) { c.toBlob(ok, 'image/png'); }) })]); }).then(function () { N.toast('The picture is copied, without words. Paste it in your image AI first.'); }, function () { N.toast('This browser wouldn’t copy the picture. Save it and attach it.', true); });
    redo(B);
  });
  var T = 0;
  document.addEventListener('input', function (e) { var b = e.target.closest && e.target.closest('input[data-cvl="text"]'), box = b && b.closest('[data-cvlbox]'), B = box && BOX[box.getAttribute('data-cvlbox')]; if (!B) return; var L = state(B.P); L.text = b.value; L.mine = b.value.trim() ? 1 : 0; clearTimeout(T); T = setTimeout(function () { B.H.draw(); }, 260); });
  document.addEventListener('pointerdown', function (e) {                   // the headline and the logo can be taken and put somewhere else
    var h = e.target.closest && e.target.closest('[data-cvlh]'), box = h && h.closest('[data-cvlbox]'), B = box && BOX[box.getAttribute('data-cvlbox')]; if (!B || e.button) return; e.preventDefault(); var r = h.parentNode.getBoundingClientRect(), x0 = e.clientX, y0 = e.clientY, l = parseFloat(h.style.left), t = parseFloat(h.style.top), w = parseFloat(h.style.width), hh = parseFloat(h.style.height), on = false; try { h.setPointerCapture(e.pointerId); } catch (x) {}
    function mv(ev) { var x = l + (ev.clientX - x0) / r.width * 100, y = t + (ev.clientY - y0) / r.height * 100; if (!on && Math.abs(ev.clientX - x0) + Math.abs(ev.clientY - y0) < 4) return; on = true; h.classList.add('on'); [5, 95 - w].forEach(function (s) { if (Math.abs(x - s) < 1.2) x = s; }); h.style.left = Math.max(1, Math.min(99 - w, x)) + '%'; h.style.top = Math.max(1, Math.min(99 - hh, y)) + '%'; }
    function up() { h.removeEventListener('pointermove', mv); h.removeEventListener('pointerup', up); h.removeEventListener('pointercancel', up); h.classList.remove('on'); if (!on) return; var L = state(B.P), p = [parseFloat(h.style.left) / 100, parseFloat(h.style.top) / 100]; if (h.getAttribute('data-cvlh') === 't') L.at = p; else L.lat = p; redo(B); }
    h.addEventListener('pointermove', mv); h.addEventListener('pointerup', up); h.addEventListener('pointercancel', up);
  });
  var st = document.createElement('style'); st.textContent = '.cvl{display:grid;gap:14px;margin-bottom:18px;max-width:760px}.cvl-s{position:relative;border-radius:14px;overflow:hidden;background:var(--cream);aspect-ratio:16/9;line-height:0}.cvl-s img{width:100%;height:100%;object-fit:cover;display:block}' +
    '.cvl-s i{position:absolute;cursor:grab;touch-action:none;border-radius:4px;outline:1.5px dashed transparent;outline-offset:5px}.cvl-s i[hidden]{display:none}.cvl-s:hover i{outline-color:rgba(255,255,255,.85);box-shadow:0 0 0 7px rgba(0,0,0,.001)}.cvl-s i:hover,.cvl-s i.on{outline:2px solid #ff5a2b}.cvl-s i.on{cursor:grabbing;background:rgba(255,90,43,.16)}' +
    '.cvl-c{display:grid;gap:10px;min-width:0}.cvl-c .f{margin:0}.cvl-n,.cvl-w{margin:0;font-size:13px;line-height:1.5;color:var(--muted)}.cvl-n[hidden]{display:none}.cvl.bad .cvl-w{padding:12px 14px;border-radius:12px;background:var(--cream);color:var(--ink)}.cvl-w .cvl-r{margin-top:10px}.cvl-r{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.cvl-r[hidden]{display:none}' +
    '.cvl-t,.cvl-g button,.cvl-i button{font:inherit;font-size:13px;line-height:1.3;border:0;background:none;color:var(--ink);cursor:pointer}.cvl-t,.cvl-i button{border:1px solid var(--line)}.cvl-t{padding:8px 13px;border-radius:999px}.cvl-t[aria-pressed=true]{background:var(--ink);color:var(--paper,#fff);border-color:var(--ink)}.cvl-g{display:inline-flex;border:1px solid var(--line);border-radius:999px;overflow:hidden}.cvl-g button{padding:8px 12px}.cvl-g button[aria-pressed=true]{background:var(--ink);color:var(--paper,#fff)}' +
    '.cvl-i{display:flex;flex-wrap:wrap;gap:6px}.cvl-i button{text-align:left;padding:8px 13px;border-radius:999px}.cvl-i button:hover,.cvl-t:hover{border-color:var(--ink)}.cvl button:focus-visible{outline:2px solid var(--ink);outline-offset:2px}';
  document.head.appendChild(st);

  window.NMX_LINE = { ROOM: ROOM, short: short, text: text, state: state, any: any, ours: ours, wants: wants, plan: plan, make: make, measure: measure, place: place, tidy: tidy, crop: crop, html: html, say: say, live: live, mark: mark1, unmark: unmark, clean: clean, room: roomPrompt, lines: linesPrompt, gate: gate };
})();
