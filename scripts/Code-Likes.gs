/* =====================================================================
   NMX Labs — likes on blog posts. An add-on for Code-Blog.gs v12.

   This is a NEW FILE, not a replacement: nothing in Code-Blog.gs is edited except
   two router lines. It uses that file's own helpers (tab_, findRow_, safeRow_,
   rate_, clip_, cached_, json_, safeFeed_), so it behaves like the rest of the backend.

   INSTALL (about two minutes)
   1. script.google.com → your blog project → the + beside Files → Script → name it Code-Likes.
   2. Paste this whole file in, Save.
   3. In Code-Blog.gs, add ONE line to doGet, just under the 'comments' line:

        if (p.action === 'likes')       return json_(safeFeed_(function () { return likes_(p); }));

      and ONE line to doPost, just under the 'comment' line:

        if (p.action === 'like' || p.action === 'unlike') return json_(like_(p));

   4. Deploy → Manage deployments → pencil → Version: New version → Deploy.
      The /exec address does not change, so nothing on the site needs editing.
   5. Optional: run checkLikes() from the editor for a plain-English report.

   Two tabs are created the first time someone likes a post:
     Likes     Slug | Likes | Updated at
     Like IDs  Key  | Liked at            (Key is slug + "::" + the reader's anonymous id)

   The anonymous id is made in the reader's browser and kept in localStorage. It is not a
   login and not an identity: it only stops one browser counting the same post twice.
   ===================================================================== */

const LIKES_TAB    = 'Likes';
const LIKE_IDS_TAB = 'Like IDs';
const LI_HEADERS   = ['Slug', 'Likes', 'Updated at'];
const LK_HEADERS   = ['Key', 'Liked at'];
const LIKES_CACHE_SECONDS = 60;

function likesSheet_()   { return tab_(LIKES_TAB, LI_HEADERS); }
function likeIdsSheet_() { return tab_(LIKE_IDS_TAB, LK_HEADERS); }

/* The site only ever sends a real post slug; this is belt and braces. */
function likeSlug_(s) {
  s = String(s || '').toLowerCase().trim();
  return /^[a-z0-9-]{3,120}$/.test(s) ? s : '';
}
function likeId_(s) {
  s = String(s || '').replace(/[^A-Za-z0-9]/g, '').slice(0, 64);
  return s.length >= 8 ? s : '';
}

/* ---------------------------- read ---------------------------- */
function likeCount_(slug) {
  const data = likesSheet_().getDataRange().getValues(), r = findRow_(data, 0, slug);
  return r < 0 ? 0 : Math.max(0, Number(data[r][1]) || 0);
}

/* GET ?action=likes&slug=<slug> -> { ok, slug, likes } */
function likes_(p) {
  const slug = likeSlug_(p.slug);
  if (!slug) return { ok: false, error: 'Unknown post' };
  return cached_('likes:' + slug, LIKES_CACHE_SECONDS, function () {
    return { ok: true, slug: slug, likes: likeCount_(slug) };
  });
}

/* ---------------------------- write ---------------------------- */
/* POST action=like|unlike & slug=<slug> & id=<anonymous id> -> { ok, slug, likes, liked } */
function like_(p) {
  const slug = likeSlug_(p.slug), id = likeId_(p.id);
  if (!slug) return { ok: false, error: 'Unknown post' };
  if (!id)   return { ok: false, error: 'Bad reader id' };
  if (rate_('like:' + id, 60, 3600)) return { ok: false, error: 'Too many requests' };

  const want = String(p.action) === 'like';
  const lock = LockService.getScriptLock();
  try { lock.waitLock(15000); } catch (e) { return { ok: false, error: 'Busy, try again' }; }
  try {
    const ids = likeIdsSheet_(), idData = ids.getDataRange().getValues();
    const key = slug + '::' + id;
    const at = findRow_(idData, 0, key);
    const already = at > 0;

    if (want === already) {                                   // nothing to change
      const n = likeCount_(slug);
      return { ok: true, slug: slug, likes: n, liked: already };
    }
    if (want) ids.appendRow(safeRow_([key, new Date()]));
    else ids.deleteRow(at + 1);

    const sh = likesSheet_(), data = sh.getDataRange().getValues(), r = findRow_(data, 0, slug);
    const now = Math.max(0, (r < 0 ? 0 : Number(data[r][1]) || 0) + (want ? 1 : -1));
    if (r < 0) sh.appendRow(safeRow_([slug, now, new Date()]));
    else sh.getRange(r + 1, 2, 1, 2).setValues([[now, new Date()]]);

    CacheService.getScriptCache().remove('likes:' + slug);
    return { ok: true, slug: slug, likes: now, liked: want };
  } catch (err) {
    console.error('like_ ' + slug + ': ' + err);
    return { ok: false, error: 'Could not save that' };
  } finally {
    try { lock.releaseLock(); } catch (e) {}
  }
}

/* ---------------------------- tools ---------------------------- */
/* Run from the editor: checks the wiring and shows the most liked posts. */
function checkLikes() {
  const out = [], ok = function (b, m) { out.push((b ? '✅ ' : '❌ ') + m); };
  out.push('Likes add-on · ' + Utilities.formatDate(new Date(), 'Asia/Kolkata', 'd MMM yyyy, HH:mm') + ' India time');
  ok(typeof tab_ === 'function' && typeof findRow_ === 'function' && typeof cached_ === 'function',
     'Code-Blog.gs helpers are visible (both files are in the same project)');
  const wired = String(doGet.toString()).indexOf("'likes'") > -1 && String(doPost.toString()).indexOf("'like'") > -1;
  ok(wired, wired ? 'doGet and doPost route to the likes add-on'
                  : 'Add the two router lines to doGet and doPost (see the top of this file), then deploy a new version');
  const rows = likesSheet_().getDataRange().getValues().slice(1)
    .map(function (r) { return { slug: String(r[0]), n: Number(r[1]) || 0 }; })
    .sort(function (a, b) { return b.n - a.n; });
  const total = rows.reduce(function (s, x) { return s + x.n; }, 0);
  out.push('Posts liked: ' + rows.length + ' · Likes in total: ' + total);
  if (rows.length) {
    out.push('\nMost liked:');
    rows.slice(0, 10).forEach(function (x) { out.push('- ' + x.n + '  ' + x.slug); });
  } else {
    out.push('No likes yet. Open a post on labsnmx.com and tap the heart, then run this again.');
  }
  out.push('\nSheet: ' + getSpreadsheet_().getUrl());
  console.log(out.join('\n'));
}

/* Run once if you ever need to rebuild the counts from the Like IDs tab. Safe to re-run. */
function rebuildLikeCounts() {
  const per = {};
  likeIdsSheet_().getDataRange().getValues().slice(1).forEach(function (r) {
    const k = String(r[0]), i = k.indexOf('::');
    if (i > 0) { const s = k.slice(0, i); per[s] = (per[s] || 0) + 1; }
  });
  const sh = likesSheet_(), now = new Date();
  const rows = Object.keys(per).sort().map(function (s) { return [s, per[s], now]; });
  if (sh.getLastRow() > 1) sh.getRange(2, 1, sh.getLastRow() - 1, LI_HEADERS.length).clearContent();
  if (rows.length) sh.getRange(2, 1, rows.length, LI_HEADERS.length).setValues(rows);
  const c = CacheService.getScriptCache();
  Object.keys(per).forEach(function (s) { c.remove('likes:' + s); });
  console.log('Rebuilt ' + rows.length + ' post(s) from the Like IDs tab.');
}
