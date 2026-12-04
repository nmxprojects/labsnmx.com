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


if __name__ == '__main__':
    main()
