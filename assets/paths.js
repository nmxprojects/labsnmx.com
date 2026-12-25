/* NMX Labs, v137: the free paths in Learn. Ticks for finished lessons, the filters, and the card at the end of a path.
   What you've finished and your name on the card stay in your own browser. */
(function () {
  'use strict';
  var D = document, $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); };
  function done() { try { return JSON.parse(localStorage.getItem('nmx-learn-done') || '{}') || {}; } catch (e) { return {}; } }
  function ev(t, d) { try { if (window.nmxEvent) window.nmxEvent(t, d); } catch (e) {} }
  var cardDraw = null;
  function ticks() {
    var d = done();
    $$('[data-done]').forEach(function (li) { var y = !!d[li.getAttribute('data-done')]; li.classList.toggle('is-done', y); var a = $('a', li), s = $('.sr-done', a); if (y && !s) a.insertAdjacentHTML('beforeend', '<span class="sr-done" style="position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)">, done</span>'); else if (!y && s) s.remove(); });
    var c = $('[data-count]'); if (c) { var n = $$('.lf-w [data-done].is-done').length, all = +c.getAttribute('data-n'); $('b', c).textContent = n; $('i', c).style.width = n / all * 100 + '%'; }
    var st = $('[data-start]'), nx = $('.sp-list li:not(.is-done) a'), any = $('.sp-list .is-done'); if (st && any && nx) { st.href = nx.getAttribute('href'); st.textContent = 'Go on: ' + $('h2', nx).textContent; }
    if (cardDraw) cardDraw();
  }
  D.addEventListener('nmx-lab', ticks); addEventListener('pageshow', ticks);

  /* where are you today? */
  $$('[data-routes]').forEach(function (box) { box.addEventListener('click', function (e) { var b = e.target.closest('[data-route]'); if (!b) return; $$('[data-route]', box).forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); $$('[data-route-list]', box).forEach(function (o) { o.hidden = o.getAttribute('data-route-list') !== b.getAttribute('data-route'); }); ev('learn_route', b.textContent); }); });

  /* filters */
  var F = $('[data-filter]');
  if (F) {
    var S = { lv: '', ai: '', tool: '' }, out = $('output', F), apply = function () {
      var n = 0; $$('[data-pw]').forEach(function (p) { var k = 0; $$('[data-lv]', p).forEach(function (li) { var y = (!S.lv || li.getAttribute('data-lv') === S.lv) && (!S.ai || li.getAttribute('data-ai') === S.ai) && (!S.tool || li.getAttribute('data-tools').split('|').indexOf(S.tool) > -1); li.hidden = !y; if (y) k++; }); p.hidden = !k; n += k; });
      out.textContent = S.lv || S.ai || S.tool ? (n ? n + (n === 1 ? ' lesson fits.' : ' lessons fit.') : 'No lesson fits all three. Take one filter off.') : '';
    };
    F.addEventListener('click', function (e) { var b = e.target.closest('[data-f]'); if (!b) return; var k = b.getAttribute('data-f'), v = b.getAttribute('data-v'); S[k] = S[k] === v ? '' : v; $$('[data-f="' + k + '"]', F).forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-v') === S[k]); }); apply(); if (v) ev('learn_filter', k + '|' + v); });
  }

  /* the card */
  var C = $('[data-card]');
  if (C) {
    var cv = $('canvas', C), g = cv.getContext('2d'), inp = $('input', C), go = $('button', C), slugs = C.getAttribute('data-slugs').split(','), wall = C.getAttribute('data-wall'), navy = wall.toUpperCase() === '#000F52', logo = new Image(), LIL = "Liliana, Inter, sans-serif", INT = "Inter, system-ui, sans-serif";
    try { inp.value = localStorage.getItem('nmx-card-name') || ''; } catch (e) {}
    var wrap = function (t, x, y, w, lh) { var L = [], c = ''; t.split(' ').forEach(function (p) { var q = c ? c + ' ' + p : p; if (g.measureText(q).width > w && c) { L.push(c); c = p; } else c = q; }); L.push(c); L.forEach(function (l, i) { g.fillText(l, x, y + i * lh); }); return y + (L.length - 1) * lh; };
    cardDraw = function () {
      var d = done(), n = slugs.filter(function (s) { return d[s]; }).length, full = n === slugs.length, ink = navy ? '#fff' : '#111110', dates = slugs.map(function (s) { return d[s] || ''; }).sort(), last = dates[dates.length - 1];
      g.fillStyle = wall; g.fillRect(0, 0, 1200, 675); g.fillStyle = ink; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
      g.font = '400 96px ' + LIL; var name = (inp.value || '').trim() || 'Your name', z = 96; while (g.measureText(name).width > 1070 && z > 40) { z -= 4; g.font = '400 ' + z + 'px ' + LIL; } g.fillText(name, 64, 146);
      g.font = '500 30px ' + INT; g.fillText('made all ' + slugs.length + ' lessons of', 66, 208); var tt = C.getAttribute('data-title'); g.font = '400 58px ' + LIL; if (tt.length > 52) g.font = '400 48px ' + LIL; wrap(tt, 64, tt.length > 52 ? 270 : 282, 1040, tt.length > 52 ? 54 : 62);
      slugs.forEach(function (s, i) { var x = 88 + i * 74; g.beginPath(); g.arc(x, 470, 27, 0, 7); if (d[s]) { g.fillStyle = ink; g.fill(); g.strokeStyle = navy ? '#000f52' : '#ffc530'; g.lineWidth = 5; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(x - 10, 471); g.lineTo(x - 3, 479); g.lineTo(x + 11, 461); g.stroke(); } else { g.strokeStyle = ink; g.lineWidth = 3; g.globalAlpha = .4; g.stroke(); g.globalAlpha = 1; } });
      g.fillStyle = ink; g.font = '500 24px ' + INT; g.fillText('labsnmx.com/learn', 64, 610); if (full && last) { var p = last.split('-'); g.textAlign = 'right'; g.fillText(+p[2] + ' ' + ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][p[1] - 1] + ' ' + p[0], 960, 610); g.textAlign = 'left'; }
      if (logo.naturalWidth) g.drawImage(logo, 1136 - 130, 611 - 130 * logo.naturalHeight / logo.naturalWidth, 130, 130 * logo.naturalHeight / logo.naturalWidth);
      go.disabled = !full; var note = $('[data-card-note]', C); if (full) note.textContent = 'All six done. Put your name on it, save it, and post it if you like.'; else if ($('.num', note)) $('.num', note).textContent = n;
    };
    logo.onload = cardDraw; logo.src = navy ? '/assets/nmx-logo-white.png' : '/assets/nmx-logo.png'; if (D.fonts) { D.fonts.load('400 60px Liliana', 'Your name').then(function () { cardDraw(); }, function () {}); D.fonts.ready.then(function () { cardDraw(); }); }
    inp.addEventListener('input', function () { try { localStorage.setItem('nmx-card-name', inp.value); } catch (e) {} cardDraw(); });
    $('form', C).addEventListener('submit', function (e) { e.preventDefault(); if (go.disabled) return; cardDraw(); cv.toBlob(function (b) { var f = null, name = 'nmx-labs-' + location.pathname.split('/')[2] + '.png'; try { f = new File([b], name, { type: 'image/png' }); } catch (x) {} ev('learn_card', location.pathname.split('/')[2]); if (f && matchMedia('(pointer:coarse)').matches && navigator.canShare && navigator.canShare({ files: [f] })) { navigator.share({ files: [f] }).catch(function () {}); return; } var a = D.createElement('a'); a.href = URL.createObjectURL(b); a.download = name; D.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000); }, 'image/png'); });
  }
  ticks();
})();
