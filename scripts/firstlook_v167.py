"""v167 (2 Jan 2027): /first-look/ shows an article exactly as it will look on the website. So the page takes its style sheets, its menu and its footer from the newest finished
article, at every build, after all other steps. Scripts, counters and advertising stay out. The article itself never stands in the repo: assets/sample.js gets it with the key in the link."""
import glob, os, re
import partners_v151

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []


def newest():
    L = []
    for p in glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html')):
        with open(p, encoding='utf-8') as f: s = f.read()
        m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', s)
        if m and '<article id="article"' in s and 'class="site-footer' in s and 'noindex' not in s[:s.find('<body')]: L.append((m.group(1), p, s))
    return max(L)[2] if L else None


def piece(s, a, b):
    i = s.find(a); j = s.find(b, i)
    return s[i:j + len(b)] if i > -1 and j > -1 else ''


def run():
    WRITTEN[:] = []; NOTES[:] = []; s = newest()
    if not s: NOTES.append('first-look page left as it is: no finished article to take menu and footer from'); return
    i = s.find('<body'); head, body = s[:i], s[i:]; css, fonts = [], []
    for t in re.findall(r'<link\b[^>]*>', head):
        if 'fonts.g' in t: fonts.append(t)
        elif 'rel="stylesheet"' in t and 'href="/assets/' in t and '/affiliate.css' not in t: css.append(t)
    for name, by in (('engage.css', 'engage.js'), ('blog-bento.css', 'blog-bento.js')):                # these two are added by a script on the real page
        try:
            with open(os.path.join(ROOT, 'assets', by), encoding='utf-8') as f: v = re.search(re.escape(name) + r'(\?v=[\w.]+)', f.read())
            if not any('/' + name in c for c in css): css.append(f'<link rel="stylesheet" href="/assets/{name}{v.group(1) if v else ""}">')
        except OSError: pass
    m = body.find('<main'); top = body[body.find('<nav class="site-nav"'):m]; end = piece(body, '<div class="player"', '</button></div>') + piece(body, '<footer class="site-footer', '</footer>'); ai = re.search(r'<span class="ai-how">.*?</span>', body, re.S)
    if 'site-nav' not in top or 'site-footer' not in end or not css: NOTES.append('first-look page left as it is: menu or footer not found'); return
    clean = lambda x: re.sub(r'<!--.*?-->', '', re.sub(r'<(script|noscript|template)\b.*?</\1>', '', x, flags=re.S), flags=re.S).strip()
    lk = re.sub(r' data-slug="[^"]*"', '', piece(body, '<section class="likes likes--end"', '</section>'))
    site = f'<div data-part="top">{clean(top)}</div><div data-part="end">{clean(end)}</div><div data-part="ai">{ai.group(0) if ai else ""}</div><div data-part="likes">{clean(lk)}</div>'
    partners_v151.WRITTEN[:] = []; partners_v151.NOTES[:] = []
    partners_v151.sample({'css': '\n'.join(css), 'site': site.replace('\r', ''), 'fonts': '\n'.join(dict.fromkeys(fonts))}); WRITTEN.extend(partners_v151.WRITTEN); NOTES.extend(partners_v151.NOTES)


if __name__ == '__main__': run(); print(len(WRITTEN), NOTES)
