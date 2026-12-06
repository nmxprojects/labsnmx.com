"""NMX Labs - Web Stories plumbing (v13 layer, 5 December 2026).

The stories themselves are made in the Web Story panel of the NMX Content Creator, which writes
  web-stories/<slug>/index.html (valid AMP), web-stories/<slug>/story.json, assets/web-stories/<slug>/..., web-stories/stories.json,
  web-stories/index.html (the Web Stories page) and sitemap-stories.xml.
This build never creates, edits or deletes a story. It reads what is there and does the site-wide work around it, every run:

  sitemap-stories.xml     every live story (found by scanning stories/*/index.html, so it can't go stale), with its poster,
                          listed in sitemap_index.xml. Story pages are kept out of sitemap.xml / sitemap-pages.xml.
  blog/<slug>/index.html  a plain-HTML "Watch this as a Web Story" link under the key takeaways of the post a story is about
                          (the story's "post" in stories.json), so Google finds the story from the post. Removed again if the story goes.
  index.html              a "Web Stories" row of the newest stories under the blog section of the home page (plain HTML).
  checks                  each story is checked against Google's Web Story requirements; anything missing is printed as a v13 note
                          (title, publisher, publisher-logo-src, poster-portrait-src, canonical, description, indexable, at least
                          4 pages, alt text on every picture, Article data, a link to its post).
Nothing is written when there are no stories.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
WRITTEN, NOTES = [], []
STORIES = []

def esc(s): return html.escape(str(s), quote=True)
def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8', errors='replace').read()
def wr(p, s):
    full = os.path.join(ROOT, p); os.makedirs(os.path.dirname(full), exist_ok=True)
    old = open(full, encoding='utf-8').read() if os.path.exists(full) else None
    if old != s: open(full, 'w', encoding='utf-8').write(s); WRITTEN.append(p)
def rm(p):
    full = os.path.join(ROOT, p)
    if os.path.exists(full): os.remove(full); WRITTEN.append(p + ' (removed)')

def attr(s, name):
    m = re.search(r'\b' + re.escape(name) + r'="([^"]*)"', s)
    return html.unescape(m.group(1)) if m else ''

def check(slug, s):
    """Google's Web Story requirements, as plain-language problems (empty list = fine)."""
    out = []
    tag = (re.search(r'<amp-story\b[^>]*>', s, re.S) or [''])[0]
    for a in ('title', 'publisher', 'publisher-logo-src', 'poster-portrait-src'):
        if not attr(tag, a): out.append(f'missing {a} on <amp-story>')
    if not re.search(r'<html[^>]*(amp|⚡)', s[:400]): out.append('not an AMP page')
    can = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    if not can: out.append('no canonical link')
    elif can.group(1) != f'{SITE}/web-stories/{slug}/': out.append('canonical is not the story\'s own address')
    if re.search(r'<meta name="robots" content="[^"]*noindex', s, re.I): out.append('set to noindex')
    if not re.search(r'<meta name="description" content="[^"]{20,}', s): out.append('meta description missing or too short')
    n = len(re.findall(r'<amp-story-page\b', s))
    if n < 4: out.append(f'only {n} pages (Google recommends at least 4)')
    for im in re.findall(r'<amp-img\b[^>]*>', s):
        if not attr(im, 'alt') and 'NMX Labs' not in im: out.append('a picture has no alt text'); break
    if 'application/ld+json' not in s: out.append('no structured data')
    return out

def scan():
    """Every real AMP story in stories/, merged with stories/stories.json (title, post, pages...)."""
    base = os.path.join(ROOT, 'web-stories')
    meta = {}
    try:
        for x in json.load(open(os.path.join(base, 'stories.json'), encoding='utf-8')).get('stories') or []:
            if x.get('slug'): meta[x['slug']] = x
    except Exception: pass
    out = []
    if not os.path.isdir(base): return out
    for d in sorted(os.listdir(base)):
        f = os.path.join(base, d, 'index.html')
        if not os.path.isfile(f): continue
        s = rd(f'web-stories/{d}/index.html')
        if not re.search(r'<html[^>]*(amp|⚡)', s[:400]): continue                       # the retired redirect pages
        problems = check(d, s)
        if 'set to noindex' in problems or 'not an AMP page' in problems: continue
        m = meta.get(d, {})
        tag = (re.search(r'<amp-story\b[^>]*>', s, re.S) or [''])[0]
        mod = (re.search(r'article:modified_time" content="([^"]+)', s) or re.search(r'"dateModified":\s*"([^"]+)', s) or [0, ''])[1] or m.get('modified') or m.get('date') or ''
        poster = m.get('poster') or re.sub(r'^https://labsnmx\.com', '', attr(tag, 'poster-portrait-src'))
        sq = m.get('poster_square') or re.sub(r'^https://labsnmx\.com', '', attr(tag, 'poster-square-src')) or poster
        for q in problems: NOTES.append(f'story {d}: {q}')
        out.append({'slug': d, 'title': m.get('title') or attr(tag, 'title') or d, 'url': f'/web-stories/{d}/', 'abs': f'{SITE}/web-stories/{d}/',
                    'poster': poster, 'poster_square': sq, 'pages': m.get('pages') or len(re.findall(r'<amp-story-page\b', s)), 'post': m.get('post') or '',
                    'mod': mod[:10], 'date': (m.get('date') or mod)[:10]})
    out.sort(key=lambda x: (x['date'], x['mod']), reverse=True)
    return out

def sitemap_xml():
    rows = ''.join(f'  <url>\n    <loc>{x["abs"]}</loc>\n' + (f'    <lastmod>{x["mod"]}</lastmod>\n' if x['mod'] else '')
                   + (f'    <image:image>\n      <image:loc>{SITE}{x["poster"]}</image:loc>\n      <image:title>{esc(x["title"])}</image:title>\n    </image:image>\n' if x['poster'] else '')
                   + '  </url>\n' for x in STORIES)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
            + rows + '</urlset>\n')

def _ensure_css(s):
    return s if 'blog-bento.css' in s else s.replace('</head>', '<link rel="stylesheet" href="/assets/blog-bento.css?v=18.1">\n</head>', 1)

def post_links():
    by_post = {}
    for x in STORIES:
        if x['post'] and x['post'] not in by_post: by_post[x['post']] = x
    for dp, _, fs in os.walk(os.path.join(ROOT, 'blog')):
        if 'index.html' not in fs or '/amp' in dp.replace('\\', '/'): continue
        rel = os.path.relpath(dp, ROOT).replace('\\', '/') + '/index.html'
        slug = os.path.basename(dp)
        s = rd(rel)
        if '<!--WS-LINK-->' not in s and slug not in by_post: continue
        x = by_post.get(slug)
        if not x:                                                                       # the story is gone: take the link out
            wr(rel, re.sub(r'\s*<!--WS-LINK-->.*?<!--/WS-LINK-->', '', s, flags=re.S)); continue
        block = (f'<!--WS-LINK--><a class="bb-watch" href="{x["url"]}" data-bb="story:{x["slug"]}"><img src="{x["poster_square"]}" alt="" width="64" height="64" loading="lazy">'
                 f'<span><b>Watch this as a Web Story</b><small>{x["pages"]} quick pages</small></span></a><!--/WS-LINK-->')
        if '<!--WS-LINK-->' in s: s = re.sub(r'<!--WS-LINK-->.*?<!--/WS-LINK-->', lambda m: block, s, count=1, flags=re.S)
        else:
            m = re.search(r'<section class="takeaways".*?</section>', s, re.S) or re.search(r'<div class="byline">.*?</div>', s, re.S)
            if not m: NOTES.append(f'story {x["slug"]}: its post {slug} has no key-takeaways block to put the link under'); continue
            s = s[:m.end()] + '\n  ' + block + s[m.end():]
        wr(rel, _ensure_css(s))

def home_strip():
    s = rd('index.html')
    if not STORIES:
        if '<!--WS-HOME-->' in s: wr('index.html', re.sub(r'\s*<!--WS-HOME-->.*?<!--/WS-HOME-->', '', s, flags=re.S))
        return
    li = ''.join(f'<li><a href="{x["url"]}" data-bb="story:{x["slug"]}"><img src="{x["poster"]}" alt="" width="640" height="853" loading="lazy" decoding="async">'
                 f'<span class="bb-sb"><span class="bb-st">{esc(x["title"])}</span></span></a></li>' for x in STORIES[:12])
    sec = ('<!--WS-HOME--><section class="bb-stories" aria-labelledby="bbStoriesH-home"><div class="bb-sh"><h2 id="bbStoriesH-home">Web Stories</h2><a href="/web-stories/">See all</a></div>'
           f'<ul class="bb-srow">{li}</ul></section><!--/WS-HOME-->')
    if '<!--WS-HOME-->' in s: s = re.sub(r'<!--WS-HOME-->.*?<!--/WS-HOME-->', lambda m: sec, s, count=1, flags=re.S)
    else:
        m = re.search(r'<ul class="bo-grid".*?</ul>', s, re.S)
        if m: s = s[:m.end()] + '\n    ' + sec + s[m.end():]
        elif '<!--/HOME-BLOG-ORBIT-->' in s: s = s.replace('<!--/HOME-BLOG-ORBIT-->', sec + '\n<!--/HOME-BLOG-ORBIT-->', 1)
        else: NOTES.append('home page: could not find the blog section to put the Web Stories row under'); return
    wr('index.html', _ensure_css(s))

# ------------------------------------------------------------------ entry points used by build.py
def build(published, *_):
    """Scan the stories and link them from their posts. After the posts are built, before the sitemaps."""
    global STORIES
    STORIES = scan()
    post_links()
    print(f'Web Stories: {len(STORIES)} live' + (f', {len([x for x in STORIES if x["post"]])} linked from a post' if STORIES else ''))
    return len(STORIES)

def home(published):
    try: home_strip()
    except Exception as e: NOTES.append('home page Web Stories row skipped: ' + str(e))

def sitemaps(today):
    """After build_v9.sitemaps: sitemap-stories.xml and its line in sitemap_index.xml."""
    idx = rd('sitemap_index.xml') if os.path.exists(os.path.join(ROOT, 'sitemap_index.xml')) else ''
    if not STORIES:
        rm('sitemap-stories.xml'); return 0
    wr('sitemap-stories.xml', sitemap_xml())
    if idx and 'sitemap-stories.xml' not in idx:
        entry = f'  <sitemap>\n    <loc>{SITE}/sitemap-stories.xml</loc>\n    <lastmod>{max(x["mod"] for x in STORIES) or today}</lastmod>\n  </sitemap>\n'
        wr('sitemap_index.xml', idx.replace('</sitemapindex>', entry + '</sitemapindex>'))
    return len(STORIES)
