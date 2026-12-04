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


def main():
    foot = partial(); n = 0
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
        if rel.startswith(SKIP) or '/amp/' in rel or rel.startswith('amp/'): continue
        if sync(f, foot): n += 1
    print('footer synced on', n, 'pages')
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
