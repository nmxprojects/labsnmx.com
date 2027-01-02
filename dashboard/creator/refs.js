/* v168 (2 Jan 2027): A PICTURE MADE FROM YOUR OWN REFERENCE. Until now "Improve with AI" sent the whole story of the old picture along, so a reference that went with it
   was ignored and the old picture came back. Here the reference leads: a short prompt names what to take from it (layout, light and colours, mood, scene, lettering),
   with its shape and main colours measured in this browser; the old picture's story stays out. It is a tab in the one picture window, for posts, news, slides and stories.
   Copy and paste only: nothing is sent anywhere from here. window.NMX_REF. */
(function () {
  'use strict';
  var N = window.NMX, D = document; if (!N) return;
  var TAKE = [['layout', 'Layout', 'Layout: where the subject stands, how large it is, how close the camera is, the crop and the empty space.'], ['light', 'Light and colours', 'Light and colours: where the light comes from, how soft it is, the shadows and the palette.'], ['mood', 'Mood and craft', 'Mood and craft: the kind of picture it is (photograph, illustration, collage), its materials, its sharpness and grain.'], ['scene', 'The scene', 'The scene: the same kind of subject, gesture and setting.']];
  function e(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function cut(s, n) { s = String(s || '').replace(/\s+/g, ' ').trim(); return s.length > n ? s.slice(0, n - 1).replace(/\s+\S*$/, '') + '…' : s; }
  function dot(s) { s = String(s || '').replace(/\s+/g, ' ').trim(); return s && !/[.!?…]$/.test(s) ? s + '.' : s; }
  function fix(st) { st.L = st.L || []; st.what = st.what || ''; st.words = st.words || ''; st.off = st.off || ''; return st; }

  /* ---------------------------------------------------------------- what can be measured: its shape, how dark it is, its main colours */
  function measure(src) {
    return new Promise(function (ok) {
      var im = new Image(); im.onerror = function () { ok({}); }; im.onload = function () {
        try {
          var c = D.createElement('canvas'), g, d, B = {}, i, sum = 0, n = 0, out = []; c.width = c.height = 72; g = c.getContext('2d'); g.drawImage(im, 0, 0, 72, 72); d = g.getImageData(0, 0, 72, 72).data;
          for (i = 0; i < d.length; i += 4) { var k = (d[i] >> 5) + '-' + (d[i + 1] >> 5) + '-' + (d[i + 2] >> 5), b = B[k] = B[k] || [0, 0, 0, 0]; b[0] += d[i]; b[1] += d[i + 1]; b[2] += d[i + 2]; b[3]++; sum += 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]; n++; }
          Object.keys(B).map(function (k) { return B[k]; }).sort(function (x, y) { return y[3] - x[3]; }).forEach(function (b) { var q = [b[0] / b[3], b[1] / b[3], b[2] / b[3]]; if (out.length < 5 && b[3] / n > 0.02 && !out.some(function (o) { return Math.abs(o.q[0] - q[0]) + Math.abs(o.q[1] - q[1]) + Math.abs(o.q[2] - q[2]) < 64; })) out.push({ q: q, s: b[3] / n }); });
          ok({ w: im.naturalWidth, h: im.naturalHeight, lum: Math.round(sum / n), col: out.map(function (o) { return '#' + o.q.map(function (x) { return ('0' + Math.round(x).toString(16)).slice(-2); }).join(''); }) });
        } catch (x) { ok({ w: im.naturalWidth, h: im.naturalHeight }); }
      }; im.src = src;
    });
  }
  function shape(m) { var r = m.w / m.h; return !m.w ? '' : r > 1.12 ? 'landscape' : r < 0.89 ? 'upright' : 'square'; }

  /* ---------------------------------------------------------------- the prompt: short, and the reference first */
  function prompt(A, st) {
    fix(st); var b = A.about || {}, R = st.L, many = R.length > 1, W = A.size || [1200, 675], words = st.words.trim(), T = [], ratio = W[0] / W[1];
    T.push('Make one picture. Answer with the picture only.', '', many ? 'The ' + R.length + ' pictures I attached are my references, in this order. Wherever anything below disagrees with them, they win.' : 'The picture I attached is my reference. Ours has to look as if the same person had made both, one after the other. Wherever anything below disagrees with the reference, the reference wins.', '', 'TAKE FROM ' + (many ? 'THEM' : 'IT'));
    R.forEach(function (x, i) {
      var t = (x.take || []).length ? TAKE.filter(function (y) { return x.take.indexOf(y[0]) > -1; }) : TAKE, m = x.m || {}, f = [shape(m), m.col && m.col.length ? 'mostly ' + m.col.slice(0, 4).join(', ') : '', m.lum != null ? (m.lum < 90 ? 'dark overall' : m.lum > 175 ? 'bright overall' : '') : ''].filter(Boolean);
      if (many) T.push('Image ' + (i + 1) + ':'); t.forEach(function (y) { T.push('- ' + y[2]); }); if (x.note) T.push('- Above all: ' + dot(x.note)); if (f.length) T.push('- Measured in the file: ' + f.join('; ') + '.');
    });
    if (words) T.push('- The lettering, if it has any: the same kind of letters, as large, in the same place.');
    T.push('', 'WHAT OURS SHOWS', st.what.trim() ? dot(st.what) : 'One simple scene that fits both the reference’s layout and this piece. No symbols and no visual joke unless the reference has one.');
    T.push('It stands with ' + (b.kind && !/^(a|an|the)\b/i.test(b.kind) ? 'a ' : '') + (b.kind || 'a piece') + (b.piece ? ', “' + cut(b.piece, 140) + '”' : '') + '. ' + dot(cut(b.body || b.heading || '', 260)));
    if (st.keep && A.now && A.now()) T.push('Keep the idea of the picture we have now' + (st.old ? ': ' + dot(cut(st.old, 200)) : ', which I attached last.') + ' Everything about how it looks comes from the reference.');
    T.push('', 'WHAT STAYS OUT', '- The person in the reference. If ours shows somebody, invent another person, with skin and hair as they really look.', '- The reference’s brand names, logos, slogans and product. Where it shows a product, show a plain one with no name on it.', words ? '- All other words. The only words in the picture are “' + words.replace(/[“”"]/g, '') + '”, spelled exactly like this.' : '- Words, letters and numbers of any kind. Our page adds its own.');
    T.push('', 'SIZE', W[0] + ' × ' + W[1] + ' pixels' + (ratio > 1.12 ? ', landscape' : ratio < 0.89 ? ', upright' : ', square') + '.' + (R[0] && R[0].m && R[0].m.w && Math.abs(Math.log(R[0].m.w / R[0].m.h / ratio)) > 0.12 ? ' The reference has another shape: keep its layout, let the background go on ' + (R[0].m.w / R[0].m.h < ratio ? 'to the left and the right' : 'above and below') + ', stretch nothing and cut nothing off the subject.' : ''));
    T.push('', 'Before you send it, look at the reference once more. If the light, the colours or the distance of the camera differ, make it again.'); return T.join('\n');
  }
  function note(st) { return 'This doesn’t follow my reference yet. ' + (st.off.trim() ? 'What’s off: ' + dot(st.off) + ' ' : '') + 'Look at the reference I attached again and compare the two: layout, distance of the camera, light, colours, mood. Make the picture again with the differences gone. Change nothing that already matches, and answer with the picture only.'; }

  /* ---------------------------------------------------------------- the tab */
  function html(A, st) {
    fix(st); var n = st.L.length, h = '<p class="px-p">Give me a picture you like. Ours takes its look from it' + (A.now && A.now() ? ', and nothing from the one that’s there now.' : '.') + '</p>';
    if (!n) return h + '<div class="rf-dz big" data-rfdrop="ref"><b>Drop your reference here</b><div class="px-row"><button type="button" class="px-b go" data-rf="pick">Choose a picture</button><button type="button" class="px-b" data-rf="clip">Paste it</button></div><small>An ad, a photo, a poster. It stays in this browser.</small></div>';
    h += st.L.map(function (x, i) { return '<div class="rf-c" data-rfdrop="ref"><img src="' + e(x.d) + '" alt="Your reference"><div><b>' + (n > 1 ? 'Reference ' + (i + 1) : 'Your reference') + '</b><p class="rf-l">What should ours take from it?</p><div class="rf-ch" role="group" aria-label="What to take from it"><button type="button" data-rfk="' + i + ':" aria-pressed="' + !(x.take || []).length + '">Everything</button>' + TAKE.map(function (t) { return '<button type="button" data-rfk="' + i + ':' + t[0] + '" aria-pressed="' + ((x.take || []).indexOf(t[0]) > -1) + '">' + t[1] + '</button>'; }).join('') + '</div>' + (x.m && x.m.col && x.m.col.length ? '<p class="rf-co" aria-hidden="true">' + x.m.col.map(function (c) { return '<i style="background:' + e(c) + '"></i>'; }).join('') + '</p>' : '') + '<button type="button" class="px-k" data-rfdel="' + i + '">Remove</button></div></div>'; }).join('');
    if (n < 3) h += '<div class="px-row"><button type="button" class="px-b s" data-rf="pick">Add another</button><button type="button" class="px-b s" data-rf="clip">Paste another</button></div>';
    h += '<label>What should be in ours?<textarea data-rfi="what" rows="3" placeholder="For example: a woman in her thirties with a dropper of serum at her cheek, a plain brown wall behind her. Leave it empty and the AI chooses from the article.">' + e(st.what) + '</textarea></label><label>Words in the picture<input type="text" data-rfi="words" value="' + e(st.words) + '" placeholder="None"></label>';
    if (A.now && A.now()) h += '<label class="px-ck"><input type="checkbox" data-rfi="keep"' + (st.keep ? ' checked' : '') + '> Keep the idea of the picture we have now</label>';
    h += '<ol class="rf-s"><li><div><b>Copy the ' + (n > 1 ? 'references' : 'reference') + '</b><small>In ChatGPT, paste ' + (n > 1 ? 'them in this order' : 'it') + ' before the prompt.</small></div><div class="px-row">' + st.L.map(function (x, i) { return '<button type="button" class="px-b' + (x.did ? '' : ' go') + '" data-rfc="' + i + '">' + (x.did ? 'Copied. Copy again' : n > 1 ? 'Copy ' + (i + 1) : 'Copy the picture') + '</button>'; }).join('') + '</div></li>' +
      '<li><div><b>Copy the prompt</b><small>It opens ChatGPT. Paste both, then send.</small></div><div class="px-row"><button type="button" class="px-b go" data-rf="go">Copy and open ChatGPT</button><button type="button" class="px-k" data-rf="copy">Copy only</button><button type="button" class="px-k" data-rf="see">' + (st.see ? 'Hide it' : 'Read it') + '</button></div></li></ol><textarea class="rf-p" readonly rows="14" aria-label="The prompt"' + (st.see ? '' : ' hidden') + '>' + e(prompt(A, st)) + '</textarea>' +
      '<div class="rf-dz" data-rfdrop="new"><b>Bring the new picture back</b><div class="px-row"><button type="button" class="px-b go" data-rf="back">Paste it</button><button type="button" class="px-b" data-rf="up">Upload it</button></div><small>Or drop it here.</small></div>' +
      (st.sent ? '<div class="rf-n"><label>It doesn’t look like the reference yet?<input type="text" data-rfi="off" value="' + e(st.off) + '" placeholder="What’s off? For example: too bright, the face is too far away"></label><button type="button" class="px-b s" data-rf="note">Copy a note for the same chat</button></div>' : ''); return h;
  }
  function add(files, A, st, hx) {
    fix(st); files = [].slice.call(files || []).filter(function (f) { return /^image\//.test(f.type); }).slice(0, 3 - st.L.length); if (!files.length) return Promise.resolve(hx.toast(st.L.length > 2 ? 'Three references are the most an image AI can follow.' : 'That wasn’t a picture.', true));
    return Promise.all(files.map(function (f) { return hx.shrink(f, 1400).then(function (r) { return hx.data(r.blob); }).then(function (d) { return measure(d).then(function (m) { return { d: d, m: m, take: [], note: '' }; }); }); })).then(function (L) { st.L = st.L.concat(L); st.sent = 0; hx.saveRef(); hx.draw(); }, function () { hx.toast('That picture couldn’t be read. Try a JPEG or PNG.', true); });
  }
  function bring(blob, st, hx) { return hx.put(blob, { made: true, newAlt: true, alt: cut(st.what, 125) }).then(function () { if (!st.what.trim()) hx.toast('The picture is in. Write a new alt text: the old one described the old picture.'); }); }
  function click(b, A, st, hx) {
    fix(st); var a = b.getAttribute('data-rf'), i;
    if (b.hasAttribute('data-rfk')) { var p = b.getAttribute('data-rfk').split(':'), x = st.L[+p[0]]; if (x) x.take = !p[1] ? [] : x.take.indexOf(p[1]) > -1 ? x.take.filter(function (y) { return y !== p[1]; }) : x.take.concat(p[1]); if (x && x.take.length === TAKE.length) x.take = []; hx.saveRef(); hx.draw(); return true; }
    if (b.hasAttribute('data-rfdel')) { st.L.splice(+b.getAttribute('data-rfdel'), 1); st.sent = 0; hx.saveRef(); hx.draw(); return true; }
    if (b.hasAttribute('data-rfc')) { i = +b.getAttribute('data-rfc'); hx.copyImage(st.L[i].d).then(function () { st.L[i].did = 1; hx.toast('Copied. Paste it in ChatGPT, then come back for the prompt.'); hx.draw(); }, function () { window.open(st.L[i].d, '_blank', 'noopener'); hx.toast('This browser wouldn’t copy it. Drag the file itself into ChatGPT.', true); }); return true; }
    if (a === 'pick') { hx.files(true).then(function (F) { if (F.length) add(F, A, st, hx); }); return true; } if (a === 'clip') { hx.fromClip().then(function (L) { return add(L, A, st, hx); }, function (x2) { hx.toast(x2.message, true); }); return true; }
    if (a === 'see') { st.see = !st.see; hx.draw(); return true; }
    if (a === 'go' || a === 'copy') { var was = st.L.some(function (y) { return y.did; }); hx.copy(prompt(A, st), was ? 'Prompt copied. Paste it under the reference.' : 'Prompt copied. Attach the reference first: without it the AI has nothing to follow.'); st.sent = Date.now(); hx.saveRef(); hx.draw(); if (a === 'go') window.open('https://chatgpt.com/', '_blank', 'noopener'); return true; }
    if (a === 'note') { hx.copy(note(st), 'Note copied. Paste it in the same chat.'); return true; }
    if (a === 'back') { hx.fromClip().then(function (L) { return bring(L[0], st, hx); }, function (x3) { hx.toast(x3.message, true); }); return true; } if (a === 'up') { hx.files().then(function (F) { if (F[0]) bring(F[0], st, hx); }); return true; } return false;
  }
  function input(t, A, st, hx) {
    var k = t.getAttribute && t.getAttribute('data-rfi'); if (!k) return false; fix(st); st[k] = k === 'keep' ? t.checked : t.value; clearTimeout(st.tm); st.tm = setTimeout(hx.saveRef, 500); var p = D.querySelector('.px .rf-p'); if (p) p.value = prompt(A, st); return true;
  }
  function paste(files, A, st, hx) { fix(st); if (!st.L.length || !st.sent) return add(files, A, st, hx); return bring(files[0], st, hx); }          // before the prompt went out a pasted picture is a reference, after it the new picture
  function drop(ev, A, st, hx) {
    var z = ev.target.closest && ev.target.closest('[data-rfdrop]'); if (!z) return false; ev.preventDefault(); [].forEach.call(D.querySelectorAll('.rf-over'), function (x) { x.classList.remove('rf-over'); }); if (ev.type === 'dragover') z.classList.add('rf-over'); if (ev.type !== 'drop') return true; var F = ev.dataTransfer.files; if (!F || !F.length) { hx.toast('Save the picture first, then drop the file.', true); return true; }
    if (z.getAttribute('data-rfdrop') === 'new') bring(F[0], st, hx); else add(F, A, st, hx); return true;
  }
  window.NMX_REF = { html: html, click: click, input: input, paste: paste, drop: drop, prompt: prompt, note: note, measure: measure };
  var css = D.createElement('style'); css.textContent = '.rf-dz{display:grid;gap:10px;justify-items:start;padding:18px 20px;border-radius:20px;background:#f5f6fa;box-shadow:inset 0 0 0 1.5px #d6d9e6}.rf-dz.big{padding:44px 24px;justify-items:center;text-align:center}.rf-dz b{font-weight:550;font-size:15.5px}.rf-dz small,.rf-s small{color:#5d6274;font-size:13.2px}.rf-over{box-shadow:inset 0 0 0 2.5px #000f52!important;background:#eef0fb!important}' +
    '.rf-c{display:grid;grid-template-columns:150px minmax(0,1fr);gap:18px;align-items:start;border-radius:20px;background:#f5f6fa;padding:14px}.rf-c img{width:150px;max-height:190px;object-fit:contain;border-radius:12px;background:#e6e8f0;display:block}.rf-c b{font-weight:550}.rf-l{margin:2px 0 8px;color:#5d6274;font-size:13.6px}.rf-ch{display:flex;flex-wrap:wrap;gap:6px}.rf-ch button{border:0;border-radius:99px;background:#fff;color:#1f2330;font:inherit;font-size:13.4px;padding:8px 14px;cursor:pointer;box-shadow:inset 0 0 0 1px #d6d9e6}:root:is([data-crt],:not([data-crt])) .rf-ch button[aria-pressed=true]{background:#000f52;color:#fff;box-shadow:0 0 0 1px rgba(255,255,255,.25)}.rf-co{display:flex;gap:5px;margin:12px 0 2px}.rf-co i{width:26px;height:26px;border-radius:50%;box-shadow:inset 0 0 0 1px rgba(0,0,0,.12)}' +
    '.rf-s{list-style:none;counter-reset:s;margin:4px 0 0;padding:0;display:grid;gap:4px}.rf-s li{counter-increment:s;display:grid;grid-template-columns:30px minmax(0,1fr) auto;gap:10px 12px;align-items:center;padding:10px 0}.rf-s li::before{content:counter(s);width:30px;height:30px;border-radius:50%;background:#e6e9f7;color:#000f52;display:grid;place-items:center;font-weight:600;font-size:14px}.rf-s li>div:first-child b{display:block;font-weight:550}.rf-s .px-row{justify-content:flex-end}.rf-n{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px;align-items:end}' +
    '@media (max-width:640px){.rf-c{grid-template-columns:96px minmax(0,1fr);gap:14px}.rf-c img{width:96px}.rf-s li{grid-template-columns:30px minmax(0,1fr)}.rf-s .px-row{grid-column:2;justify-content:flex-start}.rf-n{grid-template-columns:1fr}.rf-ch button{min-height:40px}}';
  D.head.appendChild(css);
})();
