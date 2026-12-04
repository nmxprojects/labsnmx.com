/* NMX Labs · proposals sign-in. Owner only: Google sign-in as nmxprojects@gmail.com, checked by the backend,
   or the dashboard's admin key as a backup. The backend hands out a 30-day session; nothing else is stored here. */
(function () {
  if (window.NMXGATE) return;
  var BACKEND = 'https://script.google.com/macros/s/AKfycbyYTYcTqs6n_QhlNHhGYyjB_G1P4mqzAb0B1fURwsxkSEqJNQv5_p6UXCLPbcLWQkE/exec';
  var OWNER = 'nmxprojects@gmail.com', KEY = 'nmxp-session';
  var G = { backend: BACKEND, owner: OWNER, session: null, onAuthLost: null };
  function read() {
    try { var s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && s.token && s.exp > Date.now()) return s; } catch (e) {}
    return null;
  }
  G.session = read();
  G.signedIn = function () { G.session = read(); return !!G.session; };
  G.clear = function () { try { localStorage.removeItem(KEY); } catch (e) {} G.session = null; };
  G.call = function (op, data) {
    var p = { action: 'proposals', op: op, token: (G.session || {}).token || '' };
    Object.keys(data || {}).forEach(function (k) { if (data[k] != null) p[k] = typeof data[k] === 'object' ? JSON.stringify(data[k]) : String(data[k]); });
    return fetch(BACKEND, { method: 'POST', body: new URLSearchParams(p) }).then(function (r) {
      if (!r.ok) throw new Error('The backend answered ' + r.status + '.');
      return r.json();
    }).then(function (j) {
      if (j && j.error === 'auth') { G.clear(); if (G.onAuthLost) G.onAuthLost(); }
      return j;
    });
  };
  G.signOut = function () { var t = G.session; G.clear(); return t ? fetch(BACKEND, { method: 'POST', body: new URLSearchParams({ action: 'proposals', op: 'signout', token: t.token }) }).catch(function () {}) : Promise.resolve(); };
  function keep(j) {
    if (!j || !j.ok || !j.token) return false;
    G.session = { token: j.token, exp: j.exp, email: j.email, how: j.how };
    try { localStorage.setItem(KEY, JSON.stringify(G.session)); } catch (e) {}
    return true;
  }
  function cfg() {
    try { var c = JSON.parse(sessionStorage.getItem('nmxp-cfg') || 'null'); if (c) return Promise.resolve(c); } catch (e) {}
    return fetch(BACKEND + '?action=proposals_cfg').then(function (r) { return r.json(); }).then(function (c) {
      if (c && c.ok) try { sessionStorage.setItem('nmxp-cfg', JSON.stringify(c)); } catch (e) {}
      return c || {};
    }).catch(function () { return {}; });
  }
  var CSS = '.nxg{position:fixed;inset:0;z-index:2147483000;display:grid;place-items:center;padding:20px;background:#faf9f6;color:#111110;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;-webkit-font-smoothing:antialiased}' +
    '@media (prefers-color-scheme:dark){.nxg{background:#121211;color:#f1eee7}.nxg-card{background:#1b1a18!important;border-color:rgba(241,238,231,.13)!important}.nxg input{background:#121211!important;color:#f1eee7!important;border-color:rgba(241,238,231,.2)!important}.nxg-logo{filter:invert(1) hue-rotate(180deg)}}' +
    '.nxg-card{width:min(420px,100%);background:#fff;border:1px solid rgba(17,17,16,.1);border-radius:24px;padding:34px 28px 26px;box-shadow:0 30px 80px -40px rgba(17,17,16,.35);text-align:center}' +
    '.nxg-logo{height:22px;width:auto;margin:0 auto 22px;display:block}' +
    '.nxg h1{font-family:Liliana,Inter,system-ui,sans-serif;font-weight:400;font-size:34px;line-height:1;letter-spacing:-.02em;margin:0 0 10px}' +
    '.nxg p{margin:0 0 20px;font-size:14px;line-height:1.5;opacity:.72}' +
    '.nxg-g{min-height:44px;display:flex;justify-content:center;margin:0 0 6px}' +
    '.nxg-msg{min-height:20px;font-size:13px;font-weight:600;margin:10px 0 0}.nxg-msg.bad{color:#d9480f}' +
    '.nxg details{margin-top:18px;font-size:13px;text-align:left}.nxg summary{cursor:pointer;text-align:center;opacity:.7;list-style:none}.nxg summary::-webkit-details-marker{display:none}' +
    '.nxg-row{display:flex;gap:8px;margin-top:12px}.nxg input{flex:1;min-width:0;border:1px solid rgba(17,17,16,.18);border-radius:999px;padding:11px 15px;font:inherit;font-size:14px;background:#fff;color:#111110}' +
    '.nxg button{appearance:none;border:0;border-radius:999px;padding:11px 16px;font:600 14px/1 Inter,system-ui,sans-serif;background:#111110;color:#fff;cursor:pointer}' +
    '.nxg button.alt{background:transparent;color:inherit;border:1px solid rgba(17,17,16,.2);margin-top:10px;width:100%}' +
    '.nxg-foot{margin-top:18px;font-size:12px;opacity:.55}';
  /* Shows the sign-in screen and resolves once the backend has given out a session. */
  G.require = function (opts) {
    opts = opts || {};
    if (G.signedIn()) return Promise.resolve(G.session);
    return new Promise(function (done) {
      var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
      var box = document.createElement('div'); box.className = 'nxg'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true');
      var savedKey = ''; try { savedKey = localStorage.getItem('nmx-admin') || ''; } catch (e) {}
      box.innerHTML = '<div class="nxg-card">' + (opts.logo ? '<img class="nxg-logo" src="' + opts.logo + '" alt="NMX Labs">' : '') +
        '<h1>' + (opts.title || 'Proposals') + '</h1><p>Only ' + OWNER + ' can open this. Sign in with that Google account.</p>' +
        '<div class="nxg-g" id="nxgG"></div><div class="nxg-msg" id="nxgMsg"></div>' +
        '<details id="nxgKey"><summary>Use the dashboard admin key instead</summary>' +
        (savedKey ? '<button type="button" class="alt" id="nxgSaved">Use the key saved by your dashboard</button>' : '') +
        '<div class="nxg-row"><input type="password" id="nxgIn" placeholder="Admin key" autocomplete="current-password"><button type="button" id="nxgGo">Sign in</button></div></details>' +
        '<div class="nxg-foot">You stay signed in on this device for 30 days.</div></div>';
      document.body.appendChild(box);
      var msg = box.querySelector('#nxgMsg');
      function say(t, bad) { msg.textContent = t || ''; msg.className = 'nxg-msg' + (bad ? ' bad' : ''); }
      function finish(j) {
        if (keep(j)) { say('Signed in.'); setTimeout(function () { box.remove(); st.remove(); done(G.session); }, 250); }
        else say((j && j.error) || 'That didn’t work. Try again.', true);
      }
      function withKey(k) {
        if (!k) return; say('Checking…');
        fetch(BACKEND, { method: 'POST', body: new URLSearchParams({ action: 'proposals', op: 'signin', key: k }) })
          .then(function (r) { return r.json(); }).then(finish).catch(function () { say('Could not reach the backend. Check the connection.', true); });
      }
      box.querySelector('#nxgGo').onclick = function () { withKey(box.querySelector('#nxgIn').value.trim()); };
      box.querySelector('#nxgIn').onkeydown = function (e) { if (e.key === 'Enter') withKey(this.value.trim()); };
      var sk = box.querySelector('#nxgSaved'); if (sk) sk.onclick = function () { withKey(savedKey); };
      var web = /^https:$/.test(location.protocol);
      cfg().then(function (c) {
        if (!c.ok) { say('Could not reach the backend. Check the connection, then reload.', true); box.querySelector('#nxgKey').open = true; return; }
        if (c.keySignin === false) { var kd = box.querySelector('#nxgKey'); if (kd) kd.remove(); }
        if (!c.clientId || !web) {
          box.querySelector('#nxgG').innerHTML = '';
          say(!web ? 'Google sign-in works on labsnmx.com. Here, use the admin key.' : 'Google sign-in isn’t set up yet (GOOGLE_CLIENT_ID). Use the admin key for now.');
          var d = box.querySelector('#nxgKey'); if (d) d.open = true;
          return;
        }
        var s = document.createElement('script'); s.src = 'https://accounts.google.com/gsi/client'; s.async = true;
        s.onload = function () {
          try {
            google.accounts.id.initialize({ client_id: c.clientId, auto_select: true, login_hint: OWNER, itp_support: true, use_fedcm_for_prompt: true,
              callback: function (resp) {
                say('Checking with Google…');
                fetch(BACKEND, { method: 'POST', body: new URLSearchParams({ action: 'proposals', op: 'signin', credential: resp.credential }) })
                  .then(function (r) { return r.json(); }).then(finish).catch(function () { say('Could not reach the backend. Check the connection.', true); });
              } });
            google.accounts.id.renderButton(box.querySelector('#nxgG'), { type: 'standard', theme: 'filled_black', size: 'large', shape: 'pill', text: 'signin_with', logo_alignment: 'left', width: 280 });
            google.accounts.id.prompt();
          } catch (e) { say('Google sign-in could not start. Use the admin key.', true); }
        };
        s.onerror = function () { say('Google sign-in could not load. Use the admin key.', true); };
        document.head.appendChild(s);
      });
    });
  };
  window.NMXGATE = G;
})();
