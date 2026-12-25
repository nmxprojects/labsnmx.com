/* NMX Labs blog bento (v18, 28 Nov 2026; v19, 29 Nov: home page section left as built, story viewer loaded;
   v20, 29 Nov: "New" only on the newest post, and on any other post for 48 hours after it went live). Loaded by /assets/engage.js on the home page, /blog/ and every post.
   - /blog/: a "Latest" bento of the newest posts comes first, then "Most read", then picks and the full archive.
   - Home page: the "From the blog" section becomes a bento grid (big cover, tall card, wide card, the count of posts).
   - Web Stories (v18.1): a row of story cards on the blog page and the home page, and "Watch this as a Web Story" on a post
     that has one. Reads /web-stories/stories.json (written by Content Stories Creator); nothing shows until the first story exists.
   - Every card has a curiosity line: the post's Hook from Content Blog Creator (blog/extras.json), else its summary's
     first sentence. Posts get their tags at the end, and /blog/#tag=… shows the posts with that tag.
   Reads /blog/posts.json (written by the site build) and /blog/extras.json (written by Content Blog Creator v11).
   Everything here is added on top of the page: if a file can't be read, the page stays exactly as it was. */
(function () {
  'use strict';
  if (window.NMX_BENTO_LOADED) return; window.NMX_BENTO_LOADED = true;
  var doc = document, path = location.pathname, qs = new URLSearchParams(location.search);
  var REDUCED = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var HOME = path === '/' || path === '/index.html', BLOG = path === '/blog/' || path === '/blog/index.html';
  var POST = /^\/blog\/[a-z0-9-]+\/$/.test(path) && !/^\/blog\/(category|author)\//.test(path);
  if (!HOME && !BLOG && !POST) return;

  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function track(n, p) { try { if (window.nmxEvent) window.nmxEvent(n, p || ''); } catch (e) {} }
  function getJSON(u) { return fetch(u, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  function slugOf(href) { var m = /\/blog\/([a-z0-9-]+)\/?(?:[?#].*)?$/.exec(href || ''); return m && m[1] !== 'category' && m[1] !== 'author' ? m[1] : ''; }
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function shortDate(d) { var p = String(d || '').split('-'); return p.length === 3 ? Number(p[2]) + ' ' + MONTHS[Number(p[1]) - 1] : ''; }
  function tagSlug(t) { return String(t || '').toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
  var TINT = { 'AI design': '#ece6ff', 'Adobe': '#ffe4df', 'Meta ads': '#e3ecff', 'Branding': '#fff0c7', 'Brand stories': '#ffe2ec',
    'Growth playbook': '#e2f2e6', 'Design news': '#ffe7da', 'Global': '#e4eef2' };
  function tint(c) { return TINT[c] || '#efe9dd'; }

  // v19: Web Stories open over the page in a phone-sized player with a close button (assets/story-viewer.js).
  if (!$('script[src^="/assets/story-viewer.js"]')) { var sv = doc.createElement('script'); sv.src = '/assets/story-viewer.js?v=19'; sv.defer = true; doc.head.appendChild(sv); }
  if (!$('link[href^="/assets/blog-bento.css"]')) { var css = doc.createElement('link'); css.rel = 'stylesheet'; css.href = '/assets/blog-bento.css?v=18.1'; doc.head.appendChild(css); }

  var EXTRAS = {};
  // The curiosity line: the Hook written for the post, else the first sentence of its summary.
  function hookOf(p) {
    var x = EXTRAS[p.slug] || {};
    if (x.hook) return x.hook;
    if (p.hook) return p.hook;
    var d = String(p.dek || '').replace(/\s+/g, ' ').trim(), m = /^(.{24,180}?[.!?])(\s|$)/.exec(d);
    var s = m ? m[1] : d;
    if (s.length > 150) s = s.slice(0, 148).replace(/\s+\S*$/, '') + '…';
    return s;
  }
  function tagsOf(slug, p) { var x = EXTRAS[slug] || {}; return (x.tags && x.tags.length ? x.tags : (p && p.tags) || []).slice(0, 8); }
  function img(p, big) { return big ? (p.image || p.thumb || '') : (p.thumb_small || p.thumb || p.image || ''); }
  function fallbackImg(p) { return (p.image || p.thumb || '').replace(/-640\.(webp|png)$/, '.jpg'); }
  function meta(p) { return [shortDate(p.date), p.read_min ? p.read_min + ' min read' : ''].filter(Boolean).join(' · '); }
  function picture(p, big, cls) {
    var src = img(p, big); if (!src) return '<span class="' + cls + ' bb-noimg" aria-hidden="true"></span>';
    return '<span class="' + cls + '"><img src="' + esc(src) + '" alt="" loading="' + (big ? 'eager' : 'lazy') + '" decoding="async" data-fb="' + esc(fallbackImg(p)) + '"></span>';
  }
  doc.addEventListener('error', function (e) {
    var t = e.target; if (!t || t.tagName !== 'IMG' || !t.hasAttribute('data-fb')) return;
    var fb = t.getAttribute('data-fb'); t.removeAttribute('data-fb'); if (fb && fb !== t.getAttribute('src')) t.src = fb; else t.parentNode.classList.add('bb-noimg');
  }, true);

  // One gentle reveal per section, when it scrolls into view.
  function reveal(root) {
    if (REDUCED || !window.IntersectionObserver) return;
    root.classList.add('bb-pre');
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { root.classList.add('bb-in'); io.disconnect(); } }); }, { threshold: 0, rootMargin: '0px 0px -8% 0px' });
    io.observe(root);
  }

  // A post card. kind: lead (cover with the title over it), tall, wide, pic (picture only), text (no picture), card.
  function card(p, kind, i) {
    var href = p.url ? p.url.replace(/^https?:\/\/(www\.)?labsnmx\.com/, '') : '/blog/' + p.slug + '/';
    var cat = p.category || p.category_label || '', h = hookOf(p), isNew = isNewPost(p);
    var badge = isNew ? '<span class="bb-badge">New</span>' : p.popular || p.most_read ? '<span class="bb-badge bb-badge--pop">Most read</span>' : '';
    var body = '<span class="bb-body"><span class="bb-top"><span class="bb-cat">' + esc(cat) + '</span>' + badge + '</span>' +
      '<span class="bb-title">' + esc(p.title) + '</span>' + (h ? '<span class="bb-hook">' + esc(h) + '</span>' : '') +
      '<span class="bb-meta">' + esc(meta(p)) + (p.author ? ' · ' + esc(p.author) : '') + '</span></span>';
    var pic = kind === 'text' ? '' : picture(p, kind === 'lead' || kind === 'tall', 'bb-img');
    return '<li class="bb-t bb-t--' + kind + '" style="--tint:' + tint(cat) + ';--i:' + (i || 0) + '"><a href="' + esc(href) + '" data-bb="' + esc(p.slug) + '">' + pic + body + '</a></li>';
  }
  // v20: the newest post always shows "New"; every other post for 48 hours after it went live (the same rule as the build).
  var LATEST = '';
  function wentLive(p) { var t = Date.parse(p.live_at || ''); if (t) return t; var hm = /^\d{2}:\d{2}$/.test(p.time || '') ? p.time : '00:00'; return Date.parse(p.date + 'T' + hm + ':00+05:30') || 0; }
  function isNewPost(p) { return !!p && (p.slug === LATEST || Date.now() - wentLive(p) < 48 * 36e5); }
  function bindClicks(root, where) {
    root.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[data-bb]'); if (a) track('bento_click', where + '|' + a.getAttribute('data-bb')); });
  }

  /* ---------------------------------------------------------------- Web Stories */
  var STORIES = null;
  function getStories() {
    if (STORIES) return STORIES;
    STORIES = getJSON('/web-stories/stories.json').then(function (j) { return ((j && j.stories) || []).filter(function (x) { return x && x.slug && x.title; }); }).catch(function () { return []; });
    return STORIES;
  }
  function storyRail(list, where) {
    var sec = doc.createElement('section'); sec.className = 'bb-stories'; sec.setAttribute('aria-labelledby', 'bbStoriesH-' + where);
    sec.innerHTML = '<div class="bb-sh"><h2 id="bbStoriesH-' + where + '">Web Stories</h2><a href="/web-stories/">See all</a></div><ul class="bb-srow">' +
      list.slice(0, 12).map(function (x) {
        return '<li><a href="' + esc(x.url) + '" data-bb="story:' + esc(x.slug) + '"><img src="' + esc(x.poster) + '" alt="" width="640" height="853" loading="lazy" decoding="async">' +
          '<span class="bb-sb">' + (x.video ? '<span class="bb-sv">Video</span>' : '') + '<span class="bb-st">' + esc(x.title) + '</span></span></a></li>';
      }).join('') + '</ul>';
    bindClicks(sec, where + '_stories');
    return sec;
  }
  function addRail(after, where) {
    getStories().then(function (list) { if (!list.length || !after || !after.parentNode || $('.bb-stories', after.parentNode)) return; after.parentNode.insertBefore(storyRail(list, where), after.nextSibling); });
  }

  /* ---------------------------------------------------------------- /blog/: newest first */
  function blogPage(posts) {
    var main = $('main') || doc.body;
    var hashTag = (/^#tag=([^&]+)/.exec(location.hash) || [])[1]; try { hashTag = hashTag && decodeURIComponent(hashTag); } catch (e) {}
    var tag = tagSlug(qs.get('tag') || hashTag || '');
    if (!blogPage._hc) { blogPage._hc = 1; window.addEventListener('hashchange', function () { if (/^#tag=/.test(location.hash) || !location.hash) location.reload(); }); }
    var archive = $('ul.post-list.bento', main) || $('ul.post-list', main);
    if (tag) { $$('[data-built]', main).forEach(function (x) { x.style.display = 'none'; }); return tagView(posts, tag, archive); }      // v133
    var list = posts.slice(0, 7);
    if (list.length < 3) return;
    var made = $('.bb--latest[data-built]', main), same = made && made.getAttribute('data-built') === list.map(function (p) { return p.slug; }).join(' ');      // v133: the build writes these cards into the page, so nothing jumps
    var sec = made || doc.createElement('section'); if (!made) sec.className = 'bb bb--latest'; sec.setAttribute('aria-labelledby', 'bbLatestH');
    var kinds = ['lead', 'card', 'card', 'card', 'card', 'card', 'wide'];
    if (!same) sec.innerHTML = '<div class="bb-head"><h2 id="bbLatestH">Latest</h2><p>The newest posts from the studio, newest first.</p></div>' +
      '<ul class="bb-grid bb-grid--latest">' + list.map(function (p, i) { return card(p, kinds[i] || 'card', i); }).join('') +
      '<li class="bb-t bb-t--more" style="--i:7"><a href="#bbArchive"><span class="bb-body"><span class="bb-n">' + posts.length + (posts.length >= 40 ? '+' : '') + '</span>' +
      '<span class="bb-title">Every post, searchable by topic</span><span class="bb-hook">Jump to the full archive below.</span></span></a></li></ul>';
    if (made) { tidyArchive(); bindClicks(sec, 'blog_latest'); var ms = $('.bb-stories[data-built]', main); if (ms) bindClicks(ms, 'blog_stories'); else addRail(sec, 'blog'); return; }
    // place it before the first listing on the page
    var anchors = ['.mr', '.pick', '.filters', 'ul.post-list', '.bento-h', '.feature'].map(function (s) { return $(s, main); }).filter(Boolean);
    anchors.sort(function (a, b) { return a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1; });
    var first = anchors[0]; if (!first || !first.parentNode) return;
    first.parentNode.insertBefore(sec, first);
    // most read comes second, then the picks
    var after = sec;
    ['.mr', '.pick'].forEach(function (s) { var el = $(s, main); if (el && el !== sec && el.parentNode) { after.parentNode.insertBefore(el, after.nextSibling); after = el; } });
    tidyArchive(); bindClicks(sec, 'blog_latest'); reveal(sec);
    addRail(sec, 'blog');
    // the archive: a heading, and the posts already shown above hidden until a filter is used
    function tidyArchive() {
      if (!archive) return;
      var prev = archive.previousElementSibling; if (prev && prev.classList.contains('filters') && made) prev = prev.previousElementSibling;      // v133: heading, filters, list
      var hasHead = prev && /^H[23]$/.test(prev.tagName) && prev.classList.contains('bento-h');
      var anchorEl = hasHead ? prev : archive;
      if (!$('#bbArchive')) { var mark = doc.createElement('span'); mark.id = 'bbArchive'; mark.className = 'bb-anchor'; anchorEl.parentNode.insertBefore(mark, anchorEl); }
      var filtersEl = $('.filters', main); if (filtersEl && filtersEl.compareDocumentPosition(archive) & Node.DOCUMENT_POSITION_FOLLOWING) { /* filters stay with the archive */ }
      if (!hasHead) { var h = doc.createElement('h2'); h.className = 'bento-h bb-archive-h'; h.textContent = 'All posts'; archive.parentNode.insertBefore(h, archive); }
      var shown = {}; list.forEach(function (p) { shown[p.slug] = 1; });
      var items = $$(':scope > li', archive);
      items.forEach(function (li) { var a = $('a[href]', li), s = a && slugOf(a.getAttribute('href')); if (s && shown[s]) li.classList.add('bb-dup'); addHook(li, s); });
      archive.classList.add('bb-archive');
      var unhide = function () { if (items.some(function (li) { return li.hidden; })) archive.classList.add('bb-filtering'); else archive.classList.remove('bb-filtering'); };
      if (window.MutationObserver) new MutationObserver(unhide).observe(archive, { subtree: true, attributes: true, attributeFilter: ['hidden'] });
    }
  }
  function addHook(li, slug) {
    if (!slug || $('.bt-hook', li)) return;
    var x = EXTRAS[slug]; if (!x || !x.hook) return;
    var t = $('.bt-title', li) || $('h3', li); if (!t) return;
    var s = doc.createElement('span'); s.className = 'bt-hook'; s.textContent = x.hook; t.parentNode.insertBefore(s, t.nextSibling);
  }
  function tagView(posts, tag, archive) {
    var bySlug = {}; posts.forEach(function (p) { bySlug[p.slug] = p; });
    var match = Object.keys(EXTRAS).filter(function (s) { return (EXTRAS[s].tags || []).some(function (t) { return tagSlug(t) === tag; }); });
    var label = ''; match.some(function (s) { return (EXTRAS[s].tags || []).some(function (t) { if (tagSlug(t) === tag) { label = t; return true; } return false; }); });
    label = label || tag.replace(/-/g, ' ');
    var sec = doc.createElement('section'); sec.className = 'bb bb--tag'; sec.setAttribute('aria-labelledby', 'bbTagH');
    var cards = match.map(function (s) { return bySlug[s]; }).filter(Boolean).sort(function (a, b) { return a.date < b.date ? 1 : -1; });
    sec.innerHTML = '<div class="bb-head"><h2 id="bbTagH">Tagged: ' + esc(label) + '</h2><p>' + (cards.length ? cards.length + (cards.length === 1 ? ' post' : ' posts') : 'No posts with this tag yet') +
      '. <a href="/blog/">See every post</a></p></div>' + (cards.length ? '<ul class="bb-grid bb-grid--tag">' + cards.map(function (p, i) { return card(p, 'card', i); }).join('') + '</ul>' : '');
    var main = $('main') || doc.body, first = $('.mr', main) || $('.filters', main) || archive || $('.subscribe', main);
    if (first && first.parentNode) first.parentNode.insertBefore(sec, first); else main.appendChild(sec);
    try { doc.title = 'Posts tagged ' + label + ' | NMX Labs blog'; } catch (e) {}
    var robots = $('meta[name="robots"]'); if (!robots) { robots = doc.createElement('meta'); robots.name = 'robots'; doc.head.appendChild(robots); } robots.content = 'noindex, follow';
    bindClicks(sec, 'blog_tag'); reveal(sec);
  }

  /* ---------------------------------------------------------------- home page: "From the blog" as a bento */
  function homePage(posts) {
    // v19: the home page's own section (built by scripts/build.py) already shows a headline and one curiosity line per post.
    // Here it only gets a fresher Hook from blog/extras.json when there is one, and the Web Stories row under it.
    var bo = $('section.bo');
    if (bo) {
      $$('.bo-c a[data-slug]', bo).forEach(function (a) { var x = EXTRAS[a.getAttribute('data-slug')], hk = $('.bo-hook', a); if (x && x.hook && hk) hk.textContent = x.hook; });
      bindClicks(bo, 'home_orbit'); var g = $('.bo-grid', bo); if (g) addRail(g, 'home');
      return;
    }
    var h = $$('h2, h1, h3').filter(function (x) { return /from the blog/i.test(x.textContent); })[0];
    var root = h ? (h.closest('section') || h.parentNode) : ($('section.hb') || null);
    if (!root || posts.length < 5) return;
    // the "Read all N posts" count, from the page's own button when it has one
    var allBtn = $$('a[href="/blog/"], a[href="https://labsnmx.com/blog/"]', root)[0], n = allBtn && (/(\d+)/.exec(allBtn.textContent) || [])[1];
    var total = Number(n) || posts.length;
    // hide the old cards and carousels: anything beside the heading (at any depth inside the section) that links to a post
    var firstHidden = null;
    for (var node = h || root.firstElementChild; node && node !== root; node = node.parentNode) {
      $$(':scope > *', node.parentNode).forEach(function (el) {
        if (el === node || el.classList.contains('bb') || /^(SCRIPT|STYLE)$/.test(el.tagName)) return;
        var orphan = !$('a[href]', el) && (/^(earlier|more|older|recent) posts$|^keep reading$/i.test(el.textContent.trim()) ||
          ($$('button', el).length && $$('button', el).every(function (b) { return /^[‹›<>←→]?$/.test(b.textContent.trim()) || /scroll|previous|next|back|forward/i.test(b.getAttribute('aria-label') || ''); })));
        if (orphan || $$('a[href]', el).some(function (a) { return slugOf(a.getAttribute('href')); })) {
          el.classList.add('bb-replaced'); el.setAttribute('aria-hidden', 'true');
          if (!firstHidden || (el.compareDocumentPosition(firstHidden) & Node.DOCUMENT_POSITION_FOLLOWING)) firstHidden = el;
        }
      });
    }
    var cats = {}; posts.forEach(function (p) { if (p.category) cats[p.category] = 1; });
    var nCat = Object.keys(cats).length;
    var p = posts.slice(0, 6);
    var grid = doc.createElement('ul'); grid.className = 'bb-grid bb-grid--home'; grid.setAttribute('aria-label', 'Latest blog posts');
    grid.innerHTML = card(p[0], 'lead', 0) + card(p[1], 'text', 1) + card(p[2], 'tall', 2) + card(p[3], 'pic', 3) + card(p[4], 'wide', 4) + (p[5] ? card(p[5], 'text', 5) : '') +
      '<li class="bb-t bb-t--count" style="--i:6"><a href="/blog/"><span class="bb-body"><span class="bb-n">' + total + '</span><span class="bb-title">posts, ' + nCat + ' topics</span>' +
      '<span class="bb-hook">Branding guides, Meta ad playbooks and design news for Indian brands.</span><span class="bb-go">Read the blog</span></span></a></li>';
    var wrap = doc.createElement('div'); wrap.className = 'bb bb--home'; wrap.appendChild(grid);
    if (firstHidden && firstHidden.parentNode) firstHidden.parentNode.insertBefore(wrap, firstHidden); else root.appendChild(wrap);
    root.classList.add('bb-home-root');
    bindClicks(wrap, 'home_bento'); reveal(wrap);
    addRail(grid, 'home');
  }

  /* ---------------------------------------------------------------- posts: tags at the end */
  function storyCard(slug) {
    getStories().then(function (list) {
      var x = list.filter(function (s) { return s.post === slug; })[0]; if (!x || $('.bb-watch')) return;
      var a = doc.createElement('a'); a.className = 'bb-watch'; a.href = x.url; a.setAttribute('data-bb', 'story:' + x.slug);
      a.innerHTML = '<img src="' + esc(x.poster_square || x.poster) + '" alt="" width="64" height="64" loading="lazy"><span><b>Watch this as a Web Story</b><small>' + esc(x.pages) + ' quick pages' + (x.video ? ', with video' : '') + '</small></span>';
      var at = $('.takeaways') || $('.article-head .byline') || $('.article-head h1'); if (!at || !at.parentNode) return;
      at.parentNode.insertBefore(a, at.nextSibling);
      a.addEventListener('click', function () { track('story_from_post', x.slug); });
    });
  }
  function postPage() {
    var slug = (/^\/blog\/([a-z0-9-]+)\/$/.exec(path) || [])[1];
    if (slug) storyCard(slug);
    if (!slug || $('.post-tags')) return;
    var tags = tagsOf(slug); if (!tags.length) return;
    var nav = doc.createElement('nav'); nav.className = 'post-tags'; nav.setAttribute('aria-label', 'Tags');
    nav.innerHTML = '<h2 class="post-tags-h">Tags</h2><ul>' + tags.map(function (t) { return '<li><a href="/blog/#tag=' + encodeURIComponent(tagSlug(t)) + '" rel="tag">' + esc(t) + '</a></li>'; }).join('') + '</ul>';
    var prose = $('.prose'), foot = $('.article-foot');
    if (foot && foot.parentNode) foot.parentNode.insertBefore(nav, foot); else if (prose) prose.parentNode.insertBefore(nav, prose.nextSibling); else return;
    nav.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a'); if (a) track('tag_click', a.textContent); });
  }

  var need = POST ? getJSON('/blog/extras.json').catch(function () { return {}; }).then(function (x) { EXTRAS = (x && x.posts) || {}; postPage(); })
    : Promise.all([getJSON('/blog/posts.json'), getJSON('/blog/extras.json').catch(function () { return {}; })]).then(function (r) {
      EXTRAS = (r[1] && r[1].posts) || {};
      var posts = ((r[0] && r[0].posts) || []).filter(function (p) { return p && p.slug && p.title; });
      posts.sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : (Date.parse(b.live_at || 0) || 0) - (Date.parse(a.live_at || 0) || 0); });
      LATEST = posts.length ? posts[0].slug : '';                       // v20: newest date first, as the site build orders them
      var go = function () { try { if (BLOG) blogPage(posts); else homePage(posts); } catch (e) { console.warn('[NMX] bento:', e); } };
      if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', go); else go();
    });
  need.catch(function (e) { console.warn('[NMX] bento skipped:', e && e.message || e); });
})();
