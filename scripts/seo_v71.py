"""v71 (11 Dec 2026): honest dates, article structured data on every post, and a publication-first homepage.

Run by scripts/build.py on every build, so it holds however a post or the site is uploaded.

1. Honest "modified" dates (sitemaps, structured data, article:modified_time, the byline).
   - content/post-history.json keeps each live post's article text as of its last real change, and that change's date.
   - A newer "modified" from the Content Creator only counts when the article's words changed. A re-save or a re-export
     with the same words keeps the old date, so a bulk re-save can never refresh every post's date again.
   - First run: the 21 and 22 November 2026 stamps were a bulk re-save (BULK_RESAVE), so those posts go back to their
     publish dates. Older real updates (8 October, 19 November) stay.
   - The byline shows "Updated <date>" only when there was a real update after publishing. A "Fact-checked <date>"
     label dated after both the publish date and the last real update shows as "Fact-checked", without the date.
2. Every post page carries Article structured data (BlogPosting or NewsArticle). Pages that already have it are left
   alone (their dates are set by build_post); a page without it gets one built from its own meta tags.
3. The homepage and the blog front page describe the publication first; the studio comes second.
"""
import base64, datetime as dt, difflib, html, json, os, re, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
HISTORY = os.path.join(ROOT, 'content', 'post-history.json')
BULK_RESAVE = {'2026-11-21', '2026-11-22'}     # the re-save days the 11 Dec audit found in the sitemap
MIN_CHANGED_WORDS = 3                         # fewer changed words than this is not an update
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
ARTICLE_TYPES = ('NewsArticle', 'BlogPosting', 'Article')
NOTES = []
WRITTEN = []

def _rd(p):
    full = os.path.join(ROOT, p)
    return open(full, encoding='utf-8').read() if os.path.exists(full) else ''

def _wr(p, s):
    full = os.path.join(ROOT, p)
    if _rd(p) != s:
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, 'w', encoding='utf-8').write(s)
        WRITTEN.append(p)

def human(d):
    y, m, dd = d[:10].split('-')
    return f'{int(dd)} {MONTHS[int(m) - 1]} {y}'

def parse_human(t):
    m = re.match(r'\s*(\d{1,2}) ([A-Z][a-z]+) (20\d\d)', t or '')
    if not m or m.group(2) not in MONTHS: return ''
    return f'{m.group(3)}-{MONTHS.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}'

# ------------------------------------------------------------------ 1. honest modified dates
def article_text(page):
    """The words of the article itself: the prose, without pictures, credits, notes, likes, comments or related reading."""
    i = page.find('<div class="prose"')
    if i < 0: return ''
    stops = [page.find(m, i) for m in ('id="image-credits"', '<ol class="notes"', 'class="notes-h"', 'data-likes', 'data-comments',
                                       '<section class="rb"', '<div class="author-box"', '</article>')]
    j = min([x for x in stops if x > i] or [len(page)])
    t = page[i:j]
    t = re.sub(r'<script\b.*?</script>|<style\b.*?</style>|<figure\b.*?</figure>|<!--.*?-->', ' ', t, flags=re.S)
    t = re.sub(r'</?(?:em|mark|strong|b|i)>', '', t)                       # v160: italics and highlights are no change of words
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t).replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', t).strip()

def changed_words(a, b):
    sm = difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False)
    return sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal')

def _pack(t): return base64.b64encode(zlib.compress(t.encode('utf-8'), 9)).decode('ascii')
def _unpack(s):
    try: return zlib.decompress(base64.b64decode(s)).decode('utf-8')
    except Exception: return ''

def seed_date(p):
    """When a post first enters the history: its last real change as far as we can tell."""
    d, m = p['date'], str(p.get('modified') or p['date'])[:10]
    if m <= d: return d
    if m in BULK_RESAVE: return d                     # the bulk re-save, not an update
    return m

def reconcile(posts, published, manifest, today):
    """Sets p['modified'] on every live post to its last real change, and keeps content/posts.json in step."""
    try: hist = json.load(open(HISTORY, encoding='utf-8'))
    except Exception: hist = {}
    hist_changed, fixed, kept = False, [], []
    live = {p['slug'] for p in published}
    for p in published:
        page = _rd(f'blog/{p["slug"]}/index.html')
        text = article_text(page)
        claimed = str(p.get('modified') or p['date'])[:10]
        h = hist.get(p['slug'])
        if not h:
            real = seed_date(p)
            hist[p['slug']] = {'changed': real, 'text': _pack(text)}; hist_changed = True
        else:
            real = max(h.get('changed') or p['date'], p['date'])
            base = _unpack(h.get('text', ''))
            if text and text != base:
                n = changed_words(base, text) if base else len(text.split())
                if claimed > real and n >= MIN_CHANGED_WORDS:
                    real = min(claimed, today)              # a real update, marked in the Content Creator
                    NOTES.append(f'{p["slug"]}: updated on {real} ({n} words changed)')
                h['text'] = _pack(text); h['changed'] = real; hist_changed = True
        if claimed != real:
            (kept if claimed > real else fixed).append(f'{p["slug"]} {claimed} -> {real}')
            p['modified'] = real
    for slug in [s for s in hist if s not in live and not any(q['slug'] == s for q in posts)]:
        del hist[slug]; hist_changed = True                 # removed posts leave the history too
    if hist_changed:
        _wr('content/post-history.json', json.dumps(hist, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    if fixed or kept:
        json.dump(posts, open(manifest, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        WRITTEN.append('content/posts.json')
        if kept: NOTES.append('a newer date was ignored because the words didn’t change (a re-save): ' + '; '.join(kept))
        if fixed: NOTES.append('dates corrected: ' + '; '.join(fixed))
    return fixed + kept

def fix_byline(s, pub, mod):
    """The byline: publish date, then "Updated" only after a real update; a later fact-check date shows undated."""
    pub10, mod10 = pub[:10], (mod or pub)[:10]
    m = re.search(r'<div class="byline">.*?</div>', s, re.S)
    if not m: return s
    b = m.group(0)
    b = re.sub(r'<span>Updated <time datetime="[^"]*">[^<]*</time></span>', '', b)
    if mod10 > pub10:
        b = re.sub(r'(</time>)', lambda x: x.group(1) + f'<span>Updated <time datetime="{mod10}">{human(mod10)}</time></span>', b, count=1)
    def checked(x):
        d = parse_human(x.group(1))
        return '<span class="checked">Fact-checked</span>' if d and d > max(pub10, mod10) else x.group(0)
    b = re.sub(r'<span class="checked">Fact-checked ([^<]+)</span>', checked, b)
    return s[:m.start()] + b + s[m.end():]

def fix_amp_byline(a, date, mod):
    mod10 = (mod or date)[:10]
    upd = f' · Updated {human(mod10)}' if mod10 > date[:10] else ''
    return re.sub(r'(<div class="byline">.*?</span><span>)\d{1,2} [A-Z][a-z]+ 20\d\d(?: · Updated \d{1,2} [A-Z][a-z]+ 20\d\d)?(</span>)',
                  lambda m: m.group(1) + human(date) + upd + m.group(2), a, count=1, flags=re.S)

# ------------------------------------------------------------------ 2. Article structured data on every post
def _meta(s, attr, name):
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)"', s)
    return html.unescape(m.group(1)) if m else ''

def has_article_ld(s):
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: d = json.loads(b)
        except ValueError: continue
        items = d if isinstance(d, list) else (d.get('@graph') or [d])
        if any(isinstance(x, dict) and x.get('@type') in ARTICLE_TYPES for x in items): return True
    return False

def ensure_article_ld(s, p, pub, mod):
    if has_article_ld(s): return s
    url = f'{SITE}/blog/{p["slug"]}/'
    au = re.search(r'<a href="(/blog/author/[^"]+)" rel="author"[^>]*>([^<]+)</a>', s)
    o = {'@context': 'https://schema.org', '@type': p.get('article_type') if p.get('article_type') in ARTICLE_TYPES else 'BlogPosting',
         'headline': p.get('title') or _meta(s, 'property', 'og:title'),
         'description': _meta(s, 'name', 'description') or p.get('dek', ''),
         'image': [_meta(s, 'property', 'og:image') or f'{SITE}/assets/blog/{p.get("image") or p["slug"]}.jpg'],
         'datePublished': pub, 'dateModified': mod, 'mainEntityOfPage': url, 'url': url,
         'author': {'@type': 'Person', 'name': html.unescape(au.group(2)) if au else p.get('author_name', 'NMX Labs'),
                    'url': SITE + (au.group(1) if au else f'/blog/author/{p.get("author", "neeraj")}/')},
         'publisher': {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/',
                       'logo': {'@type': 'ImageObject', 'url': f'{SITE}/assets/logo.png'}}}
    tag = '<script type="application/ld+json">\n' + json.dumps(o, ensure_ascii=False, indent=1) + '\n</script>\n'
    NOTES.append(f'{p["slug"]}: Article structured data added')
    return s.replace('</head>', tag + '</head>', 1)

# ------------------------------------------------------------------ 3. publication first
HOME_DESC = 'Marketing, advertising, branding and AI news for Indian brands, explained daily.'   # v72: shorter, one line
HOME_SOCIAL = HOME_DESC
HOME_CAPTION = 'Marketing news and analysis for Indian brands'
HOME_SUB = ('Marketing, advertising, branding and AI news for Indian brands, with sources and a clear take. '
            'We also run a design and performance studio.')
HOME_SLIDES = [('Designed <em>to perform.</em>', 'Marketing, advertising, branding and AI news for Indian brands, with sources and a clear take.'),
               ('We measure <em>everything.</em>', 'We test tools and campaigns on real brand work before we write about them.'),
               ('Say hello, <em>we reply fast.</em>', 'Need the work done? Our studio does branding, creative and Meta Ads at fixed prices.')]
BLOG_DESC = 'Marketing, advertising, branding and AI analysis for Indian brands, with named sources.'
assert len(HOME_DESC) <= 100 and len(BLOG_DESC) <= 100

def _attr(s, attr, name, value):
    v = html.escape(value, quote=True).replace('&#x27;', '’')
    return re.sub(rf'(<meta {attr}="{re.escape(name)}" content=")[^"]*(")', lambda m: m.group(1) + v + m.group(2), s, count=1)

def publication_first():
    s = _rd('index.html')
    if s:
        o = s
        s = _attr(s, 'name', 'description', HOME_DESC)
        s = _attr(s, 'property', 'og:description', HOME_SOCIAL)
        s = _attr(s, 'name', 'twitter:description', HOME_SOCIAL)
        s = re.sub(r'(<div class="brandmark">.*?<div class="caption">)[^<]*(</div>)', lambda m: m.group(1) + html.escape(HOME_CAPTION) + m.group(2), s, count=1, flags=re.S)
        s = re.sub(r'(<p class="sub">)(.*?)(</p>)', lambda m: m.group(1) + '\n        ' + HOME_SUB + '\n      ' + m.group(3), s, count=1, flags=re.S)
        for h2, p in HOME_SLIDES:
            s = re.sub(rf'(<h2>{re.escape(h2)}</h2>\s*<p>)[^<]*(</p>)', lambda m: m.group(1) + p + m.group(2), s, count=1)
        if s != o: _wr('index.html', s)
    b = _rd('blog/index.html')
    if b:
        o = b
        b = _attr(b, 'name', 'description', BLOG_DESC)
        b = _attr(b, 'property', 'og:description', BLOG_DESC)
        b = _attr(b, 'name', 'twitter:description', BLOG_DESC)
        if b != o: _wr('blog/index.html', b)

def report():
    for n in NOTES: print('v71: ' + n)
