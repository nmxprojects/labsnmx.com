"""NMX Labs - one footer everywhere (v36, 3 Dec 2026).

Stamps scripts/partials/footer.html into every page (the homepage included) and makes sure each page
loads /assets/footer.css. The "Popular reads" list inside <!--POPULAR--> is kept from the page, since
build.py keeps that list fresh. Runs at the end of build.py, so a page added by hand or by the Content
Creator can never drift. Safe to run on its own:  python scripts/sync_chrome.py
"""
import os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = ('tools/', 'dashboard/', 'email-previews/', 'icon-library/', 'content/', 'node_modules/', '_scheduled/')
CSS_LINK = '<link rel="stylesheet" href="/assets/footer.css?v=37">'
NAV_CSS = '<link rel="stylesheet" href="/assets/nav.css?v=39">'


def partial():
    return open(os.path.join(ROOT, 'scripts', 'partials', 'footer.html'), encoding='utf-8').read().strip()


def sync(path, foot):
    s = open(path, encoding='utf-8').read()
    if 'http-equiv="refresh"' in s or '<html amp' in s or '<html ⚡' in s: return False
    m = None
    for mm in re.finditer(r'<footer\b[^>]*>[\s\S]*?</footer>', s): m = mm          # the page footer is the last one
    if not m: return False
    old = m.group(0)
    if not ('site-footer' in old or '<footer>' in old or 'footer-inner' in old): return False
    new = foot
    pop = re.search(r'<!--POPULAR-->[\s\S]*?<!--/POPULAR-->', old)
    if pop: new = re.sub(r'<!--POPULAR-->[\s\S]*?<!--/POPULAR-->', lambda _: pop.group(0), new, count=1)
    out = s[:m.start()] + new + s[m.end():]
    if 'footer.css' not in out and '</head>' in out: out = out.replace('</head>', CSS_LINK + '\n</head>', 1)
    out = re.sub(r'<link rel="stylesheet" href="/assets/footer\.css(\?v=\d+)?">', CSS_LINK, out)   # v37: keep the cache-buster current
    if out != s:
        open(path, 'w', encoding='utf-8').write(out); return True
    return False


# ---------------------------------------------------------------- v39: one header menu everywhere, with hover panels
import json, html as _html

def _latest(n=3):
    try:
        P = json.load(open(os.path.join(ROOT, 'content', 'posts.json'), encoding='utf-8'))
        P = P if isinstance(P, list) else P.get('posts', [])
        P = sorted(P, key=lambda p: p.get('date', ''), reverse=True)
        return [(p['slug'], p['title']) for p in P[:n]]
    except Exception:
        return []

def _a(href, title, sub='', cls=''):
    c = f' class="{cls}"' if cls else ''
    s = f'<span>{sub}</span>' if sub else ''
    return f'<a href="{href}"{c}>{title}{s}</a>'

def nav_html():
    E = _html.escape
    topics = [('/blog/category/ai-design/', 'AI design'), ('/blog/category/meta-ads/', 'Meta ads'), ('/blog/category/branding/', 'Branding'),
              ('/blog/category/brand-stories/', 'Brand stories'), ('/blog/category/growth/', 'Growth playbook'), ('/blog/category/design-news/', 'Design news'),
              ('/blog/category/adobe/', 'Adobe'), ('/blog/category/global/', 'Global')]
    latest = ''.join(_a(f'/blog/{sl}/', E(t), cls='nav-post') for sl, t in _latest())
    blog = ('<div class="nav-item has-sub"><a href="/blog/">Blog</a><div class="nav-sub"><div class="nav-sub-in">'
            '<div class="nav-col"><p class="nav-h">Topics</p>' + ''.join(_a(h, t) for h, t in topics) + _a('/blog/', 'All posts', cls='nav-all') + '</div>'
            '<div class="nav-col"><p class="nav-h">Latest</p>' + latest + _a('/blog/author/neeraj/', 'Our writers', 'Who writes, and how we research') + '</div>'
            '</div></div></div>')
    news = ('<div class="nav-item has-sub"><a href="/news/">News</a><div class="nav-sub"><div class="nav-sub-in"><div class="nav-col">'
            + _a('/news/', 'Marketing news today', 'Advertising, branding, AI and social, in short takes')
            + _a('/blog/category/design-news/', 'Design news explained', 'The tool and platform updates that matter')
            + _a('/videos/', 'Videos', 'Clips worth your time, with our breakdown')
            + '</div></div></div></div>')
    learn = ('<div class="nav-item has-sub"><a href="/learn/">Learn</a><div class="nav-sub"><div class="nav-sub-in"><div class="nav-col">'
             + _a('/learn/creator-school/', 'YouTube for beginners', 'Shoot, edit and grow on a phone')
             + _a('/learn/meta-ads-small-budgets/', 'Meta ads on small budgets', 'Facebook and Instagram ads that pay back')
             + _a('/learn/brand-identity-weekend/', 'Brand identity in a weekend', 'Positioning, logo, colour and type')
             + _a('/learn/found-in-ai-answers/', 'Get cited in AI answers', 'How ChatGPT and Google AI pick sources')
             + _a('/play/', 'Play', 'Quizzes and mind games for creators')
             + _a('/learn/', 'All free courses', cls='nav-all')
             + '</div></div></div></div>')
    svc = [('branding', 'Branding & identity', 'Name, logo, colour, type and guidelines'), ('social', 'Social media creative', 'Monthly posts, Reels and carousels'),
           ('campaign', 'Campaign creative', 'Launch and festive campaigns'), ('metaads', 'Meta ads management', 'Facebook and Instagram ads, run weekly'),
           ('bundle', 'Creative + Meta ads bundle', 'One team for the ads and the creative'), ('branddesign', 'Brand & marketing design', 'Decks, packaging and print'),
           ('webdev', 'Website design & build', 'Fast, search-ready sites')]
    services = ('<div class="nav-item has-sub"><a href="/services/">Services</a><div class="nav-sub"><div class="nav-sub-in"><div class="nav-col">'
                + ''.join(_a(f'/services/#{k}', E(t), s) for k, t, s in svc) + _a('/services/', 'All services and prices', cls='nav-all')
                + '</div></div></div></div>')
    about = ('<div class="nav-item has-sub"><a href="/about/">About</a><div class="nav-sub"><div class="nav-sub-in"><div class="nav-col">'
             + _a('/about/', 'About NMX Labs', 'Who we are and how we work')
             + _a('/editorial-standards/', 'Editorial standards', 'How we research, credit and correct')
             + _a('/#faq', 'FAQ', 'Pricing, timelines and process')
             + '</div></div></div></div>')
    return ('<div class="nav-links"><!--NAV v39-->' + blog + news + learn + services + '<a href="/clients/">Clients</a>' + about
            + '<a href="/contact/">Contact</a><!--/NAV--></div>')

def _current(html_, rel):
    path = '/' + rel.replace('index.html', '')
    tops = ['/blog/', '/news/', '/learn/', '/services/', '/clients/', '/about/', '/contact/']
    hit = next((t for t in tops if path.startswith(t)), None)
    if path.startswith(('/videos/',)): hit = '/news/'
    if path.startswith(('/play/',)): hit = '/learn/'
    if path.startswith(('/editorial-standards/',)): hit = '/about/'
    if not hit: return html_
    return html_.replace(f'<a href="{hit}">', f'<a href="{hit}" aria-current="page">', 1)

def sync_nav(path, rel, nav):
    s = open(path, encoding='utf-8').read()
    if 'http-equiv="refresh"' in s or '<html amp' in s or '<html ⚡' in s: return False
    i = s.find('<nav class="site-nav"')
    if i < 0: return False
    j = s.find('</nav>', i)
    if '<!--NAV v39-->' in s[i:j]:
        a = s.find('<div class="nav-links">', i); b = s.find('<!--/NAV--></div>', a) + len('<!--/NAV--></div>')
    else:
        a = s.find('<div class="nav-links">', i); b = s.find('</div>', a) + len('</div>')
    if a < 0 or a > j: return False
    out = s[:a] + _current(nav, rel) + s[b:]
    if 'assets/nav.css' not in out and '</head>' in out: out = out.replace('</head>', NAV_CSS + '\n</head>', 1)
    out = re.sub(r'<link rel="stylesheet" href="/assets/nav\.css(\?v=\d+)?">', NAV_CSS, out)
    out = out.replace('href="/#about"', 'href="/about/"')
    if out != s:
        open(path, 'w', encoding='utf-8').write(out); return True
    return False


def main():
    foot = partial(); n = 0
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
        if rel.startswith(SKIP) or '/amp/' in rel or rel.startswith('amp/'): continue
        if sync(f, foot): n += 1
    print('footer synced on', n, 'pages')
    nav = nav_html(); k = 0
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
        if rel.startswith(SKIP) or '/amp/' in rel or rel.startswith('amp/'): continue
        if sync_nav(f, rel, nav): k += 1
    print('header menu synced on', k, 'pages')
    strip_ads()


# v38: Google does not allow its ads on error pages, navigation-only pages, game-play screens or pages that are mostly
# other people's videos. The AdSense script stays everywhere else (it is also how AdSense checks the site).
NO_ADS = ['404.html', 'sitemap/index.html', 'play/index.html', 'videos/index.html', 'saved/index.html',
          'unsubscribe/index.html', 'offline/index.html']
AD_TAG = re.compile(r'[ \t]*<script async\s+src="https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js\?client=ca-pub-\d+"\s+crossorigin="anonymous"></script>\n?')
NOTE = '<!-- No AdSense on this page on purpose: Google does not allow ads on error, navigation-only, game-play or mostly-video screens. -->'

def strip_ads():
    n = 0
    for rel in NO_ADS:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p): continue
        s = open(p, encoding='utf-8').read(); out = AD_TAG.sub('', s)
        if out != s:
            if NOTE not in out: out = out.replace('</head>', NOTE + '\n</head>', 1)
            open(p, 'w', encoding='utf-8').write(out); n += 1
    if n: print('AdSense script removed from', n, 'non-content pages')


if __name__ == '__main__':
    main()
