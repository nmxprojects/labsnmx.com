/* v164 (31 Dec 2026): the affiliate page for the owner alone. Nothing shows before the Google sign-in the dashboard uses; the brands come from the private sheet, also those
   that haven't said yes. Inside the Affiliate section (?in=1) it is the picture of the page; opened by itself it says on top who can see it. */
(function () {
  'use strict';
  var D = document, G = window.NMXGATE, S = window.NMX_SHELF, main = D.getElementById('afPage'), box = D.getElementById('afBrands'), KEY = 'nmx-aff-room', IN = /[?&]in=1/.test(location.search), was = '', USE = null;
  if (!G || !S || !main || !box) return;
  function kept() { try { return JSON.parse(localStorage.getItem(KEY) || 'null') || {}; } catch (x) { return {}; } }
  function used(b) {                                                       // the articles on the site that link to it, and the lessons he has put it into, as readers would find them here
    if (!USE) return []; var h = (/^https?:\/\/(?:www\.)?([^\/?#:]+)/i.exec(b.url) || [])[1] || ''; h = h.toLowerCase(); if (USE.used && USE.used[b.id]) return USE.used[b.id];
    return (USE.posts || []).filter(function (p) { return (p[2] || []).some(function (x) { return x === h || x.slice(-h.length - 1) === '.' + h; }); }).map(function (p) { return { path: p[0], title: p[1], pic: p[3] }; }).concat((USE.lessons || []).filter(function (l) { return (b.lessons || {})[l[0]]; }).map(function (l) { return { path: '/learn/' + l[0] + '/', title: l[1] }; }));
  }
  function draw() {
    var L = (kept().L || []).filter(function (b) { return b && b.id && b.name && b.url && b.state !== 'off'; }), h = L.map(function (b) { return S.shelf(b, used(b)); }).join('\n') || '<p class="af-none">No brand yet. Add one in the Affiliate section of the Creator.</p>'; main.hidden = false; if (h !== was) { box.innerHTML = h; was = h; } bar(L);
  }
  function bar(L) {
    if (IN) return; var b = D.getElementById('afOwn'), on = L.filter(function (x) { return x.state === 'live'; }), off = L.filter(function (x) { return x.state !== 'live'; }).map(function (x) { return x.name; }); if (!b) { b = D.createElement('div'); b.id = 'afOwn'; b.className = 'af-own'; D.body.insertBefore(b, D.body.firstChild); }
    b.innerHTML = '<p></p><a href="/dashboard/creator/#affiliate">Open it in the Creator</a>'; b.firstChild.textContent = on.length ? 'This is your preview. Readers see the page at labsnmx.com/affiliate/' + (off.length ? ', without ' + off.join(' and ') : '') + '.' : 'Only you can see this page. Readers get “page not found” until you make it live.';
  }
  function start() {
    draw(); window.addEventListener('storage', function (ev) { if (ev.key === KEY) draw(); }); D.addEventListener('nmx-cast', draw);
    fetch('/dashboard/affiliate.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) { if (j) { USE = j; draw(); } }).catch(function () {});
    if (IN && kept().L) return;                                             // the section around it has just read the sheet
    fetch(G.backend, { method: 'POST', body: new URLSearchParams({ action: 'admin', op: 'ox', token: G.session.token }) }).then(function (r) { return r.json(); }).then(function (j) {
      if (!j || !j.ok) return; var o = kept(); o.up = {}; o.L = (j.items || []).filter(function (i) { return /^aff:/.test(i.id) && i.data; }).map(function (i) { o.up[i.data.id] = i.up; return i.data; }); try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (x) {} draw();
    }).catch(function () {});
  }
  G.require({ logo: '/assets/logo.png', title: 'Affiliate page' }).then(start);
})();
