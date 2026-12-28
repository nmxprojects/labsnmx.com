/* NMX Labs, v142: Mill Street. The street you can walk along, the decisions, and the pieces that only the stories use. */
(function () {
  'use strict';
  var D = document, move = !matchMedia('(prefers-reduced-motion: reduce)').matches, V = '?v=142';
  function $(s, c) { return (c || D).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || D).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function ev(t, d) { try { if (window.nmxEvent) window.nmxEvent(t, d); } catch (e) {} }
  function pic(n) { return '/assets/cases/' + n + '.webp' + V; }

  /* ---------------- the street */
  var done = {}; try { done = JSON.parse(localStorage.getItem('nmx-learn-done') || '{}') || {}; } catch (e) {}
  $$('[data-street]').forEach(function (S) {
    var tr = $('[data-tr]', S), L = $('.rnd--l', S), R = $('.rnd--r', S), down = null, dragged = false;
    $$('[data-done]', S).forEach(function (li) { if (done[li.getAttribute('data-done')]) li.classList.add('is-done'); });
    var ends = function () { L.hidden = tr.scrollLeft < 12; R.hidden = tr.scrollLeft > tr.scrollWidth - tr.clientWidth - 12; };
    $$('[data-by]', S).forEach(function (b) { b.addEventListener('click', function () { tr.scrollBy({ left: +b.getAttribute('data-by') * tr.clientWidth * .7, behavior: move ? 'smooth' : 'auto' }); }); });
    tr.addEventListener('scroll', ends, { passive: true }); addEventListener('resize', ends); ends();
    tr.addEventListener('pointerdown', function (e) { if (e.pointerType === 'mouse' && e.button === 0) { down = [e.clientX, tr.scrollLeft]; dragged = false; } });
    addEventListener('pointermove', function (e) { if (!down) return; var d = e.clientX - down[0]; if (Math.abs(d) > 6) { dragged = true; tr.style.scrollSnapType = 'none'; tr.style.cursor = 'grabbing'; } if (dragged) tr.scrollLeft = down[1] - d; });
    addEventListener('pointerup', function () { if (down) { down = null; tr.style.scrollSnapType = ''; tr.style.cursor = ''; } });
    tr.addEventListener('dragstart', function (e) { e.preventDefault(); }); tr.addEventListener('click', function (e) { if (dragged) { e.preventDefault(); dragged = false; } }, true);
  });
  var c0 = $('[data-count-c]'); if (c0) { var nn = $$('.strt .is-done').length; $('b', c0).textContent = nn; c0.hidden = !nn; }

  var story = $('[data-story]'); if (!story) return;
  var slug = story.getAttribute('data-lesson'), firsts = [], total = +story.getAttribute('data-story');

  /* ---------------- messages arrive one after the other */
  $$('.msgs').forEach(function (c) { var li = $$('li', c); li.forEach(function (x, i) { x.style.setProperty('--i', i); }); });
  if (move && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); e.target.classList.remove('wait'); } }); }, { rootMargin: '0px 0px -12% 0px' });
    $$('.scx .msgs').forEach(function (c) { if (c.closest('[data-end]')) return; if (c.getBoundingClientRect().top > innerHeight || !c.offsetParent) { c.classList.add('wait'); io.observe(c); } });
  }

  /* ---------------- where am I */
  var bar = $('[data-csb]'), SC = $$('.scx[id^="scene-"]'), A = $$('a', bar), was = -1, tick = 0;
  function spy() { tick = 0; var k = 0; SC.forEach(function (s, i) { if (s.offsetParent && s.getBoundingClientRect().top < innerHeight * .45) k = i; }); if (k === was) return; was = k; A.forEach(function (a, i) { a.classList.toggle('on', i <= k); if (i === k) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }); $('[data-csb-n]', bar).textContent = 'Scene ' + (k + 1) + ' of ' + SC.length; $('[data-csb-t]', bar).textContent = $('h2', SC[k]).textContent; }
  addEventListener('scroll', function () { if (!tick) tick = requestAnimationFrame(spy); }, { passive: true }); spy();
  D.addEventListener('click', function (e) { var a = e.target.closest('a[href^="#scene-"],a[href="#ending"]'); if (!a) return; var t = $(a.getAttribute('href')); e.preventDefault(); if (t && !t.offsetParent) t = $('#open'); if (t) { t.scrollIntoView({ block: 'start', behavior: move ? 'smooth' : 'auto' }); var h = $('h2', t); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); h.style.outline = '0'; } } });
  function mark(root) { var s = root.closest('.scx'), i = SC.indexOf(s); if (i > -1) A[i].classList.add('ok'); }
  D.addEventListener('nmx-lab', function () { $$('.lab.won').forEach(mark); });

  /* ---------------- how it ends */
  function finish() {
    var n = firsts.length, E = $('[data-end]'); if (!E || n < total) return;
    var good = firsts.filter(function (v) { return v === 2; }).length, txt = JSON.parse($('script', E).textContent), k = good / total;
    $('[data-end-t]', E).textContent = txt[k >= .75 ? 0 : k >= .4 ? 1 : 2]; var s = $('[data-score]', E); s.hidden = false;
    s.innerHTML = 'You found the best answer at the first try in ' + good + ' of ' + total + ' decisions. <button type="button">Play it again</button>'; $('button', s).addEventListener('click', function () { scrollTo(0, 0); location.reload(); });
    ev('case_done', slug + '|' + good + '/' + total);
  }

  /* ---------------- the pieces */
  var K = {
    choose: function (r) {
      var c = r.cfg, first = true;
      r.stage.innerHTML = '<div class="cw-o' + (c.grid ? ' cw-o--g' : '') + '">' + c.o.map(function (o, i) {
        return '<button type="button" class="cw-c" data-i="' + i + '">' + (o.img ? '<img src="' + pic(o.img) + '" alt="" width="640" height="640" loading="lazy" decoding="async">' : '') + '<span>' + esc(o.t) + '</span>' + (o.nums ? '<dl>' + o.nums.map(function (n) { return '<div><dt>' + esc(n[0]) + '</dt><dd>' + esc(n[1]) + '</dd></div>'; }).join('') + '</dl>' : '') + '<span class="v"></span><span class="w">' + esc(o.say) + '</span></button>'; }).join('') + '</div>';
      r.stage.addEventListener('click', function (e) {
        var b = e.target.closest('.cw-c'); if (!b || b.disabled) return; var o = c.o[+b.getAttribute('data-i')], ok = o.v === 2;
        b.classList.add('on'); if (o.v === 1) b.classList.add('mid'); if (ok) b.classList.add('ok');
        $('.v', b).textContent = ok ? (first ? 'Yes, this one' : 'That’s it') : o.ok || (o.v === 1 ? 'Not bad, but there’s a better one' : 'Not this one');
        if (first) { first = false; firsts.push(o.v); }
        if (ok) { $$('.cw-c', r.stage).forEach(function (x) { x.disabled = true; if (!x.classList.contains('on')) x.classList.add('off'); }); r.win(firsts.length < total ? 'Good. On to the next one.' : 'That was the last decision.'); finish(); }
        else r.say('Try another one.');
      });
    },
    compare: function (r) {
      var c = r.cfg, seen = [0, 0];
      r.stage.innerHTML = '<div class="cw-x"><img src="' + pic(c.b) + '" alt="' + esc(c.alt) + '" width="960" height="1120"><img class="t" src="' + pic(c.a) + '" alt="" width="960" height="1120"><span class="l"></span><b class="bl">' + esc(c.la) + '</b><b class="br">' + esc(c.lb) + '</b><input type="range" min="0" max="100" value="50" step="1" aria-label="From ' + esc(c.la) + ' to ' + esc(c.lb) + '"></div>';
      var x = $('.cw-x', r.stage), i = $('input', x), set = function () { x.style.setProperty('--x', i.value + '%'); $('.bl', x).style.opacity = i.value < 18 ? 0 : 1; $('.br', x).style.opacity = i.value > 82 ? 0 : 1; if (i.value < 12) seen[0] = 1; if (i.value > 88) seen[1] = 1; if (seen[0] && seen[1]) r.win('You’ve seen both. Read on.'); };
      i.addEventListener('input', set); set();
    },
    film: function (r) {
      var c = r.cfg, F = c.frames, sum = 0, at = F.map(function (f) { var a = sum; sum += f[2]; return a; }), names = F.map(function (f) { return f[0]; }).filter(function (n, i, a) { return a.indexOf(n) === i; }), timer = 0, k = -1;
      r.stage.innerHTML = '<div class="cw-f"><div class="cw-v">' + names.map(function (n) { return '<img src="' + pic(n) + '" alt="" data-n="' + n + '" width="540" height="960">'; }).join('') + '<p aria-live="polite"></p></div><div><ol>' + F.map(function (f, i) { return '<li><span>' + at[i] + ' to ' + (at[i] + f[2]) + ' s</span><span>' + esc(f[1] ? '“' + f[1] + '”' : 'No words') + '</span></li>'; }).join('') + '</ol><button type="button" class="bx">Play ' + sum + ' seconds</button><small>' + esc(c.note) + '</small></div></div>';
      var v = $('.cw-v', r.stage), b = $('.bx', r.stage), li = $$('li', r.stage);
      function show(i) { var same = i && k === i - 1 && F[i][0] === F[i - 1][0]; k = i; $$('img', v).forEach(function (m) { var on = m.getAttribute('data-n') === F[i][0]; if (on && !same) { m.classList.remove('on'); void m.offsetWidth; } m.classList.toggle('on', on); if (on) { var d = F[i][2]; for (var j = i + 1; j < F.length && F[j][0] === F[i][0]; j++) d += F[j][2]; if (!same) m.style.setProperty('--d', d + 's'); } }); $('p', v).textContent = F[i][1]; li.forEach(function (x, j) { x.classList.toggle('on', j === i); }); }
      function stop() { clearTimeout(timer); timer = 0; v.classList.remove('play'); b.textContent = 'Play it again'; }
      function run(i) { if (i >= F.length) { stop(); r.win('That’s the whole film. Would you know what to do now?'); return; } show(i); timer = setTimeout(function () { run(i + 1); }, F[i][2] * 1000 * (window.NMX_FAST ? .02 : 1)); }
      show(0); b.addEventListener('click', function () { if (timer) return stop(); v.classList.add('play'); b.textContent = 'Stop'; run(0); });
      li.forEach(function (x, i) { x.style.cursor = 'pointer'; x.addEventListener('click', function () { if (timer) stop(); show(i); }); });
    },
    adcard: function (r) {
      var c = r.cfg, t = c.title, w = c.copy;
      function meter(m) { return '<span class="m"><u style="left:' + m[0] / m[2] * 100 + '%;width:' + (m[1] - m[0]) / m[2] * 100 + '%"></u><i></i></span><span class="c"></span>'; }
      r.stage.innerHTML = '<div class="cw-a"><div><label>Title<input type="text" maxlength="' + t[2] + '" value="' + esc(c.examples[0][0]) + '">' + meter(t) + '</label><label>Text<textarea rows="3" maxlength="' + w[2] + '">' + esc(c.examples[0][1]) + '</textarea>' + meter(w) + '</label><div class="cw-ex">' + c.examples.map(function (x, i) { return '<button type="button" data-x="' + i + '">Example ' + (i + 1) + '</button>'; }).join('') + '</div></div>' +
        '<div><div class="cw-w"><p class="q">' + esc(c.question) + '</p><p class="an">' + esc(c.answer) + '</p><div class="cw-ad"><div><small>Ad, <b>' + esc(c.name) + '</b></small><strong></strong><span></span></div><img src="' + pic(c.img) + '" alt="A red bicycle" width="92" height="92"></div></div><ul class="cw-k" aria-live="polite"><li>The title has ' + t[0] + ' to ' + t[1] + ' characters</li><li>The text has ' + w[0] + ' to ' + w[1] + ' characters</li><li>It talks about the noise</li><li>It says what happens next, without boasting</li></ul></div></div>';
      var ti = $('input', r.stage), tx = $('textarea', r.stage), k = $$('.cw-k li', r.stage), m = $$('label', r.stage);
      function up(e) {
        var a = ti.value.trim(), b = tx.value.trim(), all = (a + ' ' + b).toLowerCase(), has = function (l) { return l.some(function (x) { return all.indexOf(x) > -1; }); };
        $('.cw-ad strong', r.stage).textContent = a || 'Your title'; $('.cw-ad span', r.stage).textContent = b || 'Your text';
        [[a, t, m[0]], [b, w, m[1]]].forEach(function (x) { $('i', x[2]).style.width = Math.min(100, x[0].length / x[1][2] * 100) + '%'; $('.c', x[2]).textContent = x[0].length + ' characters. Recommended: ' + x[1][0] + ' to ' + x[1][1] + '. Limit: ' + x[1][2] + '.'; });
        var ok = [a.length >= t[0] && a.length <= t[1], b.length >= w[0] && b.length <= w[1], has(c.good), b.length > 0 && !has(c.bad) && /\b(bring|book|come|drop|find|ask|see|call|we|while|minutes|today)\b/i.test(b)];
        k.forEach(function (li, i) { li.classList.toggle('ok', ok[i]); }); if (e && ok.every(Boolean)) r.win('That ad continues the conversation. It could go out.');
      }
      ti.addEventListener('input', up); tx.addEventListener('input', up); r.stage.addEventListener('click', function (e) { var b = e.target.closest('[data-x]'); if (b) { var x = c.examples[+b.getAttribute('data-x')]; ti.value = x[0]; tx.value = x[1]; up(true); } }); up();
    },
    tally: function (r) {
      var c = r.cfg, C = ['#ffc530', '#9db5f5', '#f7a9bd', '#a5d3b4'], n = {}, all = 0, max = 0;
      var rv = c.reviews.map(function (t) { return '<li>' + esc(t).replace(/\[(\w+)\|([^\]]+)\]/g, function (m, g, x) { all++; n[g] = (n[g] || 0) + 1; return '<button type="button" data-g="' + g + '">' + x + '</button>'; }) + '</li>'; }).join('');
      c.groups.forEach(function (g) { max = Math.max(max, n[g[0]] || 0); });
      r.stage.innerHTML = '<div class="cw-t"><ul class="rv">' + rv + '</ul><div class="cw-g">' + c.groups.map(function (g, i) { return '<div style="--c:' + C[i] + '" data-b="' + g[0] + '"><span>' + esc(g[1]) + '<b>0</b></span><i></i></div>'; }).join('') + '</div></div>';
      var hit = {}, got = 0; r.stage.addEventListener('click', function (e) { var b = e.target.closest('[data-g]'); if (!b || b.classList.contains('on')) return; var g = b.getAttribute('data-g'), i = c.groups.findIndex(function (x) { return x[0] === g; }), row = $('[data-b="' + g + '"]', r.stage); b.style.setProperty('--c', C[i]); b.classList.add('on'); b.setAttribute('aria-pressed', 'true'); hit[g] = (hit[g] || 0) + 1; got++; $('b', row).textContent = hit[g]; $('i', row).style.width = hit[g] / max * 100 + '%'; r.say(got < all ? got + ' of ' + all + ' found.' : ''); if (got === all) r.win(c.win); });
    },
    hours: function (r) {
      var c = r.cfg, on = {};
      r.stage.innerHTML = '<div class="cw-h"><div class="tl" aria-hidden="true"></div><p class="tt" aria-live="polite"></p><ul>' + c.items.map(function (x, i) { return '<li><button type="button" data-i="' + i + '" aria-pressed="false"><span>' + esc(x.t) + '</span><small>' + x.m + ' min</small><em>' + esc(x.why) + '</em></button></li>'; }).join('') + '</ul><button type="button" class="bx" data-go>Is this a good plan?</button></div>';
      var tl = $('.tl', r.stage);
      function sum() { return c.items.reduce(function (a, x, i) { return a + (on[i] ? x.m : 0); }, 0); }
      function draw() { var s = sum(), m = Math.max(s, c.total); tl.innerHTML = c.items.map(function (x, i) { return on[i] ? '<i style="width:' + x.m / m * 100 + '%">' + x.m + '</i>' : ''; }).join(''); tl.classList.toggle('over', s > c.total); $('.tt', r.stage).textContent = s + ' of ' + c.total + ' minutes planned.' + (s > c.total ? ' That’s ' + (s - c.total) + ' too many.' : ''); }
      r.stage.addEventListener('click', function (e) {
        var b = e.target.closest('[data-i]'); if (b) { var i = b.getAttribute('data-i'); on[i] = !on[i]; b.setAttribute('aria-pressed', String(!!on[i])); r.say(''); return draw(); }
        if (!e.target.closest('[data-go]')) return; var miss = c.items.filter(function (x, i) { return x.need && !on[i]; });
        if (sum() > c.total) return r.say('It doesn’t fit into the afternoon. What can wait?'); if (miss.length) return r.say(miss.length === 1 ? 'Something’s missing that you’ll need tomorrow morning. Imagine somebody taps on the ad, comes to the shop, or believes a sentence.' : miss.length + ' things are missing without which the rest won’t work.'); r.say(''); r.win(c.win);
      }); draw();
    }
  };
  $$('[data-case]').forEach(function (root) {
    var r = { stage: $('[data-stage]', root), won: false, say: function (t) { $('.lab-say', root).textContent = t; }, win: function (t) { if (r.won) return; r.won = true; root.classList.add('won'); $('.lab-win-t', root).textContent = t; $('.lab-win', root).hidden = false; r.say(''); mark(root); } };
    try { r.cfg = JSON.parse($('script[type="application/json"]', root).textContent); K[root.getAttribute('data-case')](r); } catch (e) { console.error(e); r.stage.innerHTML = '<p>This piece can’t run in your browser. You can read on without it.</p>'; }
  });

  /* ---------------- the prompt */
  var cp = $('[data-copy]', $('.cs-pr')); if (cp) cp.addEventListener('click', function () { var t = $('.cs-pr pre').textContent, ok = function () { cp.textContent = 'Copied'; ev('case_prompt', slug); setTimeout(function () { cp.textContent = 'Copy the prompt'; }, 1800); }; if (navigator.clipboard) navigator.clipboard.writeText(t).then(ok, sel); else sel(); function sel() { var g = getSelection(), n = D.createRange(); n.selectNodeContents($('.cs-pr pre')); g.removeAllRanges(); g.addRange(n); } });
})();
