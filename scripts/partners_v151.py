"""v151 (29 Dec 2026): pieces made with a brand, and the private preview a brand can check.
content/partners.json says which article was made with whom: {"article-address": {"name", "url", "kind": "access" or "paid", "line"}}. OutreachX in the
Creator writes it when an article is chosen there. This step puts that sentence at the top of the article and marks the links to the brand as sponsored,
as Google asks for links in pieces somebody paid for or gave something for. It works on the finished page, so saving the article again can't lose it,
and taking the entry out takes the label off. /sample/ is one empty page: what it shows comes from the private backend with the link's own key.
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []
LABEL = re.compile(r'\n?[ \t]*<p class="ptn" id="partner-label"[^>]*>.*?</p>', re.S)
WORD = {'paid': 'Sponsored', 'access': 'Partnership'}


def esc(t): return html.escape(str(t or ''), quote=True)


def entries():
    try:
        with open(os.path.join(ROOT, 'content', 'partners.json'), encoding='utf-8') as f: d = json.load(f)
    except FileNotFoundError: return {}
    except Exception as e:
        NOTES.append('content/partners.json can’t be read: ' + str(e)); return None          # leave every label as it is
    return {k: v for k, v in d.items() if re.fullmatch(r'[a-z0-9-]{3,90}', k) and not k.startswith('aff-') and isinstance(v, dict) and str(v.get('name') or '').strip()}


def host(u):
    m = re.match(r'https?://(?:www\.)?([^/?#:]+)', str(u or ''), re.I); return m.group(1).lower() if m else ''


def sentence(p):
    if str(p.get('line') or '').strip(): return re.sub(r'\s+', ' ', str(p['line'])).strip()[:400]
    n = str(p['name']).strip()
    return f'{n} paid for this article.' if p.get('kind') == 'paid' else f'{n} gave us access so we could try it for this article. What we think of it is our own.'


def label(p):
    kind = 'paid' if p.get('kind') == 'paid' else 'access'
    return f'\n  <p class="ptn" id="partner-label" data-ptn="{kind}"><b>{WORD[kind]}</b> {esc(sentence(p))}</p>'


def links(s, h):
    """rel="sponsored" on every link to the brand inside the article; a mark says it was this step, so it can be taken off again"""
    def one(m):
        tag = m.group(0)
        if ' data-ptn' in tag:
            tag = tag.replace(' data-ptn', ''); tag = re.sub(r' rel="([^"]*)"', lambda r: (lambda k: f' rel="{k}"' if k else '')(' '.join(x for x in r.group(1).split() if x != 'sponsored')), tag)
        href = re.search(r'\bhref="([^"]*)"', tag); d = host(html.unescape(href.group(1))) if href else ''
        if not h or not (d == h or d.endswith('.' + h)): return tag
        rel = re.search(r' rel="([^"]*)"', tag); L = (rel.group(1).split() if rel else [])
        if 'sponsored' in L: return tag
        new = ' rel="' + ' '.join(['sponsored'] + L) + '"'
        return (tag.replace(rel.group(0), new) if rel else tag.replace('<a', '<a' + new, 1)).replace('<a', '<a data-ptn', 1)
    a, b = s.find('<article'), s.find('</article>')
    return s if a < 0 or b < 0 else s[:a] + re.sub(r'<a\b[^>]*>', one, s[a:b]) + s[b:]


def labels():
    D = entries()
    if D is None: return 0
    n = 0; missing = set(D)
    for p in sorted(glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html'))):
        slug = os.path.basename(os.path.dirname(p)); e = D.get(slug); missing.discard(slug)
        with open(p, encoding='utf-8', newline='') as f: s = f.read()
        if not e and 'id="partner-label"' not in s and ' data-ptn' not in s: continue
        out = LABEL.sub('', s, count=1)
        if e:
            m = re.search(r'<div class="byline">.*?</div>', out, re.S)                       # right under the names, before anything else
            if not m: NOTES.append(slug + ': no place for the partner label'); continue
            out = out[:m.end()] + label(e) + out[m.end():]
        out = links(out, host(e.get('url')) if e else '')
        if out != s:
            with open(p, 'w', encoding='utf-8', newline='') as f: f.write(out)
            WRITTEN.append(os.path.relpath(p, ROOT).replace(os.sep, '/')); n += 1
    if n: NOTES.append(f'{n} article(s): partner label brought up to date')
    if missing: NOTES.append('label waiting for its article: ' + ', '.join(sorted(missing)))
    return n


# /first-look/ is where people read an article before it is out. WhatsApp and mail programs show the name, the sentence and the picture below beside the link, and never the
# article's own title: that stands only on the page, behind the key. /sample/ stays for the links that went out before 2 January 2027.
SAMPLE = '''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Your first look | NMX Labs</title>
<meta name="description" content="How the article will look on our website, before it’s out.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="NMX Labs">
<meta property="og:title" content="Your first look">
<meta property="og:description" content="How the article will look on our website, before it’s out.">
<meta property="og:url" content="https://labsnmx.com/first-look/">
<meta property="og:image" content="https://labsnmx.com/assets/first-look.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="NMX Labs: you’re reading it first">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="referrer" content="no-referrer">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png?v=2">
%(fonts)s
%(css)s
<link rel="stylesheet" href="/assets/affiliate.css?v=167">
<link rel="stylesheet" href="/assets/sample.css?v=167">
</head>
<body class="smp" data-api="%(api)s">
<header class="smp-top wrap"><img src="/assets/logo.png" alt="NMX Labs" height="22"><button type="button" class="smp-pdf" id="smpPdf" hidden>Save as PDF</button></header>
<main class="wrap" id="smp" aria-live="polite"><p class="smp-wait" role="status">Opening it…</p></main>
<template id="site">%(site)s</template>
<noscript><p class="wrap">This page needs JavaScript. Answer our message and we’ll send it as a PDF.</p></noscript>
<script src="/assets/affiliate.js?v=167"></script>
<script src="/assets/changes.js?v=167"></script>
<script src="/assets/sample.js?v=167"></script>
<script src="/assets/watch.js?v=170"></script>
</body>
</html>
'''


def sample(site=None):
    """site: what scripts/firstlook_v167.py takes from the newest finished article: style sheets, menu, footer. Called by that step, after everything else"""
    if site is None: return 0
    try:
        with open(os.path.join(ROOT, 'dashboard', 'gate.js'), encoding='utf-8') as f: api = re.search(r"https://script\.google\.com/macros/s/[\w-]+/exec", f.read()).group(0)
        with open(os.path.join(ROOT, 'blog', 'index.html'), encoding='utf-8') as f: b = f.read()
    except Exception as e: NOTES.append('sample page left as it is: ' + str(e)); return 0
    fonts = '\n'.join(dict.fromkeys(re.findall(r'<link rel="preconnect"[^>]*>', b) + re.findall(r'<link[^>]*fonts\.googleapis\.com/css[^>]*>', b)))
    page = SAMPLE % {'fonts': site.get('fonts') or fonts, 'api': esc(api), 'css': site['css'], 'site': site['site']}; n = 0
    for d in ('first-look', 'sample'):
        p = os.path.join(ROOT, d, 'index.html')
        try:
            with open(p, encoding='utf-8') as f: old = f.read()
        except OSError: old = ''
        if old == page: continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='\n') as f: f.write(page)
        WRITTEN.append(d + '/index.html'); n += 1
    return n


def run():
    WRITTEN[:] = []; NOTES[:] = []; labels()
