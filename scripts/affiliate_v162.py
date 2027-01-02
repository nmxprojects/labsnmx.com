"""v167 (2 Jan 2027): the affiliate page and a brand's box in articles and lessons. Nothing about it stands at the start of a piece any more: the box carries the word
"Affiliate", and right under it stands what we get. Only links after the box are paid ones, so nobody presses one before having been told.
content/partners.json also holds the brands that pay us a share of a sale: {"aff-<brand>": {"name", "url", "live", "link", "code", "gives", "until", "what", "tried",
"logo" (a small picture as a data address), "bh", "bs" (the two lines of its box), "box", "bg", "ink", "shopify", "products": [...], "lessons": {...}}}.
The Affiliate section of the Creator and the dashboard writes it; nothing about a brand that hasn't said yes is ever in this file, and what a brand pays us never is.

  page()   /affiliate/ exists only while at least one brand is switched on, and so do its links in the footer and the sitemap. Until then the address answers 404.
           /dashboard/affiliate/ is the same page for the owner alone: it opens after his sign-in and gets its brands from the private sheet.
  card()   the box: the shape of our newsletter box, the brand's logo and colours, two lines at the most, and one of our cartoons (/assets/mascots/) looking over it.
  cards()  a normal link to a live brand in the text of an article, after the box, carries our address and rel="sponsored"; the brand's box stands after the part that brings
           it up. A piece without the box says "(affiliate link, it keeps us going)" beside its first paid link instead. <aside class="prd" data-prd="brand/product"></aside> puts the box in one place instead ("brand/shop" is the brand itself,
           "brand/none" means no box); data-h and data-s are the two lines written for this article, data-c is a cartoon chosen for it. When a brand is taken off, all of it goes.
Every line of markup is the same as in assets/affiliate.js; t/shelf.py compares the two.
"""
import base64, datetime, glob, hashlib, html, json, os, re, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []
MON = 'January February March April May June July August September October November December'.split()
CSS, JS = '<link rel="stylesheet" href="/assets/affiliate.css?v=167">', '<script src="/assets/affiliate.js?v=167" defer></script>'


def e(t): return html.escape(str('' if t is None else t), quote=True)
def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8', newline='') as f: return f.read()
def write(p, s):
    a = os.path.join(ROOT, p)
    try:
        if read(p) == s: return False
    except OSError: pass
    os.makedirs(os.path.dirname(a), exist_ok=True)
    with open(a, 'w', encoding='utf-8', newline='\n') as f: f.write(s)
    WRITTEN.append(p); return True
def day(d):
    m = re.match(r'(\d{4})-(\d\d)-(\d\d)', str(d or '')); return f'{int(m[3])} {MON[int(m[2]) - 1]} {m[1]}' if m else ''
def today(): return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5.5)).strftime('%Y-%m-%d')
def host(u):
    m = re.match(r'https?://(?:www\.)?([^/?#:]+)', str(u or ''), re.I); return m[1].lower() if m else ''
def col(c, d): return c if re.fullmatch(r'#[0-9a-fA-F]{6}', str(c or '')) else d
def gift(b): g = str(b.get('gives') or '').strip(); return g + ' off' if re.fullmatch(r'(?:flat\s+)?(?:[₹$€£]\s?[\d.,]+|[\d.,]+\s?%)', g, re.I) else g
def on(b): return not b.get('until') or b['until'] >= today()


def brands():
    """every affiliate brand in the file, live or not, with its id"""
    try: D = json.loads(read('content/partners.json'))
    except OSError: return {}
    except Exception as x:
        NOTES.append('content/partners.json can’t be read: ' + str(x)); return None
    out = {}
    for k, v in D.items():
        m = re.fullmatch(r'aff-([a-z0-9-]{2,80})', k)
        if m and isinstance(v, dict) and str(v.get('name') or '').strip() and re.match(r'https://', str(v.get('url') or '')): out[m[1]] = dict(v, id=m[1])
    return out


# ---- the address that counts for us: the same steps as in assets/affiliate.js
def plain(u):
    u = str(u or ''); m = re.match(r'(https?://[^/]+)/discount/[^?#/]+(?:\?(?:.*&)?redirect=([^&#]+))?', u, re.I)
    return (m[1] + (urllib.parse.unquote(m[2]) if m[2] else '/')) if m else u
def way(b):
    l = str(b.get('link') or '').strip()
    if not l: return 'discount' if b.get('code') and b.get('shopify') and on(b) else ''
    if host(l) != host(b['url']): return 'one'
    if re.search(r'/discount/([^?#/]+)', l, re.I): return 'discount'
    return 'end' if re.search(r'\?([^#]+)', l) else 'one'
def strip(b, u):
    u = plain(u)
    return re.sub('[?&]' + re.escape(re.search(r'\?([^#]+)', b['link'])[1]) + r'(?=$|[&#])', '', u, count=1) if way(b) == 'end' else u
def buy(b, u=''):
    u, w = strip(b, u or b['url']), way(b)
    if w == 'one': return b['link']
    if w == 'end':
        a, h = (u.split('#', 1) + [None])[:2]; return a + ('&' if '?' in a else '?') + re.search(r'\?([^#]+)', b['link'])[1] + ('#' + h if h is not None else '')
    if w == 'discount':
        m = re.match(r'(https?://[^/]+)(/.*)?$', u, re.I); c = re.search(r'/discount/([^?#/]+)', b.get('link') or '', re.I); c = c[1] if c else urllib.parse.quote(b['code'], safe="!~*'()")
        return m[1] + '/discount/' + c + ('?redirect=' + urllib.parse.quote(m[2], safe="/!~*'()") if m[2] and m[2] != '/' else '')
    return u


# ---- the drawing
def cast():
    try: L = json.loads(read('assets/mascots/cast.json')).get('cast') or []
    except Exception: L = []
    return [u for u in L if not re.search(r'-xmas\.', u, re.I)]
def nick(u): return re.sub(r'^.*/|\.\w+$', '', u)
def who(k, c=''):
    """the same cartoon for the same article, another one for the next"""
    L = cast(); f = next((u for u in L if c and nick(u) == c), ''); n = 0
    if c == 'none' or f or not L: return f
    for x in k: n = (n * 31 + ord(x)) % 9973
    return L[n % len(L)]
def short(d): x = day(d).split(' '); return x[0] + ' ' + x[1][:3] if len(x) > 1 else ''
def fits(t, n): t = re.sub(r'\s+', ' ', str(t or '')).strip(); return t if len(t) <= n else ''
def light(c): return (int(c[1:3], 16) * 299 + int(c[3:5], 16) * 587 + int(c[5:7], 16) * 114) / 1000
LOOK = {'pal': r'(?i:brand|soft|dark|white|#[0-9a-f]{6}-#[0-9a-f]{6})', 'c': r'(?i:[a-z0-9_-]{1,60})', 'side': 'left|right', 'w': 'full|small', 'line': '[0-6]', 'round': '[0-9]|[1-3][0-9]'}
def look(*a):
    """how the box looks: b['look'] for the brand, data-l for one article, the same words as in assets/affiliate.js"""
    o = {}
    for t in a:
        for x in str(t or '').split(';'):
            k, _, v = x.partition(':')
            if k in LOOK and re.fullmatch(LOOK[k], v): o[k] = v
    return o
def mix(c, k): return '#' + ''.join('%02x' % int(v + (255 - v) * k + .5) for v in (int(c[i:i + 2], 16) for i in (1, 3, 5)))
def colours(b, l=''):
    o = look(b.get('look'), l); f, i, p = col(b.get('bg'), '#e4e7f2'), col(b.get('ink'), '#000f52'), o.get('pal', 'brand'); n = o.get('line') or ('2' if p == 'white' else '0')
    if p == 'dark': f, i = i, f
    if p == 'soft': f = mix(f, .55)
    if p == 'white': f = '#ffffff'
    if p[0] == '#': f, i = p[:7].lower(), p[8:].lower()
    return (f"--sf:{f};--si:{i};--sw:{'#ffffff' if light(i) < 150 else '#111110'}" + (f';--sb:{n}px' if n != '0' else '') + (f";--sr:{o['round']}px" if o.get('round', '20') != '20' else '')
            + (';--sx:520px' if o.get('w') == 'small' else '') + (';--kl:auto;--kr:28px' if o.get('side') == 'right' else '') + (';--kp:0px' if o.get('c') == 'none' else '')
            + (f";--sc:#ffffff;--lb:{col(b.get('bg'), '#e4e7f2')};--lp:5px 10px;--lr:10px" if light(f) < 120 else f';--sc:{mix(i, .92)}' if light(f) > 246 else ''))
PIC = re.compile(r'/assets/[\w/.-]+\.(?:webp|png|jpe?g)(?:\?v=\w+)?')
def logo(b, c): return f'<img class="{c}" src="{e(b["logo"])}" alt="{e(b["name"])}" decoding="async">' if PIC.fullmatch(str(b.get('logo') or '')) else ''
def pictures(B):
    """the logo arrives inside partners.json. Here it becomes a file of its own, and leaves with the brand"""
    keep = set()
    for b in B.values():
        for k in ('logo',):
            m = re.fullmatch(r'data:image/(webp|png|jpeg);base64,([A-Za-z0-9+/=]+)', str(b.get(k) or ''))
            if not m: continue
            try: d = base64.b64decode(m[2])
            except Exception: b[k] = ''; continue
            f = f'assets/affiliate/{b["id"]}-{k}.{m[1].replace("jpeg", "jpg")}'; a = os.path.join(ROOT, f)
            if not b.get('live') or len(d) > 200000: b[k] = ''; continue
            keep.add(f); b[k] = f'/{f}?v={hashlib.md5(d).hexdigest()[:8]}'
            if not (os.path.exists(a) and open(a, 'rb').read() == d): os.makedirs(os.path.dirname(a), exist_ok=True); open(a, 'wb').write(d); WRITTEN.append(f)
    for a in glob.glob(os.path.join(ROOT, 'assets', 'affiliate', '*-*.*')):
        f = os.path.relpath(a, ROOT).replace(os.sep, '/')
        if f not in keep: os.remove(a); WRITTEN.append(f)
def out(b, i, u=''): return f'href="{e(buy(b, u))}" target="_blank" rel="sponsored noopener" data-aff="{e(b["id"] + "|" + i)}"'
def card(b, i, o=None):
    o = o or {}; shop = i == 'shop'; p = {'id': 'shop', 'name': b['name'], 'url': b['url']} if shop else next((x for x in b.get('products') or [] if x.get('id') == i), None)
    if not p: return ''
    m = who((o.get('k') or '') + b['id'], o.get('c') or look(b.get('look'), o.get('l')).get('c') or ''); h = fits(o.get('h'), 48) or (shop and fits(b.get('bh'), 48)) or p['name']; c = b.get('code') and on(b)
    w = fits(o.get('s'), 72) or (fits(b.get('bs'), 72) or fits(b.get('what'), 72) if shop else fits(p['price'] + (' on ' + day(p['on']) if p.get('on') else '') if p.get('price') else p.get('what'), 72))
    t = 'until ' + short(b['until']) if c and b.get('until') else ''; a = out(b, p['id'], p.get('url')); n = e(b['name'])
    return ((f'<img class="prd-k" src="{e(m)}" alt="" loading="lazy" decoding="async">' if m else '') + '<div class="prd-b"><div class="prd-t">' + (logo(b, 'prd-l') or f'<span class="prd-m">{n}</span>') + f'<span class="prd-g">Affiliate</span></div><p class="prd-h">{e(h)}</p>'
            + (f'<p class="prd-s">{e(w)}</p>' if w else '') + '<div class="prd-f">'
            + (f'<button type="button" class="prd-c" data-code="{e(b["code"])}" data-brand="{e(b["id"])}"><strong>{e(b["code"])}</strong><span>{e(gift(b) or "our code")}{"<i> " + e(t) + "</i>" if t else ""}</span><em data-say aria-live="polite">Copy</em></button>' if c else f'<a class="prd-c" tabindex="-1" aria-hidden="true" {a}>{e(host(p["url"]))}</a>')
            + f'<a class="prd-a" {a}>Visit<span> {n}</span></a></div></div>')
def shelf(b, used=()):
    return (f'<section class="af-i" id="{e(b["id"])}" aria-label="{e(b["name"])}">\n<aside class="prd" style="{colours(b)}">{card(b, "shop", {"k": "page"})}</aside>\n<div class="af-u">' + (f'<p>{e(b["what"])}</p>' if b.get('what') else '') + (f'<p>{e(b["tried"])}</p>' if b.get('tried') else '')
            + ('<p>We wrote about it:</p><ul class="af-a">' + ''.join(f'<li><a href="{e(u["path"])}">' + (f'<img src="{e(u["pic"])}" alt="" loading="lazy" decoding="async">' if u.get('pic') else '') + f'<span>{e(u["title"])}</span></a></li>' for u in used[:3]) + '</ul>' if used else '') + '</div>\n</section>')


# ---------------------------------------------------------------- the page
TITLE, DESC = 'Affiliate links and codes', 'The brands behind our affiliate links and codes: what you save, what reaches us, and what no brand can buy.'
MAIL = 'mailto:nmxprojects@gmail.com?subject=Our%20product%20on%20your%20affiliate%20page'

def body(L, used):
    shelves = '<div class="afp-s" id="afBrands">\n' + '\n'.join(shelf(b, used.get(b['id'], [])) for b in L) + '\n</div>'
    return f'''<main class="wrap af">
<header class="af-top">
<div><p class="crumbs"><a href="/">Home</a> / Affiliate</p>
<h1>Shop here, keep us going</h1>
<p class="lead">We write about products anyway. Some of them come with a link or a code of ours. Shop through it, and a slice of the order keeps NMX Labs going, font arguments included. It costs you nothing extra, and with a code you pay less.</p></div>
<div class="rc" role="img" aria-label="An example receipt. Face toner 599 rupees, our code takes off 60, you pay 539. The brand gives us a small part of the 539. Extra for you: 0."><div aria-hidden="true">
<h2>An example</h2>
<dl><div><dt>Face toner</dt><dd>₹599</dd></div><div><dt>Our code</dt><dd>−₹60</dd></div><div class="t"><dt>You pay</dt><dd>₹539</dd></div>
<div class="g"><dt>Brand to us</dt><dd class="w">a small part of the ₹539</dd></div><div><dt>Extra for you</dt><dd>₹0</dd></div></dl>
<p>Thank you for reading</p></div></div>
</header>
{shelves}
<section class="afp-r" aria-labelledby="afp-r"><h2 class="af-h" id="afp-r">What a brand can’t buy</h2>
<dl><div><dt>What we write</dt><dd>It can check facts such as prices before we publish. It can’t change what we think of the product.</dd></div>
<div><dt>A kind word</dt><dd>If something disappointed us, the article says so, code or no code. If we haven’t tried it, we say that too.</dd></div>
<div><dt>A quiet link</dt><dd>A box that keeps us going says Affiliate on it, and right below what that means. A link that stands alone says so beside it. Our <a href="/editorial-standards/">editorial standards</a> hold for these pieces as well.</dd></div>
<div><dt>Our word for its promises</dt><dd>When a brand says what its product does, we tell you that it’s the brand talking.</dd></div></dl></section>
<section class="afp-b" aria-labelledby="afp-b"><div><h2 class="af-h" id="afp-b">You make something our readers could use?</h2><p>Tell us what it is, where people can buy it, and what a reader would get with your code.</p></div>
<div><p>If it fits what we write about, we look at it properly first. Then you give us a code or a link, and you pay only when somebody buys with it.</p><p><a class="go" href="{MAIL}">Write to us</a></p></div></section>
</main>'''


def shell(url, title, robots, main):
    s = read('editorial-standards/index.html')
    s = re.sub(r'<title>[\s\S]*?</title>', f'<title>{title} | NMX Labs</title>', s, count=1)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + e(DESC), s, count=1); s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1] + e(DESC), s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + title + ' | NMX Labs', s, count=1)
    s = re.sub(r'(<meta name="robots" content=")[^"]*', lambda m: m[1] + robots, s, count=1)
    s = s.replace('https://labsnmx.com/editorial-standards/', url).replace('<link rel="stylesheet" href="/assets/site.css">', '<link rel="stylesheet" href="/assets/site.css">\n' + CSS + '\n' + JS, 1)
    s = re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>\n?', '', s)
    a, z = s.index('<main'), s.rindex('</main>') + 7; s = s[:a] + main + s[z:]
    assert s.count('<main') == 1 and '/assets/affiliate.css' in s
    return s

def live():
    """is the page open to readers? build.py and sync_chrome.py ask before they link to it"""
    return any(b.get('live') for b in (brands() or {}).values())

def page(L, used):
    p = os.path.join(ROOT, 'affiliate', 'index.html')
    if L: write('affiliate/index.html', shell('https://labsnmx.com/affiliate/', TITLE, 'index, follow, max-image-preview:large', body(L, used)))
    elif os.path.exists(p):
        os.remove(p); WRITTEN.append('affiliate/index.html'); NOTES.append('the affiliate page is off the site')
        if not os.listdir(os.path.dirname(p)): os.rmdir(os.path.dirname(p))
    private()

def private():
    """the owner's own view, at /dashboard/affiliate/: the same page without counting, ads or cookies, empty until he has signed in"""
    s = shell('https://labsnmx.com/dashboard/affiliate/', 'Affiliate page, only for you', 'noindex, nofollow, noarchive', body([], {}).replace('<main class="wrap af">', '<main class="wrap af" id="afPage" hidden>', 1))
    s = re.sub(r'<!-- Meta Pixel Code -->[\s\S]*?<!-- End Meta Pixel Code -->\n?', '', s)
    s = re.sub(r'<script\b[^>]*\bsrc="[^"]*(?:googletagmanager|adsbygoogle|/assets/nmx\.js|cookie-consent)[^"]*"[^>]*></script>\n?', '', s); s = re.sub(r'<script>window\.dataLayer=[\s\S]*?</script>\n?|<!-- NMX consent mode[\s\S]*?-->\n?|<meta name="google-adsense-account"[^>]*>\n?', '', s)
    s = re.sub(r'<!--NAV v39-->[\s\S]*?<!--/NAV-->', '<a href="/blog/">Blog</a><a href="/news/">News</a><a href="/learn/">Learn</a><a href="/services/">Services</a><a href="/clients/">Clients</a><a href="/about/">About</a><a href="/contact/">Contact</a>', s, count=1)
    by = '<li><a href="/editorial-standards/">Editorial standards</a></li>'; foot = re.sub(r'<li><a href="/affiliate/">[^<]*</a></li>', '', read('scripts/partials/footer.html').strip()).replace(by, by + '<li><a href="/dashboard/affiliate/">Affiliate links and codes</a></li>', 1); s = re.sub(r'<footer class="site-footer[\s\S]*?</footer>', lambda _: foot, s, count=1)
    s = s.replace('</body>', '<script src="/dashboard/gate.js?v=1"></script>\n<script src="/dashboard/affiliate/view.js?v=167" defer></script>\n</body>', 1)
    assert 'view.js' in s and 'gtag(' not in s and 'fbq(' not in s and 'adsbygoogle' not in s
    write('dashboard/affiliate/index.html', s)


# ---------------------------------------------------------------- inside the pieces
SLOT = re.compile(r'<aside class="prd"[^>]*?data-prd="([a-z0-9-]+)/([a-z0-9-]+)"[^>]*>[\s\S]*?</aside>')
AUTO = re.compile(r'<aside class="prd" data-prd="[^"]*" data-auto[^>]*>[\s\S]*?</aside>\n?')
LABEL = re.compile(r'\n?[ \t]*<p class="ptn" id="affiliate-label">[\s\S]*?</p>|<p class="prd-n">[\s\S]*?</p>\n?| <small class="prd-w">[\s\S]*?</small>')          # the line above the text was there until 2 January 2027
HEAD = re.compile(r'\n?<link rel="stylesheet" href="/assets/affiliate\.css\?v=\d+">\n?<script src="/assets/affiliate\.js\?v=\d+" defer></script>')

SRC = re.compile(r'<p class="sources">[\s\S]*?</p>|<li id="note-\d+">[\s\S]*?</li>|<blockquote class="source-quote">[\s\S]*?</blockquote>|<(?:cite|figcaption)\b[\s\S]*?</(?:cite|figcaption)>')
def note(b): return '<p class="prd-n">A slice of every order from this box keeps NMX Labs going, font arguments included. It costs you nothing extra.</p>'
WORD = ' <small class="prd-w">(affiliate link, it keeps us going)</small>'
def counts(b): return bool(way(b) or (b.get('code') and on(b)))

def inline(html_, B, got):
    """links in the text itself. The post says https://brand/ and nothing else; while the brand is live the link carries our address, and data-to keeps the one it had"""
    def link(m):
        t = m[0]; h = re.search(r'\bhref="([^"]*)"', t)
        if not h or ' class="' in t: return t
        to = re.search(r' data-to="([^"]*)"', t); u = html.unescape(to[1] if to else h[1]); r = re.search(r' rel="([^"]*)"', t); R = r[1].split() if r else []; was = ' data-aff="' in t
        b = next((x for x in B.values() if host(u) and (host(u) == host(x['url']) or host(u).endswith('.' + host(x['url'])) or u == x.get('link'))), None)
        if not b: return t
        u = b['url'] if u == b.get('link') and host(u) != host(b['url']) else strip(b, u)
        n, w = u, way(b); home = urllib.parse.urlsplit(u).path.rstrip('/') in ('', urllib.parse.urlsplit(b['url']).path.rstrip('/'))
        paid = b.get('live') and counts(b) and (w != 'one' or home)
        if paid: n = buy(b, u); got.setdefault(b['id'], []).append('text')
        elif not was and html.unescape(h[1]) == u: return t
        R = (['sponsored'] if paid else []) + [x for x in R if x != 'sponsored']
        t = re.sub(r' data-(?:aff|to)="[^"]*"', '', t); t = t.replace(h[0], f'href="{e(n)}"', 1); t = re.sub(r' rel="[^"]*"', '', t)
        return t[:-1] + (f' rel="{" ".join(R)}"' if R else '') + (f' data-aff="{e(b["id"])}|text"' + (f' data-to="{e(u)}"' if n != u else '') if paid else '') + '>'
    keep = []; html_ = SRC.sub(lambda m: keep.append(m[0]) or f'\x00{len(keep) - 1}\x00', html_)
    return re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m[1])], re.sub(r'<a\b[^>]*>', link, html_))

def lead(h, L):
    """the first link to the brand, not one in the opening if it comes up again later"""
    f = re.search(r'<h2 id="(?!kt"|faq"|notes")', h); f = f.start() if f else -1; return next((x for x in L if x > f), L[0])
def spot(h, L):
    """after the part in which it stands"""
    i = lead(h, L); r = re.search(r'<h2\b|<section\b', h[i:]); p = h.find('</p>', i)
    return i + r.start() if r else p + 4 if p > -1 else len(h)

def quiet(x, k):
    """the links to this brand in x are ordinary ones again"""
    def one(m):
        t = m[0]; to = re.search(r' data-to="([^"]*)"', t)
        if to: t = re.sub(r'\bhref="[^"]*"', lambda _: f'href="{to[1]}"', t, count=1)
        return re.sub(r' rel="sponsored ?([^"]*)"', lambda r: f' rel="{r[1]}"' if r[1] else '', re.sub(r' data-(?:aff|to)="[^"]*"', '', t))
    return re.sub(r'<a\b[^>]* data-aff="' + re.escape(k) + r'\|text"[^>]*>', one, x)

def face(s):
    """the small cover of an article, if it has one of its own"""
    m = re.search(r'<meta property="og:image" content="https://labsnmx\.com(/assets/[^"?]+)\.(?:jpe?g|png|webp)', s)
    return next((m[1] + x for x in ('-640.webp', '.jpg', '.webp', '.png') if os.path.exists(os.path.join(ROOT, (m[1] + x).lstrip('/')))), '') if m else ''
def when(s): m = re.search(r'"datePublished":\s*"([^"]+)"', s); return m[1] if m else ''

def cards(B):
    """the finished articles and lessons. Gives back where each brand stands: {brand: [{path, title, products}]}"""
    used = {}
    for p in sorted(glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html')) + glob.glob(os.path.join(ROOT, 'learn', '*', 'index.html'))):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        with open(p, encoding='utf-8', newline='') as f: s = f.read()
        slug = rel.split('/')[1]; add = [(b['id'], i) for b in B.values() if b.get('live') for i in ((b.get('lessons') or {}).get(slug) or [])] if rel.startswith('learn/') else []
        if 'data-prd=' not in s and not add and 'id="affiliate-label"' not in s and 'class="prd-' not in s and not any(host(b['url']) in s for b in B.values()): continue
        path, got = '/' + rel[:-10], {}
        t = AUTO.sub('', s)
        if add:                                                                           # before the lesson's sources, or at its end
            k = next((x for x in (t.find('<section class="sl-src"'), t.find('<nav class="lesson-nav"'), t.rfind('</main>')) if x > -1), -1)
            if k > -1: t = t[:k] + ''.join(f'<aside class="prd" data-prd="{b}/{i}" data-auto></aside>\n' for b, i in add) + t[k:]
        W = lambda t: ''.join(m[0] for m in re.finditer(r' data-[hscl]="[^"]*"', t))
        t = SLOT.sub(lambda m: f'<aside class="prd" data-prd="{m[1].lower()}/{m[2].lower()}"' + (' data-auto' if ' data-auto' in m[0].split('>')[0] else '') + W(m[0].split('>')[0]) + '></aside>', HEAD.sub('', LABEL.sub('', t)))
        a, z = t.find('<article'), t.rfind('</article>')
        if a > -1 and z > a:
            x = inline(t[a:z], B, got)
            for k in list(got):                                                          # one box for each brand the text links to, unless the article says where it stands
                at = [m.start() for m in re.finditer(r'<a\b[^>]* data-aff="' + re.escape(k) + r'\|text"', x)]
                if f'data-prd="{k}/none"' in t or B[k].get('box') == 'off' and f'data-prd="{k}/' not in t:          # no box: the word stands beside the link, and the ones before it earn nothing
                    i = lead(x, at); j = x.find('</a>', i) + 4; x = quiet(x[:i], k) + x[i:j] + WORD + x[j:]; continue
                if f'data-prd="{k}/' not in t: i = spot(x, at); x = x[:i] + f'<aside class="prd" data-prd="{k}/shop" data-auto></aside>\n' + x[i:]
                i = x.find(f'data-prd="{k}/'); i = x.rfind('<aside', 0, i); x = quiet(x[:i], k) + x[i:] if i > -1 else x
            t = t[:a] + x + t[z:]
        def fill(m):
            b, i = m[1].lower(), m[2].lower(); x = B.get(b); h = m[0].split('>')[0]; o = {k: html.unescape(v) for k, v in re.findall(r' data-([hscl])="([^"]*)"', h)}; o['k'] = slug; c = card(x, i, o) if x and x.get('live') else ''
            if c: got.setdefault(b, []).append(i)
            return h + (f' style="{colours(x, o.get("l", ""))}" aria-label="Affiliate link"' if c else '') + f'>{c}</aside>' + ('\n' + note(x) + '\n' if c else '')
        out_ = SLOT.sub(fill, t)
        if got:
            out_ = out_.replace('</head>', '\n' + CSS + '\n' + JS + '</head>', 1) if '/assets/affiliate.css' not in out_ else out_
            t = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', out_); t = html.unescape(re.sub(r'<[^>]+>', '', t[1])).strip() if t else path
            for k, v in got.items(): used.setdefault(k, []).append({'path': path, 'title': t, 'products': list(dict.fromkeys(v)), 'pic': face(s), 'at': when(s)})
        if out_ != s:
            with open(p, 'w', encoding='utf-8', newline='') as f: f.write(out_)
            WRITTEN.append(rel)
    for k in used: used[k].sort(key=lambda u: (u['path'].startswith('/blog/'), u.pop('at')), reverse=True)          # articles before lessons, the newest first
    return used


def standards(L):
    """the sentence about money on /editorial-standards/ has to be true on the day the first brand pays"""
    s = read('editorial-standards/index.html'); a = 'So far no brand has paid to be featured here.'; b = 'With some brands, a slice of the order comes to us when a reader buys through their box or link, and each of these says “Affiliate”. They’re all on our <a href="/affiliate/">affiliate page</a>. No brand has paid to be featured.'
    n = s.replace(a, b) if L else s.replace(b, a)
    if n != s: write('editorial-standards/index.html', n)


def about(L, used):
    """for the dashboard: the lessons a product can stand in, and the articles that name a live brand without a card for it"""
    les, men = [], {}
    for p in sorted(glob.glob(os.path.join(ROOT, 'learn', '*', 'index.html'))):
        with open(p, encoding='utf-8') as f: s = f.read()
        t = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', s)
        if t and 'http-equiv="refresh"' not in s and re.search(r'<main[^>]*>[\s\S]*?</header>', s): les.append([os.path.basename(os.path.dirname(p)), html.unescape(re.sub(r'<[^>]+>', '', t[1])).strip()])
    if L:
        for p in sorted(glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html'))):
            with open(p, encoding='utf-8') as f: s = f.read()
            a, z = s.find('<article'), s.rfind('</article>')
            if a < 0 or z < a: continue
            path = '/blog/' + os.path.basename(os.path.dirname(p)) + '/'; x = s[a:z]; words = html.unescape(re.sub(r'<[^>]+>', ' ', x)); t = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', x)
            for b in L:
                if any(u['path'] == path for u in used.get(b['id'], [])) or not (host(b['url']) in x or re.search(r'\b' + re.escape(b['name']) + r'\b', words)): continue
                men.setdefault(b['id'], []).append([path, html.unescape(re.sub(r'<[^>]+>', '', t[1])).strip() if t else path])
    posts = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html'))):
        with open(p, encoding='utf-8') as f: s = f.read()
        a, z = s.find('<article'), s.rfind('</article>'); t = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', s)
        if a < 0 or z < a or 'http-equiv="refresh"' in s: continue
        x = SLOT.sub('', SRC.sub('', s[a:z])); H = [host(html.unescape(u)) for t0 in re.findall(r'<a\b[^>]*>', x) if ' class="' not in t0 for u in re.findall(r' (?:data-to|href)="(https?:[^"]*)"', t0)]
        posts.append(['/blog/' + os.path.basename(os.path.dirname(p)) + '/', html.unescape(re.sub(r'<[^>]+>', '', t[1])).strip() if t else '', sorted(set(h for h in H if h and not h.endswith('labsnmx.com'))), face(s)])
    return les, men, posts


def run():
    WRITTEN[:] = []; NOTES[:] = []; B = brands()
    if B is None: return
    pictures(B)
    L = sorted((b for b in B.values() if b.get('live')), key=lambda b: str(b.get('since') or ''), reverse=True); used = cards(B); standards(L); page(L, used)
    les, men, posts = about(L, used); write('dashboard/affiliate.json', json.dumps({'live': [b['id'] for b in L], 'used': used, 'mentions': men, 'lessons': les, 'posts': posts}, ensure_ascii=False, separators=(',', ':')) + '\n')
    if L: NOTES.append(f'{len(L)} brand(s) on the affiliate page, in {sum(len(v) for v in used.values())} piece(s)')


if __name__ == '__main__': run(); print(WRITTEN, NOTES)
