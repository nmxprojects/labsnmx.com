/* v152 (29 Dec 2026): every long list in the Creator can be searched. The list itself stays what it was, a normal dropdown the rest of the page
   reads and writes; only opening it is different: a small panel with a search box. Short lists open as before. */
(function () {
  'use strict';
  var D = document, box = null, sel = null, R = [], AT = -1, T0 = null;
  function e(t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function flat(t) { return String(t || '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[’‘']/g, '').toLowerCase(); }
  function wants(s) {                                                   // twelve entries or more, or a handful of long ones such as headlines
    if (!s || s.disabled || s.multiple || s.size > 1 || s.hasAttribute('data-nopick')) return false; var o = s.options, n = o.length; if (s.hasAttribute('data-pick') || n >= 12) return true; if (n < 6) return false;
    var L = 0; for (var i = 0; i < n; i++) L += o[i].text.length; return L / n > 28;
  }
  function make() {
    box = D.createElement('div'); box.className = 'fp'; box.hidden = true; box.setAttribute('role', 'dialog');
    box.innerHTML = '<div class="fp-s"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6"/><path d="m15.600 15.600 4 4"/></svg><input type="search" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="true" aria-controls="fpL" aria-autocomplete="list" placeholder="Search"><button type="button" aria-label="Close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7 7 17"/></svg></button></div><ul id="fpL" role="listbox"></ul><p role="status"></p>';
    box.querySelector('input').addEventListener('input', list); box.querySelector('input').addEventListener('keydown', key); box.querySelector('button').addEventListener('click', function () { close(true); });
    box.addEventListener('mousemove', function (ev) { var li = ev.target.closest('[data-i]'); if (li && Number(li.getAttribute('data-i')) !== AT) { AT = Number(li.getAttribute('data-i')); mark(false); } });
    box.addEventListener('click', function (ev) { var li = ev.target.closest('[data-i]'); if (li) take(Number(li.getAttribute('data-i'))); });
  }
  function name(s) { var l = s.getAttribute('aria-label') || (s.labels && s.labels[0] && s.labels[0].cloneNode(true)); if (l && l.nodeType) { Array.prototype.forEach.call(l.querySelectorAll('small,select'), function (n) { n.remove(); }); l = l.textContent; } return String(l || '').replace(/\s+/g, ' ').trim(); }
  function open(s, start) {
    if (!box) make(); if (sel === s && !box.hidden) return close(true); sel = s; var i = box.querySelector('input'), n = name(s); box.setAttribute('aria-label', n || 'Choose from the list'); i.placeholder = 'Search' + (n && n.length < 34 ? ': ' + n.charAt(0).toLowerCase() + n.slice(1) : ''); i.value = start || '';
    (s.closest('dialog[open]') || D.body).appendChild(box); box.hidden = false; AT = -1; list(); place(); i.focus({ preventScroll: true }); s.setAttribute('aria-expanded', 'true');
  }
  function close(back) { if (!box || box.hidden) return; box.hidden = true; var s = sel; sel = null; if (s) { s.removeAttribute('aria-expanded'); if (back && s.isConnected) s.focus({ preventScroll: true }); } }
  function list() {
    var q = box.querySelector('input').value, W = flat(q).split(/\s+/).filter(Boolean), g = null, h = '', cur = sel.selectedIndex; R = [];
    Array.prototype.forEach.call(sel.options, function (o, i) {
      if (o.disabled || o.hidden) return; var t = flat(o.text + ' ' + (o.parentNode.tagName === 'OPTGROUP' ? o.parentNode.label : '')); if (!W.every(function (w) { return t.indexOf(w) > -1; })) return;
      var p = o.parentNode.tagName === 'OPTGROUP' ? o.parentNode : null; if (p !== g) { g = p; if (p) h += '<li class="fp-g" role="presentation">' + e(p.label) + '</li>'; }
      h += '<li role="option" id="fpO' + R.length + '" data-i="' + R.length + '" aria-selected="' + (i === cur) + '">' + bold(o.text, W) + '</li>'; if (i === cur && !W.length) AT = R.length; R.push(i);
    });
    if (W.length) AT = R.length ? 0 : -1; box.querySelector('ul').innerHTML = h; box.querySelector('p').textContent = !R.length ? 'Nothing matches “' + q.trim() + '”.' : W.length ? R.length + ' of ' + sel.options.length : ''; mark(true);
  }
  function bold(t, W) { if (!W.length) return e(t); var f = flat(t); if (f.length !== t.length) return e(t); var on = []; W.forEach(function (w) { for (var i = f.indexOf(w); i > -1; i = f.indexOf(w, i + w.length)) for (var k = i; k < i + w.length; k++) on[k] = 1; }); var o = '', b = 0; for (var i = 0; i < t.length; i++) { if (!!on[i] !== !!b) { o += b ? '</b>' : '<b>'; b = !b; } o += e(t[i]); } return o + (b ? '</b>' : ''); }
  function mark(see) { var u = box.querySelector('ul'), i = box.querySelector('input'); Array.prototype.forEach.call(u.querySelectorAll('.on'), function (x) { x.classList.remove('on'); }); var li = u.querySelector('[data-i="' + AT + '"]'); if (li) { li.classList.add('on'); i.setAttribute('aria-activedescendant', li.id); if (see) { var a = li.offsetTop - u.offsetTop; if (a < u.scrollTop || a + li.offsetHeight > u.scrollTop + u.clientHeight) u.scrollTop = a - u.clientHeight / 2; } } else i.removeAttribute('aria-activedescendant'); }
  function take(k) { var s = sel, i = R[k]; if (!s || i == null) return; close(true); if (s.selectedIndex === i) return; s.selectedIndex = i; s.dispatchEvent(new Event('input', { bubbles: true })); s.dispatchEvent(new Event('change', { bubbles: true })); }
  function key(ev) {
    var k = ev.key, n = R.length; if (k === 'Escape') { ev.preventDefault(); ev.stopPropagation(); return close(true); } if (k === 'Tab') return close(false); if (k === 'Enter') { ev.preventDefault(); return take(AT); }
    var d = { ArrowDown: 1, ArrowUp: -1, PageDown: 8, PageUp: -8 }[k]; if (!d || !n) return; ev.preventDefault(); AT = Math.max(0, Math.min(n - 1, AT < 0 ? 0 : AT + d)); mark(true);
  }
  function place() {
    if (!sel || box.hidden) return; var r = sel.getBoundingClientRect(), W = innerWidth, H = innerHeight; if (!sel.isConnected || (!r.width && !r.height)) return close(false);
    if (W < 640) { box.className = 'fp fp-low'; box.style.cssText = ''; return; } box.className = 'fp'; var w = Math.min(W - 24, Math.max(r.width, 380)), x = Math.max(12, Math.min(r.left, W - w - 12)), below = H - r.bottom - 16, up = below < 280 && r.top > below, h = Math.min(420, (up ? r.top : below + 6) - 14);
    box.style.cssText = 'left:' + x + 'px;width:' + w + 'px;max-height:' + Math.max(200, h) + 'px;' + (up ? 'bottom:' + (H - r.top + 6) + 'px' : 'top:' + (r.bottom + 6) + 'px');
  }
  function hit(ev) { var s = ev.target && ev.target.tagName === 'SELECT' ? ev.target : ev.target && ev.target.tagName === 'OPTION' ? ev.target.closest('select') : null; return wants(s) ? s : null; }
  D.addEventListener('mousedown', function (ev) { var s = ev.button ? null : hit(ev); if (s) { ev.preventDefault(); return open(s); } if (box && !box.hidden && !box.contains(ev.target)) close(false); }, true);
  D.addEventListener('touchstart', function (ev) { var t = ev.touches[0]; T0 = hit(ev) ? [t.clientX, t.clientY] : null; }, { passive: true, capture: true });
  D.addEventListener('touchend', function (ev) { var s = T0 && hit(ev), t = ev.changedTouches[0]; if (s && Math.abs(t.clientX - T0[0]) < 10 && Math.abs(t.clientY - T0[1]) < 10) { ev.preventDefault(); open(s); } T0 = null; }, { passive: false, capture: true });
  D.addEventListener('keydown', function (ev) { var s = hit(ev); if (!s || ev.ctrlKey || ev.metaKey) return; if (/^( |Enter|ArrowDown|ArrowUp)$/.test(ev.key) || (ev.key.length === 1 && !ev.altKey)) { ev.preventDefault(); open(s, ev.key.length === 1 && ev.key !== ' ' ? ev.key : ''); var i = box.querySelector('input'); i.setSelectionRange(i.value.length, i.value.length); } }, true);
  window.addEventListener('resize', place); window.addEventListener('scroll', function (ev) { if (box && !box.hidden && !box.contains(ev.target)) place(); }, true);
  /* lists of cards with articles or news get a search box above them, once they're long enough to need one */
  var CARDS = [['#nLive .news', '.nrow', 'Search your news stories', 1], ['#v-stories .card>.plist', 'li', 'Search', 1], ['#sx-modalIn .plist', 'li', 'Search your articles', 0]], HAVE = {}, DUE = 0;
  function sift(f) { var W = flat(f.i.value).split(/\s+/).filter(Boolean), n = 0, L = f.box.querySelectorAll(':scope > ' + f.row); Array.prototype.forEach.call(L, function (r) { var t = flat(r.textContent), y = W.every(function (w) { return t.indexOf(w) > -1; }); r.classList.toggle('fl-no', !y); if (y) n++; }); f.p.textContent = !W.length ? '' : n ? n + ' of ' + L.length : 'Nothing matches “' + f.i.value.trim() + '”.'; }
  function cards() {
    DUE = 0; CARDS.forEach(function (c) {
      var b = D.querySelector(c[0]), f = HAVE[c[0]]; if (f && f.box === b && f.i.isConnected) return; if (!b || b.querySelectorAll(':scope > ' + c[1]).length < 8) { if (f && f.el.isConnected) f.el.remove(); if (!b) HAVE[c[0]] = null; return; }
      var el = D.createElement('div'), q = f && c[3] ? f.i.value : ''; el.className = 'fl'; el.innerHTML = '<input type="search" autocomplete="off" spellcheck="false" placeholder="' + c[2] + '" aria-label="' + c[2] + '"><span role="status"></span>'; if (f && f.el.isConnected) f.el.remove(); b.parentNode.insertBefore(el, b);
      f = HAVE[c[0]] = { box: b, row: c[1], el: el, i: el.firstChild, p: el.lastChild }; f.i.value = q; f.i.addEventListener('input', function (ev) { ev.stopPropagation(); sift(f); }); f.i.addEventListener('change', function (ev) { ev.stopPropagation(); }); if (q) sift(f);
    });
  }
  new MutationObserver(function () { if (!DUE) DUE = setTimeout(cards, 60); }).observe(D.body || D.documentElement, { childList: true, subtree: true });
  window.NMX_PICK = { open: open, close: close, wants: wants };
  var css = D.createElement('style'); css.id = 'nmx-v152p'; css.textContent = '\
.fp{position:fixed;z-index:960;display:flex;flex-direction:column;background:#fff;color:#1f2330;border-radius:22px;border:1px solid #e3e6ee;overflow:hidden;font-size:14.5px;line-height:1.4}.fp[hidden]{display:none}.fp-low{left:8px;right:8px;bottom:8px;max-height:72vh;max-height:72dvh}\
.fp-s{display:flex;align-items:center;gap:10px;padding:8px 8px 8px 18px;border-bottom:1px solid #eef0f5}.fp-s svg{width:18px;height:18px;fill:none;stroke:#6b7083;stroke-width:1.8;stroke-linecap:round;flex:none}.fp-s input{flex:1;min-width:0;border:0;background:none;font:inherit;font-size:16px;color:inherit;padding:8px 0;margin:0;outline:0;box-shadow:none;appearance:none}.fp-s input::-webkit-search-cancel-button{display:none}.fp-s button{border:0;background:none;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;cursor:pointer;flex:none}.fp-s button:hover{background:#f3f4f8}\
.fp ul{list-style:none;margin:0;padding:6px;overflow:auto;flex:1;min-height:0;overscroll-behavior:contain}.fp li{padding:10px 14px;border-radius:14px;cursor:pointer;overflow-wrap:anywhere;margin:0}.fp li.on{background:#f3f4f8}.fp li b{font-weight:600}.fp li[aria-selected=true]{color:#4f5a9b;font-weight:500}.fp li.fp-g{font-size:12.8px;color:#6b7083;padding:12px 14px 4px;cursor:default}.fp p{margin:0;padding:8px 20px 12px;font-size:12.8px;color:#6b7083}.fp p:empty{display:none}\
\
.fl{display:flex;align-items:center;gap:14px;margin:0 0 12px}.row+.fl,.hint+.fl{margin-top:16px}.fl input{flex:1;min-width:0;max-width:420px;border:0;background:#f3f4f8;border-radius:999px;font:inherit;font-size:14.5px;color:#1f2330;padding:11px 20px;margin:0;min-height:44px;box-shadow:none;outline:0!important}.fl input:focus{box-shadow:0 0 0 2px #5b66a8}.fl span{font-size:13px;color:#6b7083}.fl-no{display:none!important}\
@media (max-width:640px){#nLive .nrow{grid-template-columns:72px minmax(0,1fr)}#nLive .nrow .th{width:72px;height:48px}#nLive .nrow>.row{grid-column:1/-1;flex-wrap:wrap}#v-stories .pg-tools{flex-wrap:wrap}.att-l{grid-template-columns:minmax(0,1fr)!important}.att-l li>div{min-width:0;flex:1;grid-template-columns:minmax(0,1fr)}.att-r{flex-wrap:wrap}.att select{max-width:100%;min-width:0}#v-stories .plist li{grid-template-columns:72px minmax(0,1fr)}#v-stories .plist li>.btn,#v-stories .plist li>.row{grid-column:2;justify-self:start}}\
@media (pointer:coarse){.fl input{font-size:16px}.fp li{padding:13px 14px}}'; D.head.appendChild(css);
})();
