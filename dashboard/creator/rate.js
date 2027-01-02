/* v168 (2 Jan 2027): THE GOOGLE BOX ON THE SITE. Where an article or a lesson ends, readers see one small box with Google's logo (assets/google-ask.js). Without a link it asks them to
   add NMX Labs to their favourites on Google; with the review link of your Business Profile it asks for a rating. The link is saved here, in the Google room, and goes to
   content/partners.json ("google-reviews"); the site build checks it and writes assets/google.json. window.NMX_RATE. */
(function () {
  'use strict';
  var D = document, N = window.NMX, LINK = null, BUSY = false, MSG = '', TXT = null; if (!N) return;
  var GOOD = /^https:\/\/(g\.page|g\.co|share\.google|maps\.app\.goo\.gl|(www\.|search\.|maps\.)?google\.(com|co\.in))\/\S{2,400}$/;
  function e(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function load() { LINK = ''; fetch('/assets/google.json?t=' + Math.floor(Date.now() / 6e4), { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : {}; }).then(function (j) { LINK = String((j || {}).review || ''); draw(); }, function () {}); }
  function inner() {
    if (LINK === null) load(); var v = TXT != null ? TXT : LINK || '';
    return '<h3>The Google box on the site<small>' + (LINK ? 'asks readers to rate us' : 'asks readers to add us to their favourites') + '</small></h3><p>It stands where an article or a lesson ends, with Google’s logo and a line that makes people smile. ' + (LINK ? 'A press opens your review page on Google.' : 'For ratings, Google needs a Business Profile of NMX Labs. Google gives one only to businesses that <a href="https://support.google.com/business/answer/13763036" target="_blank" rel="noopener">meet their customers in person</a>, at their place or at the customer’s. If you do, create it under nmxprojects@gmail.com, hide the address if it’s your home, and paste <a href="https://support.google.com/business/answer/16816815" target="_blank" rel="noopener">its review link</a> here.') + '</p>' +
      '<div class="rt-r"><input class="in" type="url" data-rt="link" value="' + e(v) + '" placeholder="https://g.page/r/…/review" aria-label="Your review link from Google"><button type="button" class="btn btn--go btn--sm" data-rt="save"' + (BUSY ? ' disabled' : '') + '>' + (BUSY ? 'Saving…' : 'Save') + '</button>' + (LINK ? '<button type="button" class="btn btn--sm" data-rt="off"' + (BUSY ? ' disabled' : '') + '>Take it off</button>' : '') + '</div>' + (MSG ? '<p role="status">' + e(MSG) + '</p>' : '') + '<p class="gl-ft">Ask for honest reviews only, and never give anything for one: Google removes them.</p>';
  }
  function html() { return '<div class="gl-c" id="ggRate">' + inner() + '</div>'; }
  function draw() { var b = D.getElementById('ggRate'); if (b && !(D.activeElement && b.contains(D.activeElement) && D.activeElement.tagName === 'INPUT')) b.innerHTML = inner(); }
  function save(u) {
    if (u && !GOOD.test(u)) { MSG = 'That isn’t an address of Google. In your Business Profile choose “Ask for reviews” and copy the link there.'; return draw(); } if (!window.NMX_DASH) { MSG = 'Sign in to the Creator first.'; return draw(); }
    BUSY = true; MSG = ''; draw(); window.NMX_DASH.call('site_save', { kind: 'pages', title: u ? 'Review link for the Google box' : 'Review link off', files: JSON.stringify([{ path: 'content/partners.json', text: JSON.stringify({ 'google-reviews': u ? { review: u } : null }) }]) }).then(function (j) { if (!j || !j.ok) throw new Error((j && j.error) || 'The backend didn’t answer.'); LINK = u; TXT = null; MSG = u ? 'Saved. In a few minutes the box asks for ratings.' : 'Off. In a few minutes the box asks people to add us to their favourites again.'; }).then(null, function (x) { MSG = 'It didn’t save: ' + x.message; }).then(function () { BUSY = false; draw(); });
  }
  D.addEventListener('click', function (ev) { var b = ev.target.closest && ev.target.closest('#ggRate [data-rt]'); if (!b) return; var a = b.getAttribute('data-rt'), i = D.querySelector('#ggRate [data-rt="link"]'), v = i ? i.value.trim() : ''; if (a === 'save') { b.focus(); if (!v) { MSG = 'Paste the link first.'; return draw(); } save(v); } if (a === 'off') { b.focus(); save(''); } });
  D.addEventListener('input', function (ev) { if (ev.target.matches && ev.target.matches('#ggRate [data-rt="link"]')) TXT = ev.target.value; });
  window.NMX_RATE = { html: html };
  var css = D.createElement('style'); css.textContent = '.rt-r{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 4px}.rt-r input{flex:1 1 260px;min-width:0}.gl.gg #ggRate p a{color:var(--tx);text-underline-offset:3px}'; D.head.appendChild(css);
})();
