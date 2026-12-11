#!/usr/bin/env python3
"""
v67 (11 Dec 2026): removal requests. Taking a post or a news story off the site is one small file:

    _remove/blog-<slug>.json    {"kind": "blog", "slug": "...", "title": "...", "at": "2026-12-11T04:10:00Z"}
    _remove/news-<id>.json      {"kind": "news", "id": "...", "title": "...", "image": "/assets/home/news-...", "at": "..."}

The Content Creator writes the file straight to GitHub, or puts it in a small zip when saving to GitHub isn't possible.
Either way, uploading it starts "Publish scheduled posts", and this step removes everything on that build:

  Blog:  blog/<slug>/ (with its AMP page), _scheduled/<slug>/, the cover pictures and every picture only that post used
         (assets/blog/), its line in content/posts.json and blog/extras.json. The listings, feeds and sitemaps are then
         rebuilt without it, and Bing and the other IndexNow engines are told the address is gone.
  News:  the story leaves content/news.json (and stays out: it is written under "removed"), and its picture is deleted.

The request files stay as a record, like a tombstone, so an older copy of content/posts.json or content/news.json uploaded
later can never bring the post back. If you write the same post again on purpose (the Creator stamps it with a newer
saved_at), it is kept. Folders that start with "_" are never served by GitHub Pages, so nobody can read these files.
"""
import glob, json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, '_remove')
NAME_RE = re.compile(r'^(blog|news)-([a-z0-9][a-z0-9-]*)$')
PIC_RE = re.compile(r'/assets/blog/([A-Za-z0-9._-]+\.(?:webp|jpe?g|png|avif|gif|svg))')
WRITTEN, NOTES, GONE_URLS = [], [], []
FOREVER = '9999-12-31T23:59:59Z'


def requests():
    """Every readable request, oldest first. The file name decides what is removed."""
    out = []
    for f in sorted(glob.glob(os.path.join(DIR, '*.json'))):
        m = NAME_RE.match(os.path.basename(f)[:-5])
        if not m: continue
        try: r = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            NOTES.append(f'{os.path.basename(f)} could not be read ({e}); it was skipped'); continue
        if not isinstance(r, dict): r = {}
        r['kind'], r['id'] = m.group(1), m.group(2)
        r['at'] = str(r.get('at') or FOREVER)
        out.append(r)
    return out


def news_removals():
    """{id: at} for build_news.apply_removals."""
    return {r['id']: r['at'] for r in requests() if r['kind'] == 'news'}


def news_pictures():
    """Pictures named in news requests (deleted if no story still uses them)."""
    return [str(r.get('image') or '') for r in requests() if r['kind'] == 'news' and str(r.get('image') or '').startswith('/assets/home/news-')]


def _manifest():
    p = os.path.join(ROOT, 'content', 'posts.json')
    return p, (json.load(open(p, encoding='utf-8')) if os.path.exists(p) else [])


def _doomed(posts):
    """{slug: entry or None} for every blog request that still applies."""
    by = {p.get('slug'): p for p in posts}
    kill = {}
    for r in requests():
        if r['kind'] != 'blog': continue
        e = by.get(r['id'])
        if e is not None and str(e.get('saved_at') or '') > r['at']: continue   # written again after the request: keep it
        kill[r['id']] = e
    return kill


def _present(slug, entry):
    return entry is not None or any(os.path.exists(os.path.join(ROOT, d, slug)) for d in ('blog', '_scheduled'))


def pending():
    """For build.py --due: requests whose post or story is still somewhere on the site."""
    why = []
    _, posts = _manifest()
    for slug, e in _doomed(posts).items():
        if _present(slug, e): why.append(f'remove post {slug}')
    np = os.path.join(ROOT, 'content', 'news.json')
    items = json.load(open(np, encoding='utf-8')).get('items', []) if os.path.exists(np) else []
    rem = news_removals()
    for x in items:
        xid = x.get('id') or re.sub(r'[^a-z0-9]+', '-', str(x.get('title', '')).lower()).strip('-')[:60]
        if xid in rem and str(x.get('saved_at') or x.get('added_at') or '') <= rem[xid]: why.append(f'remove news {xid}')
    used = {x.get('image') for x in items}
    why += [f'remove news picture {p}' for p in news_pictures() if p not in used and os.path.exists(os.path.join(ROOT, p.lstrip('/')))]
    return why


def pending_slugs():
    """Posts that come off on this build: left out of the 4-a-day check, so removing one can never block the build."""
    _, posts = _manifest()
    return set(_doomed(posts))


def _pics_of(slug):
    pics = set()
    for d in ('blog', '_scheduled'):
        for f in glob.glob(os.path.join(ROOT, d, slug, '**', '*.html'), recursive=True):
            try: pics |= set(PIC_RE.findall(open(f, encoding='utf-8').read()))
            except Exception: pass
    return pics


def apply_blog():
    """Removes every requested post. Returns the slugs removed. Writes content/posts.json and blog/extras.json if they change."""
    mp, posts = _manifest()
    kill = {s: e for s, e in _doomed(posts).items() if _present(s, e)}
    if not kill: return []
    # pictures used by the posts that stay (their pages, cover names) are never deleted
    keep_pics = set()
    for d in ('blog', '_scheduled'):
        for f in glob.glob(os.path.join(ROOT, d, '*', '**', '*.html'), recursive=True):
            slug = os.path.relpath(f, os.path.join(ROOT, d)).split(os.sep)[0]
            if slug in kill: continue
            try: keep_pics |= set(PIC_RE.findall(open(f, encoding='utf-8').read()))
            except Exception: pass
    keep_covers = {str(p.get('image') or p.get('slug')) for p in posts if p.get('slug') not in kill}
    blog_assets = os.path.join(ROOT, 'assets', 'blog')
    removed = []
    for slug, e in kill.items():
        cover = str((e or {}).get('image') or slug)
        covers = set()                     # its cover in every size: other pages only show it in rails that this build rewrites
        if cover not in keep_covers and os.path.isdir(blog_assets):
            covers = {f for f in os.listdir(blog_assets) if re.match(re.escape(cover) + r'(-\d+)?\.(webp|jpe?g|png|avif)$', f)}
        pics = (_pics_of(slug) - covers - keep_pics) | covers    # pictures inside the post: only if no other post uses them
        for d in ('blog', '_scheduled'):
            p = os.path.join(ROOT, d, slug)
            if os.path.isdir(p): shutil.rmtree(p); WRITTEN.append(f'{d}/{slug}/ (deleted)')
        for f in sorted(pics):
            fp = os.path.join(blog_assets, f)
            if os.path.isfile(fp): os.remove(fp); WRITTEN.append(f'assets/blog/{f} (deleted)')
        GONE_URLS.append(f'https://labsnmx.com/blog/{slug}/')
        removed.append(slug)
        print(f'Post removed from the site: {slug}' + (f' ("{e.get("title", "")[:70]}")' if e else ''))
    left = [p for p in posts if p.get('slug') not in kill]
    if len(left) != len(posts):
        json.dump(left, open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        WRITTEN.append('content/posts.json')
    xp = os.path.join(ROOT, 'blog', 'extras.json')
    if os.path.exists(xp):
        raw = open(xp, encoding='utf-8').read()
        try:
            x = json.loads(raw)
            if isinstance(x.get('posts'), dict):
                for s in kill: x['posts'].pop(s, None)
            elif isinstance(x.get('posts'), list):
                x['posts'] = [y for y in x['posts'] if not (isinstance(y, dict) and y.get('slug') in kill)]
            txt = json.dumps(x, ensure_ascii=False, indent=1) + '\n'
            if txt.strip() != raw.strip(): open(xp, 'w', encoding='utf-8').write(txt); WRITTEN.append('blog/extras.json')
        except Exception as e: NOTES.append('blog/extras.json not tidied: ' + str(e))
    return removed


if __name__ == '__main__':
    print('\n'.join(pending()) or 'No removal waiting.')
