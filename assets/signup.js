/* v3 (14 Dec 2026): every view, sign-up and "Not now" also goes to the site's own visit log (window.nmxEvent), so the
   dashboard can show when each new visitor saw which prompt and what they did; NMX_SIGNUP.line/cast/signup serve news60.
   NMX Labs: newsletter sign-up units (site update v72, 11 Dec 2026). Loaded by nmx.js on every page except AMP.
   - Small NMX-branded cards that ask for an email in a few different, slightly cheeky ways, matched to what the reader
     is reading (Meta ads and growth, AI, branding and design, brand stories, lessons, news).
   - Where: inside a blog post (between sections, about half-way), after a lesson, on the Learn hub, under the news
     filters and after the homepage blog section. The existing "subscribe" boxes get a matching line too.
   - Same sign-up as the rest of the site: the Apps Script backend (Sheet, welcome email, one email when a new post
     goes live), with FormSubmit as the fallback. Nothing new is stored.
   - Never shown to someone who already subscribed in this browser; "Not now" hides the cards for 10 days.
   - Colour only as the site's one-family gradients (--g-orange, --g-green, --g-pink); no borders, no shadows.
   v2 (14 Dec 2026):
   - Sensible, not pushy: a card shows on at most every other page, at most twice a day, never to someone who arrived
     from our email, and after four cards seen without a sign-up it rests for five days. "Not now" rests it 14 days.
   - The line fits the page: its topic (search, AI, design, branding, quick commerce, creators, ads, news, lessons) is
     read from the headline, and when the headline names a brand (Google, Blinkit, Figma…) the line can name it too.
   - The cast: when pictures are in /assets/mascots/ (listed in cast.json by the build), a character peeks over one
     top corner of the card, waist up. No pictures, no character. */
(function () {
  'use strict';
  var doc = document, path = location.pathname;
  if (window.NMX_SIGNUP_LOADED) return; window.NMX_SIGNUP_LOADED = true;
  if (/\/amp\/?$|^\/(dashboard|unsubscribe|privacy-policy|terms|play|tools|404)/.test(path)) return;

  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function read(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function store(k, v) { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch (e) {} }
  function sread(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }
  function sstore(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ev(t, d) {                                        // v3: your own visit log too (the dashboard's prompt timeline)
    var go = function () { try { if (typeof window.nmxEvent === 'function') { window.nmxEvent(t, d); return true; } } catch (e) {} return false; };
    if (!go()) setTimeout(go, 2500);
  }
  function track(name, params, standard) {
    try { if (typeof fbq === 'function') { standard ? fbq('track', name, params) : fbq('trackCustom', name, params); } } catch (e) {}
    try { if (typeof gtag === 'function') gtag('event', name.replace(/([a-z])([A-Z])/g, '$1_$2').toLowerCase(), params); } catch (e) {}
  }

  if (/[?&]utm_medium=(email|newsletter)\b/i.test(location.search)) store('nmx-subscribed', '1');   // came from our email
  var SUBSCRIBED = read('nmx-subscribed') === '1';
  var snooze = +(read('nmx-sub-snooze') || 0), SNOOZED = snooze && Date.now() - snooze < (+(read('nmx-sub-snooze-days') || 14)) * 864e5;
  /* v2: how often. pv = this browser's page views; views = when a card was actually seen (last 10). */
  var PV = (+(read('nmx-pv') || 0)) + 1; store('nmx-pv', String(PV));
  var VIEWS = []; try { VIEWS = JSON.parse(read('nmx-sub-views') || '[]') || []; } catch (e) { VIEWS = []; }
  function rested() {
    var now = Date.now(), day = VIEWS.filter(function (t) { return now - t < 864e5; }).length;
    var week = VIEWS.filter(function (t) { return now - t < 7 * 864e5; }).length;
    if (day >= 2) return true;                                         // twice a day at most
    if (+(read('nmx-sub-last-pv') || -9) >= PV - 1) return true;       // never on two pages in a row
    if (week >= 4) { store('nmx-sub-snooze', String(now)); store('nmx-sub-snooze-days', '5'); return true; }   // seen a lot: rest
    return false;
  }
  var QUIET = SNOOZED || rested();

  /* ---------------------------------------------------------------- the lines */
  // h = the headline, s = the promise (always true: one email when a new post goes live), b = the button.
  var SUBS = ['One email when a new post goes live. Unsubscribe in one tap.', 'New posts in your inbox the day they go live. No spam.',
              'One email per new post. Leave whenever you like.', 'Only when there’s something new to read. One tap to leave.'];
  var BTNS = ['Count me in', 'Send me the next one', 'Sign me up', 'Subscribe'];
  var LINES = {
    any: ['Smarter than refreshing our homepage.', 'Be the one in the meeting who already read it.', 'Your inbox called. It wants better reading.',
          'We write it. Your chai gets company.', 'Get it before it becomes a LinkedIn hot take.', 'We don’t do spam. We barely do sleep.'],
    o: ['Your CPM won’t fix itself. Our next post might.', 'Fewer wasted rupees, one email at a time.', 'Ad accounts are moody. We send the weather report.',
        'Read this before you boost that post.'],
    p: ['AI tools change weekly. We test them so you don’t have to.', 'Before you pay for the next AI tool, read what we found.',
        'The AI news that matters, minus the hype.', 'Prompts, tools and what actually works, in your inbox.'],
    y: ['Good brands are built slowly. Our emails are quick.', 'Kerning opinions, delivered.', 'Brand advice that fits in a chai break.',
        'Design news without the 40-slide deck.'],
    story: ['The campaigns everyone’s talking about, explained first.', 'Steal like a strategist. Legally, of course.',
            'Every big launch has a playbook. We read it for you.'],
    lesson: ['Class is out. Your inbox is still open.', 'Liked this lesson? The next post comes to you.', 'Homework done. Here’s the easy part.'],
    news: ['Marketing news, minus the noise.', 'Today’s marketing news, without opening 14 tabs.', 'The news that matters to marketers. Nothing else.']
  };
  // v2: lines for what the page is about; {b} is the brand its headline names
  var TOPIC_LINES = {
    seo: ['Google moves the goalposts. We send the new map.', '{b} changed something again. Hear it from us before your traffic tells you.',
          'Rankings wobble. Our emails don’t.', 'Search is changing monthly. One email keeps you current.'],
    ai: ['{b} ships faster than anyone can read the changelog. We read it for you.', 'A new AI tool every Tuesday. We say which ones deserve a login.',
         'The AI news that matters, minus the hype.', 'Before you pay for the next AI tool, read what we found.'],
    design: ['{b} just changed your workflow. The next change lands in your inbox first.', 'Kerning opinions, delivered.',
             'Design news without the 40-slide deck.', 'Your next favourite tool is probably in our next email.'],
    brand: ['Rebrands come in threes. Get the next one explained, not just screenshotted.', 'We read the brand book so you don’t have to.',
            '{b} redrew itself. We explain what changed and why it matters.', 'Good brands are built slowly. Our emails are quick.'],
    qcom: ['{b} delivers in 10 minutes. Our next breakdown takes one email.', 'Quick commerce moves fast. Our inbox keeps up.',
           'Dark stores, price wars, IPO filings. Decoded, one email at a time.'],
    creator: ['{b} changed the rules again. We change your Monday plan.', 'The creator economy, explained before the reel goes viral.',
              'Algorithms change weekly. Our advice comes when it matters.'],
    ads: ['The ad everyone discusses on Monday, explained on Sunday.', 'Steal like a strategist. Legally, of course.',
          'Every big campaign has a playbook. We read it for you.', 'Your CPM won’t fix itself. Our next post might.'],
    xmas: ['Santa checks his list twice. You only need to check your inbox.', 'The only festive email that won’t sell you a sweater.',
           'New Year, same us: one email when there’s something worth reading.']
  };
  var BRANDS = ['Google', 'YouTube', 'Gemini', 'Meta', 'Instagram', 'WhatsApp', 'Facebook', 'Threads', 'LinkedIn', 'OpenAI', 'ChatGPT', 'Claude', 'Anthropic',
    'Adobe', 'Figma', 'Canva', 'Affinity', 'Blinkit', 'Zepto', 'Instamart', 'Swiggy', 'Zomato', 'Eternal', 'Flipkart', 'Amazon', 'Docker', 'Apple', 'Netflix',
    'Spotify', 'John Lewis', 'Maker’s Mark', 'Levi’s', 'Prada', 'Giffgaff', 'Xbox', 'PlayStation', 'Cadbury', 'Nvidia', 'Microsoft', 'Pinterest', 'TikTok'];
  var TOPIC_RX = [['qcom', /quick[- ]?commerce|blinkit|zepto|instamart|flipkart minutes|dark store|q-?com/i],
    ['seo', /\bseo\b|google search|search console|core update|spam update|ai overviews|ai mode|ranking|discover/i],
    ['ai', /\bai\b|chatgpt|gemini|claude|openai|agent|llm|prompt|copilot|firefly|genai/i],
    ['design', /figma|canva|adobe|affinity|font|typograph|design|illustrat|photoshop|ui\b|ux\b/i],
    ['brand', /rebrand|brand identity|identity|logo|branding|wordmark/i],
    ['creator', /youtube|instagram|reels?|creator|influencer|linkedin|threads|tiktok|shorts/i],
    ['ads', /\bads?\b|advert|campaign|commercial|tvc|christmas ad|festive|diwali|ipl|meta ads|cpm|roas/i]];
  function pageText() { var h = $('h1'); return ((h && h.textContent) || doc.title || '') + ' ' + meta('article:section') + ' ' + meta('article:tag'); }
  function brandIn(t) { for (var i = 0; i < BRANDS.length; i++) if (new RegExp('\\b' + BRANDS[i].replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b', 'i').test(t)) return BRANDS[i]; return ''; }
  function topicOf(t) { for (var i = 0; i < TOPIC_RX.length; i++) if (TOPIC_RX[i][1].test(t)) return TOPIC_RX[i][0]; return ''; }
  function xmas() { var d = new Date(), m = d.getMonth(), day = d.getDate(); return (m === 11 && day >= 14) || (m === 0 && day <= 5); }
  // article:section / course -> colour family (orange = marketing, green = AI, pink = design) and topic pool
  var SECTION = { 'Meta ads': ['o', 'o'], 'Growth playbook': ['o', 'o'], 'Brand stories': ['o', 'story'], 'Global': ['o', 'story'],
                  'AI design': ['p', 'p'], 'Adobe': ['p', 'p'], 'Branding': ['y', 'y'], 'Design news': ['y', 'y'] };
  var COURSE = { 'meta-ads-small-budgets': 'o', 'found-in-ai-answers': 'p', 'brand-identity-weekend': 'y', 'creator-school': 'o' };

  function pick(arr, key) {                                   // a different line from last time on this tab
    var last = sread('nxs-' + key), i = Math.floor(Math.random() * arr.length);
    if (arr.length > 1 && String(i) === last) i = (i + 1) % arr.length;
    sstore('nxs-' + key, String(i)); return { i: i, t: arr[i] };
  }
  function lineFor(pool) {
    var t = pageText(), b = brandIn(t), tp = topicOf(t), r = Math.random(), mix, key;
    if (xmas() && r < 0.2) { mix = TOPIC_LINES.xmas; key = 'xmas'; }                               // a festive line now and then
    else if (tp && TOPIC_LINES[tp] && (pool === 'any' || pool === 'story' || pool === 'news' || r < 0.75)) {   // the page's own subject first
      mix = TOPIC_LINES[tp].filter(function (x) { return b || x.indexOf('{b}') < 0; }); key = tp;
    } else { var own = LINES[pool] || []; mix = own.length && r < 0.85 ? own : LINES.any; key = mix === LINES.any ? 'any' : pool; }
    var h = pick(mix, key);
    return { h: h.t.replace('{b}', b), id: key + h.i + (b && h.t.indexOf('{b}') > -1 ? '-' + b.toLowerCase().replace(/\W+/g, '') : ''), s: pick(SUBS, 's').t, b: pick(BTNS, 'b').t };
  }

  /* ---------------------------------------------------------------- styles */
  var CSS = '.nxs{position:relative;border-radius:18px;padding:20px 22px 18px;margin:30px 0;background:var(--g-plain,#f4f3f1);color:#000F52;font-family:Inter,system-ui,sans-serif;line-height:1.45;overflow:hidden}' +
    '.nxs--o{background:var(--g-orange,#fde3cc)}.nxs--p{background:var(--g-green,#dcefdc)}.nxs--y{background:var(--g-pink,#fcecec)}' +
    '.nxs-top{display:flex;align-items:center;gap:10px;margin:0 0 10px;font-size:12px;letter-spacing:.02em}' +
    '.nxs-mark{font-family:Liliana,Inter,sans-serif;font-size:17px;font-weight:500;color:#000F52;letter-spacing:0}' +
    '.nxs-tag{font-weight:500;color:rgba(0,15,82,.62);padding:2px 9px;border-radius:99px;background:rgba(255,255,255,.55)}' +
    '.nxs-x{margin-left:auto;border:0;background:transparent;color:rgba(0,15,82,.55);font:500 12px Inter,system-ui,sans-serif;cursor:pointer;padding:4px 2px}' +
    '.nxs-x:hover{color:#000F52;text-decoration:underline}' +
    '.nxs-h{font-family:Liliana,Inter,sans-serif;font-weight:500;font-size:clamp(21px,2.6vw,27px);line-height:1.15;margin:0 0 6px;color:#000F52;max-width:30ch}' +
    '.nxs-s{margin:0 0 14px;font-size:14px;color:rgba(0,15,82,.72);max-width:52ch}' +
    '.nxs-f{display:flex;gap:8px;flex-wrap:wrap;margin:0}' +
    '.nxs-f input[type=email]{flex:1 1 220px;min-width:0;border:0;outline:0;border-radius:12px;padding:12px 14px;font:400 15px Inter,system-ui,sans-serif;background:rgba(255,255,255,.82);color:#14141a}' +
    '.nxs-f input[type=email]:focus{background:#fff;box-shadow:0 0 0 2px rgba(0,15,82,.35)}' +
    '.nxs-f button{border:0;border-radius:12px;padding:12px 18px;font:500 15px Inter,system-ui,sans-serif;background:#000F52;color:#fff;cursor:pointer;white-space:nowrap}' +
    '.nxs-f button:hover{background:#0b1d6e}.nxs-f button[disabled]{opacity:.6;cursor:default}' +
    '.nxs-n{margin:8px 0 0;font-size:13px;color:rgba(0,15,82,.75);min-height:1px}.nxs-n:empty{display:none}.nxs-n a{color:#000F52}' +
    '.nxs-fine{margin:8px 0 0;font-size:12px;color:rgba(0,15,82,.55)}.nxs-fine a,.nxs-n a{color:inherit;text-decoration-color:currentColor}' +
    '.nxs--slim{padding:14px 18px;margin:0 0 18px}.nxs--slim .nxs-top{display:none}' +
    '.nxs--slim .nxs-row{display:flex;align-items:center;gap:16px;flex-wrap:wrap}.nxs--slim .nxs-h{font-size:20px;margin:0;flex:1 1 260px}' +
    '.nxs--slim .nxs-s{display:none}.nxs--slim .nxs-f{flex:1 1 320px}' +
    '.nxs.done .nxs-f,.nxs.done .nxs-s,.nxs.done .nxs-fine{display:none}' +
    '.nxs .sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}' +
    '.nxs .hp{position:absolute;left:-9999px}' +
    '[data-theme="dark"] .nxs{--g-orange:radial-gradient(33% 40% at 43% 51%,rgba(235,132,70,.38),rgba(235,132,70,0)),radial-gradient(29% 35% at 35% 60%,rgba(222,182,80,.24),rgba(222,182,80,0)),radial-gradient(45% 128% at 46% -28%,rgba(200,118,108,.2),rgba(200,118,108,0)),linear-gradient(90deg,#27211a,#2a2119 40%,#251e1c 70%,#1f1d1c);--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-green:radial-gradient(51% 56% at 51% 61%,rgba(96,160,98,.34),rgba(96,160,98,0)),radial-gradient(41% 95% at 96% 0%,rgba(176,180,96,.2),rgba(176,180,96,0)),linear-gradient(180deg,#1d221f,#1b241d 50%,#1e231e);--g-orange:radial-gradient(33% 40% at 43% 51%,rgba(235,132,70,.38),rgba(235,132,70,0)),radial-gradient(29% 35% at 35% 60%,rgba(222,182,80,.24),rgba(222,182,80,0)),radial-gradient(45% 128% at 46% -28%,rgba(200,118,108,.2),rgba(200,118,108,0)),linear-gradient(90deg,#27211a,#2a2119 40%,#251e1c 70%,#1f1d1c);--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a}' +
    '[data-theme="dark"] .nxs{color:#e9ecff}[data-theme="dark"] .nxs-mark,[data-theme="dark"] .nxs-h{color:#eef0ff}' +
    '[data-theme="dark"] .nxs-tag{background:rgba(255,255,255,.08);color:rgba(238,240,255,.7)}[data-theme="dark"] .nxs-s,[data-theme="dark"] .nxs-n,[data-theme="dark"] .nxs-fine,[data-theme="dark"] .nxs-x{color:rgba(238,240,255,.7)}' +
    '[data-theme="dark"] .nxs-n a{color:#eef0ff}[data-theme="dark"] .nxs-f input[type=email]{background:rgba(255,255,255,.1);color:#f2f2f5}' +
    '[data-theme="dark"] .nxs-f button{background:#e9ecff;color:#000F52}' +
    '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .nxs{--g-orange:radial-gradient(33% 40% at 43% 51%,rgba(235,132,70,.38),rgba(235,132,70,0)),radial-gradient(29% 35% at 35% 60%,rgba(222,182,80,.24),rgba(222,182,80,0)),radial-gradient(45% 128% at 46% -28%,rgba(200,118,108,.2),rgba(200,118,108,0)),linear-gradient(90deg,#27211a,#2a2119 40%,#251e1c 70%,#1f1d1c);--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-green:radial-gradient(51% 56% at 51% 61%,rgba(96,160,98,.34),rgba(96,160,98,0)),radial-gradient(41% 95% at 96% 0%,rgba(176,180,96,.2),rgba(176,180,96,0)),linear-gradient(180deg,#1d221f,#1b241d 50%,#1e231e);--g-orange:radial-gradient(33% 40% at 43% 51%,rgba(235,132,70,.38),rgba(235,132,70,0)),radial-gradient(29% 35% at 35% 60%,rgba(222,182,80,.24),rgba(222,182,80,0)),radial-gradient(45% 128% at 46% -28%,rgba(200,118,108,.2),rgba(200,118,108,0)),linear-gradient(90deg,#27211a,#2a2119 40%,#251e1c 70%,#1f1d1c);--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-pink:radial-gradient(45% 70% at 65% 19%,rgba(204,112,124,.2),rgba(204,112,124,0)),linear-gradient(175deg,#211d1f,#251d20 45%,#201d1d);--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a;--g-plain:radial-gradient(60% 120% at 100% 0%,rgba(235,132,70,.14),rgba(235,132,70,0)),#1d1c1a}:root:not([data-theme="light"]) .nxs-tag{background:rgba(255,255,255,.08);color:rgba(238,240,255,.7)}:root:not([data-theme="light"]) .nxs-x,:root:not([data-theme="light"]) .nxs-n,:root:not([data-theme="light"]) .nxs-n a{color:rgba(238,240,255,.75)}:root:not([data-theme="light"]) .nxs-h,:root:not([data-theme="light"]) .nxs-mark{color:#eef0ff}:root:not([data-theme="light"]) .nxs{color:#e9ecff}' +
    ':root:not([data-theme="light"]) .nxs-s,:root:not([data-theme="light"]) .nxs-fine{color:rgba(238,240,255,.7)}:root:not([data-theme="light"]) .nxs-f input[type=email]{background:rgba(255,255,255,.1);color:#f2f2f5}' +
    ':root:not([data-theme="light"]) .nxs-f button{background:#e9ecff;color:#000F52}}' +
    '@media (max-width:560px){.nxs{padding:18px 16px 16px;border-radius:16px}.nxs-f button{flex:1 1 100%}}' +
    /* v2: the cast, peeking over a top corner, waist up; the card's top edge hides the cut */
    '.nxs-wrap{position:relative;margin:30px 0;padding-top:108px}.nxs-wrap>.nxs{margin:0;z-index:1}' +
    '.nxs-pk{position:absolute;top:2px;height:118px;width:auto;z-index:0;pointer-events:none;transform-origin:50% 100%;animation:nxs-up .7s cubic-bezier(.2,.9,.3,1.2) both}' +
    '.nxs-pk--r{right:22px}.nxs-pk--l{left:22px}' +
    '@keyframes nxs-up{from{transform:translateY(40px);opacity:0}to{transform:none;opacity:1}}' +
    '.nxs-wrap--slim{padding-top:78px;margin:0 0 18px}.nxs-wrap--slim .nxs-pk{height:86px}' +
    '@media (max-width:560px){.nxs-wrap{padding-top:86px}.nxs-pk{height:94px}.nxs-pk--r{right:14px}.nxs-pk--l{left:14px}}' +
    '@media (prefers-reduced-motion:reduce){.nxs-pk{animation:none}}';
  function addCss() { if ($('#nxs-css')) return; var st = doc.createElement('style'); st.id = 'nxs-css'; st.textContent = CSS; doc.head.appendChild(st); }

  /* ---------------------------------------------------------------- the card */
  var N = 0;
  function card(tone, pool, where, slim) {
    var L = lineFor(pool), id = 'nxsE' + (++N), el = doc.createElement('aside');
    el.className = 'nxs nxs--' + tone + (slim ? ' nxs--slim' : '');
    el.setAttribute('aria-label', 'Get new NMX Labs posts by email');
    el.setAttribute('data-nxs', where); el.setAttribute('data-nxs-line', L.id);
    var form = '<form class="nxs-f" novalidate><label class="sr-only" for="' + id + '">Email address</label>' +
      '<input id="' + id + '" name="email" type="email" inputmode="email" autocomplete="email" placeholder="you@company.com" required>' +
      '<input class="hp" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">' +
      '<button type="submit">' + esc(L.b) + '</button></form>';
    el.innerHTML = slim
      ? '<div class="nxs-row"><p class="nxs-h">' + esc(L.h) + '</p>' + form + '</div><p class="nxs-n" role="status" aria-live="polite"></p>'
      : '<div class="nxs-top"><span class="nxs-mark">nmx labs</span><span class="nxs-tag">Newsletter</span><button type="button" class="nxs-x" data-nxs-x>Not now</button></div>' +
        '<p class="nxs-h">' + esc(L.h) + '</p><p class="nxs-s">' + esc(L.s) + '</p>' + form +
        '<p class="nxs-n" role="status" aria-live="polite"></p><p class="nxs-fine">We use your email only to send new posts. <a href="/privacy-policy/">Privacy policy</a></p>';
    return el;
  }
  var CAST = null;
  function loadCast() {                                        // v2: the characters the build found in /assets/mascots/
    try { var c = JSON.parse(sread('nxs-cast') || 'null'); if (c) return Promise.resolve(c); } catch (e) {}
    if (!window.fetch) return Promise.resolve([]);
    return fetch('/assets/mascots/cast.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : { cast: [] }; })
      .then(function (j) { var c = (j && j.cast) || []; sstore('nxs-cast', JSON.stringify(c)); return c; }).catch(function () { return []; });
  }
  function apart(c) {                                          // v164: a brand's box on the same page has one of them already
    var u = $$('.prd .prd-k').map(function (i) { return i.getAttribute('src'); }), r = c.filter(function (x) { return u.indexOf(x) < 0; }); return r.length ? r : c;
  }
  function inSeason(c) {                                       // "-xmas" pictures only from 14 Dec to 5 Jan, and preferred then
    var x = c.filter(function (u) { return /-xmas\./i.test(u); }), rest = c.filter(function (u) { return !/-xmas\./i.test(u); });
    return xmas() && x.length ? x.concat(Math.random() < 0.3 ? rest : []) : rest;
  }
  function withCast(el) {
    if (!CAST || !CAST.length || el.parentNode && el.parentNode.classList.contains('nxs-wrap')) return;
    var last = read('nxs-cast-last'), i = Math.floor(Math.random() * CAST.length);
    if (CAST.length > 1 && CAST[i] === last) i = (i + 1) % CAST.length;
    store('nxs-cast-last', CAST[i]);
    var wrap = doc.createElement('div'); wrap.className = 'nxs-wrap' + (el.classList.contains('nxs--slim') ? ' nxs-wrap--slim' : '');
    if (el.style.maxWidth) { wrap.style.maxWidth = el.style.maxWidth; wrap.style.marginLeft = el.style.marginLeft || 'auto'; wrap.style.marginRight = el.style.marginRight || 'auto'; el.style.margin = '0'; el.style.maxWidth = ''; }
    var img = doc.createElement('img'); img.className = 'nxs-pk nxs-pk--' + (Math.random() < 0.5 ? 'l' : 'r'); img.alt = ''; img.setAttribute('aria-hidden', 'true');
    img.decoding = 'async'; img.loading = 'lazy'; img.src = CAST[i];
    img.onerror = function () { if (wrap.parentNode) { wrap.parentNode.insertBefore(el, wrap); wrap.parentNode.removeChild(wrap); } };
    el.parentNode.insertBefore(wrap, el); wrap.appendChild(img); wrap.appendChild(el);
  }
  function seen(el) {                                          // count a view once, when half of it is on screen
    if (!('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting && !doc.documentElement.classList.contains('nr-on')) { io.disconnect();   // v3: not while the news60 reader covers it
        VIEWS.push(Date.now()); VIEWS = VIEWS.slice(-10); store('nmx-sub-views', JSON.stringify(VIEWS)); store('nmx-sub-last-pv', String(PV));   // v2: for the limits
        track('SignupCardView', { where: el.getAttribute('data-nxs'), line: el.getAttribute('data-nxs-line'), page_path: path });
        ev('signup_shown', el.getAttribute('data-nxs') + '|' + el.getAttribute('data-nxs-line') + '|pv' + PV); } });   // v3
    }, { threshold: 0.5 });
    io.observe(el);
  }

  /* ---------------------------------------------------------------- sign up (same routes as nmx.js) */
  function cfg() { return window.NMX_CFG || {}; }
  function backendReady() { return typeof window.NMX_backendReady === 'function' ? window.NMX_backendReady() : /\/exec$/.test(String(cfg().BACKEND_URL || '')); }
  function viaBackend(email) {
    return fetch(cfg().BACKEND_URL, { method: 'POST', body: new URLSearchParams({ action: 'subscribe', email: email, source: path, v: cfg().BACKEND_VERSION || '' }) })
      .then(function (r) { return r.json(); }).then(function (d) { if (!d || !d.ok) throw new Error((d && d.error) || 'backend'); return d; });
  }
  function viaInbox(email) {
    var to = cfg().FALLBACK_INBOX; if (!to) return Promise.reject(new Error('no inbox'));
    return fetch('https://formsubmit.co/ajax/' + encodeURIComponent(to), {
      method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify({ email: email, page: location.href, _subject: 'New NMX Labs blog subscriber', _template: 'table' })
    }).then(function (r) { return r.json(); }).then(function (d) { if (!d || String(d.success) !== 'true') throw new Error('inbox'); return { ok: true, already: false }; });
  }
  function thanks(already) {
    $$('.nxs').forEach(function (u) {
      u.classList.add('done');
      var n = $('.nxs-n', u); if (n) n.innerHTML = esc(already ? 'You’re already on the list. Nice.' : 'You’re in. Watch your inbox for a welcome note.') +
        ' <a href="/unsubscribe/">Unsubscribe</a>';
    });
    $$('.subscribe').forEach(function (b) {                     // the site's own boxes on this page
      b.classList.add('done'); var n = $('.sub-note', b); if (n) n.textContent = 'You’re subscribed. New posts land in your inbox.';
    });
  }
  doc.addEventListener('submit', function (e) {
    var f = e.target; if (!f.classList || !f.classList.contains('nxs-f')) return;
    e.preventDefault();
    var unit = f.closest('.nxs'), note = $('.nxs-n', unit), btn = $('button', f), email = (f.email.value || '').trim();
    if (f._honey && f._honey.value) return;
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { note.textContent = 'That email looks off. Try name@example.com.'; f.email.focus(); return; }
    btn.disabled = true; note.textContent = 'Signing you up…';
    var run = backendReady() ? viaBackend(email).catch(function () { return viaInbox(email); }) : viaInbox(email);
    run.then(function (d) {
        store('nmx-subscribed', '1'); store('nmx-sub-email', email); thanks(d && d.already);
        var p = { source: path, where: unit.getAttribute('data-nxs'), line: unit.getAttribute('data-nxs-line'), returning: !!(d && d.already) };
        track('Lead', { content_name: 'Blog newsletter', content_category: 'subscribe' }, true);
        track('BlogSubscribe', p); track('SignupCardSubscribe', p);
        ev('email_subscribe', (d && d.already ? 'already' : 'card') + '|' + p.where);   // v3
      })
      .catch(function () { note.textContent = 'That didn’t go through. Try again in a minute.'; })
      .then(function () { btn.disabled = false; });
  });
  doc.addEventListener('click', function (e) {
    var x = e.target.closest && e.target.closest('[data-nxs-x]'); if (!x) return;
    store('nmx-sub-snooze', String(Date.now())); store('nmx-sub-snooze-days', '14');
    var u = x.closest('.nxs'); track('SignupCardDismiss', { where: u.getAttribute('data-nxs'), line: u.getAttribute('data-nxs-line') });
    ev('signup_dismiss', u.getAttribute('data-nxs'));   // v3
    $$('.nxs-wrap').forEach(function (k) { if (k.parentNode) k.parentNode.removeChild(k); });
    $$('.nxs').forEach(function (k) { if (k.parentNode) k.parentNode.removeChild(k); });
  });

  /* ---------------------------------------------------------------- the site's own boxes: a matching line */
  function retitle(tone, pool) {
    $$('.subscribe').forEach(function (b) {
      if (b.classList.contains('done') || b.getAttribute('data-nxs-ok')) return;
      var h = $('h2', b), p = h && h.nextElementSibling; if (!h) return;
      var L = lineFor(pool); h.textContent = L.h; if (p && p.tagName === 'P') p.textContent = L.s;
      b.setAttribute('data-nxs-ok', '1');
    });
  }

  /* ---------------------------------------------------------------- where the cards go */
  function meta(p) { var m = $('meta[property="' + p + '"]'); return m ? m.getAttribute('content') || '' : ''; }
  function inPost() {
    var prose = $('#article .prose') || $('article .prose'); if (!prose) return null;
    var lesson = $('#article[data-lesson]');
    if (lesson) {
      var c = '', a = $('#article') || doc;                     // the course this lesson belongs to: its link inside the lesson
      Object.keys(COURSE).forEach(function (k) { if (!c && a.querySelector('a[href="/learn/' + k + '/"]')) c = k; });
      return { kind: 'lesson', tone: COURSE[c] || 'o', pool: 'lesson', prose: prose };
    }
    var sec = SECTION[meta('article:section')] || ['o', 'any'];
    return { kind: 'post', tone: sec[0], pool: sec[1], prose: prose };
  }
  function midPoint(prose) {                                    // a section break near the middle, never in the first 3 blocks
    var kids = Array.prototype.slice.call(prose.children).filter(function (k) { return !/^(SCRIPT|STYLE)$/.test(k.tagName); });
    if (kids.length < 7) return null;
    var mid = kids.length / 2, best = null, bd = 1e9;
    var by = function (i) { return [i - 1, i, i + 1].some(function (j) { return kids[j] && /(^| )prd(-n)?( |$)/.test(kids[j].className); }); };   // v164: not beside a brand's box; v168: nor beside the line under it
    kids.forEach(function (k, i) { if (i >= 3 && i <= kids.length - 3 && k.tagName === 'H2' && !by(i)) { var d = Math.abs(i - mid); if (d < bd) { bd = d; best = k; } } });
    if (best) return best;
    var p = kids[Math.round(mid)]; return p && p.tagName === 'P' && !by(Math.round(mid)) ? p.nextElementSibling : null;
  }
  function place() {
    if (SUBSCRIBED) return;
    var ctx = inPost(), units = [];
    if (ctx && ctx.kind === 'post') {
      retitle(ctx.tone, ctx.pool);
      if (!QUIET) { var at = midPoint(ctx.prose); if (at) { var u = card(ctx.tone, ctx.pool, 'post-middle'); ctx.prose.insertBefore(u, at); units.push(u); } }
    } else if (ctx && ctx.kind === 'lesson') {
      if (!QUIET) { var u2 = card(ctx.tone, 'lesson', 'lesson-end'); var pw = ctx.prose.getBoundingClientRect().width;
        if (pw > 300) { u2.style.maxWidth = Math.round(pw) + 'px'; u2.style.marginLeft = 'auto'; u2.style.marginRight = 'auto'; }   // same width as the lesson text
        ctx.prose.parentNode.insertBefore(u2, ctx.prose.nextSibling); units.push(u2); }
    } else if (/^\/learn\/?$/.test(path)) {
      var course = $('section.course'); if (course && !QUIET) { var u3 = card('p', 'lesson', 'learn-hub'); course.parentNode.insertBefore(u3, course.nextSibling); units.push(u3); }
    } else if (/^\/news\/?$/.test(path)) {
      var chips = $('.nb-chips'); if (chips && !QUIET) { var u4 = card('o', 'news', 'news-top', true); chips.parentNode.insertBefore(u4, chips.nextSibling); units.push(u4); }
    } else if (path === '/' || path === '/index.html') {
      var blog = $('#blog'); if (blog && !QUIET) { var u5 = card('y', 'any', 'home-blog'); u5.style.maxWidth = '760px'; u5.style.margin = '28px auto'; blog.parentNode.insertBefore(u5, blog.nextSibling); units.push(u5); }
    } else if (/^\/blog\//.test(path)) {
      retitle(/meta-ads|growth/.test(path) ? 'o' : /ai-design|adobe/.test(path) ? 'p' : /branding|design-news/.test(path) ? 'y' : 'o',
              /meta-ads|growth/.test(path) ? 'o' : /ai-design|adobe/.test(path) ? 'p' : /branding|design-news/.test(path) ? 'y' : /brand-stories|global/.test(path) ? 'story' : 'any');
    }
    if (units.length) {
      addCss(); units.forEach(seen);
      loadCast().then(function (c) { CAST = apart(inSeason(c)); units.forEach(withCast); });   // v2: the character, once the list is read
    }
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', place); else place();
  window.NMX_SIGNUP = { lines: LINES, place: place,
    // v3: for the news60 reader's full-page card: a line that fits the page, the cast, and the same sign-up and logging
    line: function (pool) { return lineFor(pool || 'news'); }, cast: function () { return loadCast().then(inSeason); },
    subscribed: function () { return read('nmx-subscribed') === '1'; }, ev: ev, track: track,
    signup: function (email, where) {
      var run = backendReady() ? viaBackend(email).catch(function () { return viaInbox(email); }) : viaInbox(email);
      return run.then(function (d) { store('nmx-subscribed', '1'); store('nmx-sub-email', email); SUBSCRIBED = true;
        var p = { source: path, where: where, line: '', returning: !!(d && d.already) };
        track('Lead', { content_name: 'Blog newsletter', content_category: 'subscribe' }, true); track('BlogSubscribe', p); track('SignupCardSubscribe', p);
        ev('email_subscribe', (d && d.already ? 'already' : 'card') + '|' + where); return d; });
    } };
})();
