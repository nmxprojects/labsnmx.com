"""NMX Labs - one footer everywhere (v36, 3 Dec 2026).

Stamps scripts/partials/footer.html into every page (the homepage included) and makes sure each page
loads /assets/footer.css. The "Popular reads" list inside <!--POPULAR--> is kept from the page, since
build.py keeps that list fresh. Runs at the end of build.py, so a page added by hand or by the Content
Creator can never drift. Safe to run on its own:  python scripts/sync_chrome.py
"""
import os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = ('tools/', 'dashboard/', 'email-previews/', 'icon-library/', 'content/', 'node_modules/', '_scheduled/')
CSS_LINK = '<link rel="stylesheet" href="/assets/footer.css?v=40">'
NAV_CSS = '<link rel="stylesheet" href="/assets/nav.css?v=41">'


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
    """Apple-style panels: a big "explore" column, then smaller columns. Plain links only (crawlable)."""
    E = _html.escape
    def col(head, links, big=False):
        return (f'<div class="nav-col{" nav-col--big" if big else ""}"><p class="nav-h">{head}</p><ul>'
                + ''.join(f'<li><a href="{h}">{E(t)}</a></li>' for h, t in links) + '</ul></div>')
    def panel(href, label, cols):
        return f'<div class="nav-item has-sub"><a href="{href}">{label}</a><div class="nav-sub"><div class="nav-sub-in">' + ''.join(cols) + '</div></div></div>'
    latest = [(f'/blog/{sl}/', t) for sl, t in _latest()]
    blog = panel('/blog/', 'Blog', [
        col('Explore the blog', [('/blog/', 'All posts'), ('/blog/category/ai-design/', 'AI design'), ('/blog/category/meta-ads/', 'Meta ads'),
                                 ('/blog/category/branding/', 'Branding'), ('/blog/category/brand-stories/', 'Brand stories'), ('/blog/category/growth/', 'Growth playbook')], True),
        col('More topics', [('/blog/category/design-news/', 'Design news'), ('/blog/category/adobe/', 'Adobe'), ('/blog/category/global/', 'Global'),
                            ('/blog/author/neeraj/', 'Our writers'), ('/editorial-standards/', 'How we research')]),
        col('Latest posts', latest)])
    news = panel('/news/', 'News', [
        col('Explore news', [('/news/', 'Marketing news today'), ('/blog/category/design-news/', 'Design news explained'), ('/videos/', 'Videos')], True),
        col('Stay updated', [('/blog/#subHIdx', 'New posts by email'), ('/news/feed.xml', 'News RSS feed'), ('/blog/feed.xml', 'Blog RSS feed')])])
    learn = panel('/learn/', 'Learn', [
        col('Explore Learn', [('/learn/', 'All free courses'), ('/learn/creator-school/', 'YouTube for beginners'), ('/learn/meta-ads-small-budgets/', 'Meta ads on small budgets'),
                              ('/learn/brand-identity-weekend/', 'Brand identity in a weekend'), ('/learn/found-in-ai-answers/', 'Get cited in AI answers')], True),
        col('Play', [('/play/', 'Quizzes and mind games')])])
    services = panel('/services/', 'Services', [
        col('Explore services', [('/services/', 'All services'), ('/services/#branding', 'Branding & identity'), ('/services/#social', 'Social media creative'),
                                 ('/services/#campaign', 'Campaign creative'), ('/services/#metaads', 'Meta ads management'), ('/services/#webdev', 'Website design & build')], True),
        col('More services', [('/services/#bundle', 'Creative + Meta ads bundle'), ('/services/#branddesign', 'Brand & marketing design')]),
        col('Work with us', [('/clients/', 'Clients'), ('/#faq', 'Pricing and process FAQ'), ('/contact/', 'Contact the studio')])])
    about = panel('/about/', 'About', [
        col('About NMX Labs', [('/about/', 'About us'), ('/clients/', 'Clients'), ('/contact/', 'Contact')], True),
        col('More from NMX Labs', [('/editorial-standards/', 'Editorial standards'), ('/#faq', 'FAQ'), ('/privacy-policy.html', 'Privacy policy'), ('/terms/', 'Terms')])])
    return ('<div class="nav-links"><!--NAV v39-->' + blog + news + learn + services + '<a href="/clients/">Clients</a>' + about
            + '<a href="/contact/">Contact</a>'
            # once a panel is open, moving across the menu swaps panels at once instead of closing and reopening (Apple-style)
            + '<script>(function(){var n=document.currentScript.parentNode,v=n.closest("nav"),t;function h(){if(v)v.style.setProperty("--navh",v.offsetHeight+"px")}n.addEventListener("focusin",h);n.addEventListener("mouseover",function(){h();clearTimeout(t);t=setTimeout(function(){n.classList.add("nx-open")},300)});'
              'n.addEventListener("mouseleave",function(){clearTimeout(t);n.classList.remove("nx-open")})})()</script><!--/NAV--></div>')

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
    tidy_root()
    prune_sitemaps()


# v62 (10 Dec 2026): old upload notes and update zips left in the repository were served publicly on labsnmx.com and
# made the site look unfinished to reviewers. They are deleted on the next build (the publish commit removes them).
OLD_FILES = ['UPLOAD-ME-FIRST.txt', 'CHANGES-v23.md', 'labsnmx-site-update-v34.zip', 'nmx-site-update-v28.zip']

def tidy_root():
    import glob as g
    gone = [f for f in OLD_FILES if os.path.exists(os.path.join(ROOT, f))]
    gone += [os.path.basename(f) for f in g.glob(os.path.join(ROOT, 'README-UPLOAD-v*.txt'))]
    for f in gone: os.remove(os.path.join(ROOT, f))
    if gone: print('Old upload notes removed from the site:', ', '.join(sorted(gone)))


# v62: a page set to noindex never stays in sitemap.xml or sitemap-pages.xml (Search Console flags that as an error).
def prune_sitemaps():
    for name in ('sitemap.xml', 'sitemap-pages.xml'):
        p = os.path.join(ROOT, name)
        if not os.path.exists(p): continue
        s = open(p, encoding='utf-8').read()
        def keep(m):
            loc = re.sub(r'^https://labsnmx\.com', '', m.group(2))
            f = loc.lstrip('/'); f = 'index.html' if not f else (f + 'index.html' if f.endswith('/') else f)
            fp = os.path.join(ROOT, f)
            if not os.path.exists(fp): return m.group(0)
            head = open(fp, encoding='utf-8', errors='replace').read(20000)
            return '' if re.search(r'<meta name="robots" content="[^"]*noindex', head, re.I) else m.group(0)
        out = re.sub(r'([ \t]*<url>\s*<loc>)([^<]+)</loc>.*?</url>\n?', keep, s, flags=re.S)
        if out != s:
            open(p, 'w', encoding='utf-8').write(out); print('Noindex pages taken out of', name)


# v38: Google does not allow its ads on error pages, navigation-only pages, game-play screens or pages that are mostly
# other people's videos. The AdSense script stays everywhere else (it is also how AdSense checks the site).
NO_ADS = ['404.html', 'sitemap/index.html', 'play/index.html', 'videos/index.html', 'saved/index.html',
          'unsubscribe/index.html', 'offline/index.html',
          # v62 (10 Dec 2026, for the AdSense review): no ads on the news summaries or on the pages that sell the studio
          'news/index.html', 'services/index.html', 'about/index.html', 'contact/index.html', 'clients/index.html']
AD_TAG = re.compile(r'[ \t]*<script async\s+src="https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js\?client=ca-pub-\d+"\s+crossorigin="anonymous"></script>\n?')
NOTE = '<!-- No AdSense on this page on purpose: ads go only on our own articles and guides. -->'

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
