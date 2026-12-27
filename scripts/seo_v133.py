"""v133: the last look over every finished page before search engines see it. Runs on every build; safe to run any number of times.

1. Titles. Google shows the site's name on its own line above a result, so a title that is too long for the line gives up
   our name at its end first ("… | NMX Labs Creator school"), never a word of the headline.
2. Descriptions. One that is too long for the result keeps its first whole sentences. Nothing is rewritten.
3. Share pictures. A page that names a picture we don't have gets the site's own.
4. Author data. Neeraj's entry says the same thing on every page.
5. A steady first screen. The blog's "Latest" cards are written into the page instead of arriving seconds later and
   pushing everything down (Google counts that as layout shift), and phones are told about the first news picture at once.
6. dashboard/site-check.json: what the Creator's Google desk reads. Facts about public pages only: lengths, dates,
   links, pictures, headings, and the sentences whose dates or words have aged.
"""
import datetime as dt, glob, html, json, os, re, struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
WRITTEN, NOTES = [], []
TITLE_MAX, DESC_MAX, DESC_KEEP = 65, 165, 160
SKIP = re.compile(r'^(dashboard|scripts|_|email-previews|editorial/|tools/|unsubscribe|offline|saved|content|icon-library|node_modules|\.)')
NEERAJ = {'@type': 'Person', 'name': 'Neeraj Kushwaha', 'url': SITE + '/blog/author/neeraj/', 'sameAs': ['https://www.instagram.com/pixelsnchai/'],
          'jobTitle': 'AI Design Expert', 'worksFor': {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/'}}
MONTHS = 'January February March April May June July August September October November December'.split()
MON = '(?:' + '|'.join(MONTHS + [m[:3] for m in MONTHS] + ['Sept']) + ')'


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8', errors='replace') as f: return f.read()
def wr(p, s):
    full = os.path.join(ROOT, p); os.makedirs(os.path.dirname(full), exist_ok=True)
    if os.path.exists(full) and rd(p) == s: return False
    with open(full, 'w', encoding='utf-8') as f: f.write(s)
    WRITTEN.append(p); return True


def pages():
    out = []
    for d, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if x not in ('.git', 'node_modules', '__pycache__')]
        for f in fs:
            if not f.endswith('.html'): continue
            rel = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/')
            if not SKIP.match(rel): out.append(rel)
    return sorted(out)


# ------------------------------------------------------------------ titles, descriptions, pictures, authors
def short_title(t):
    t = re.sub(r'\s+', ' ', t).strip()
    if len(t) <= TITLE_MAX: return t
    m = re.match(r'^(.{12,}?)\s*\|\s*NMX Labs\b.*$', t)
    if not m: return t
    head = m.group(1).strip()
    return head + ' | NMX Labs' if len(head) + 11 <= TITLE_MAX else head


def short_desc(d):
    d = re.sub(r'\s+', ' ', d).strip()
    if len(d) <= DESC_MAX: return d
    keep = ''
    for s in re.split(r'(?<=[.!?])\s+(?=[A-Z₹“"‘\'0-9])', d):
        if len(keep) + len(s) + 1 > DESC_KEEP: break
        keep = (keep + ' ' + s).strip()
    return keep if len(keep) >= 70 else d


def _authors(o):
    """Neeraj's entry, wherever it sits in the page's data."""
    n = 0
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k == 'author' and isinstance(v, dict) and v.get('@type') == 'Person' and v.get('name') in ('Neeraj', 'Neeraj Kushwaha') and v != NEERAJ: o[k] = dict(NEERAJ); n += 1
            elif isinstance(v, (dict, list)): n += _authors(v)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, (dict, list)): n += _authors(v)
    return n


def tidy():
    c = dict(titles=0, descs=0, pics=0, authors=0)
    for rel in pages():
        s = t = rd(rel)
        if '<title>' not in s: continue
        def ti(m):
            a = html.unescape(m.group(1)).strip(); b = short_title(a)
            if a == b: return m.group(0)
            c['titles'] += 1; return '<title>' + html.escape(b, quote=False) + '</title>'
        s = re.sub(r'<title>(.*?)</title>', ti, s, count=1, flags=re.S)
        def og(m):
            a = html.unescape(m.group(2)); b = short_title(a)
            return m.group(0) if a == b else m.group(1) + html.escape(b, quote=True) + m.group(3)
        s = re.sub(r'(<meta property="og:title" content=")([^"]*)(")', og, s, count=1)
        def de(m):
            a = html.unescape(m.group(2)); b = short_desc(a)
            if a == b: return m.group(0)
            c['descs'] += 1; return m.group(1) + html.escape(b, quote=True) + m.group(3)
        s = re.sub(r'(<meta name="description" content=")([^"]*)(")', de, s, count=1)
        m = re.search(r'<meta property="og:image" content="' + re.escape(SITE) + r'(/[^"?]*)', s)
        if m and not os.path.exists(os.path.join(ROOT, m.group(1).lstrip('/'))) and os.path.exists(os.path.join(ROOT, 'og-image.png')):
            s = s.replace(SITE + m.group(1), SITE + '/og-image.png'); c['pics'] += 1
        if '"Neeraj"' in s or '"Neeraj Kushwaha"' in s:
            def ld(m):
                try: j = json.loads(m.group(2))
                except Exception: return m.group(0)
                if not _authors(j): return m.group(0)
                c['authors'] += 1; return m.group(1) + '\n' + json.dumps(j, ensure_ascii=False, indent=1).replace('</', '<\\/') + '\n' + m.group(3)
            s = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, s, flags=re.S)
        if s != t: wr(rel, s)
    NOTES.append('%(titles)d titles and %(descs)d descriptions made to fit, %(pics)d share pictures put right, %(authors)d pages with the same author data' % c)
    return c


# ------------------------------------------------------------------ a steady first screen
TINT = {'AI design': '#ece6ff', 'Adobe': '#ffe4df', 'Meta ads': '#e3ecff', 'Branding': '#fff0c7', 'Brand stories': '#ffe2ec', 'Growth playbook': '#e2f2e6', 'Design news': '#ffe7da', 'Global': '#e4eef2'}
_e = lambda t: str('' if t is None else t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#39;')


def _live(p):
    for v in (p.get('live_at'), '%sT%s:00+05:30' % (p.get('date'), p.get('time') if re.match(r'^\d\d:\d\d$', p.get('time') or '') else '00:00')):
        try:
            d = dt.datetime.fromisoformat(str(v).replace('Z', '+00:00')); return (d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)).timestamp()
        except Exception: pass
    return 0


def _hook(p, X):
    """The same line as in assets/blog-bento.js: the post's hook, else the first sentence of its summary."""
    x = X.get(p['slug']) or {}
    if x.get('hook') or p.get('hook'): return x.get('hook') or p.get('hook')
    d = re.sub(r'\s+', ' ', p.get('dek') or '').strip(); m = re.match(r'^(.{24,180}?[.!?])(\s|$)', d); s = m.group(1) if m else d
    return re.sub(r'\s+\S*$', '', s[:148]) + '…' if len(s) > 150 else s


def _card(p, kind, i, X, newest):
    cat, h = p.get('category') or '', _hook(p, X); fresh = p['slug'] == newest or dt.datetime.now(dt.timezone.utc).timestamp() - _live(p) < 48 * 3600
    badge = '<span class="bb-badge">New</span>' if fresh else '<span class="bb-badge bb-badge--pop">Most read</span>' if p.get('popular') or p.get('most_read') else ''
    d = (p.get('date') or '').split('-'); when = '%d %s' % (int(d[2]), MONTHS[int(d[1]) - 1][:3]) if len(d) == 3 else ''
    meta = ' · '.join(x for x in (when, '%s min read' % p['read_min'] if p.get('read_min') else '', p.get('author') or '') if x)
    src = (p.get('image') or p.get('thumb') or '') if kind == 'lead' else (p.get('thumb_small') or p.get('thumb') or p.get('image') or ''); fb = re.sub(r'-640\.(webp|png)$', '.jpg', p.get('image') or p.get('thumb') or '')
    loc = lambda u: u.replace(SITE, '')
    web = re.sub(r'\.jpe?g$', '.webp', loc(src))
    if web != loc(src) and os.path.exists(os.path.join(ROOT, web.lstrip('/'))): src = web                                        # the same picture, about a third of the weight
    pic = ('<span class="bb-img"><img src="%s" alt="" %s decoding="async" data-fb="%s"></span>' % (_e(loc(src)), 'fetchpriority="high"' if kind == 'lead' else 'loading="lazy"', _e(loc(fb)))) if src else '<span class="bb-img bb-noimg" aria-hidden="true"></span>'
    return ('<li class="bb-t bb-t--%s" style="--tint:%s;--i:%d"><a href="%s" data-bb="%s">%s<span class="bb-body"><span class="bb-top"><span class="bb-cat">%s</span>%s</span><span class="bb-title">%s</span>%s<span class="bb-meta">%s</span></span></a></li>'
            % (kind, TINT.get(cat, '#efe9dd'), i, _e(loc(p.get('url') or '/blog/%s/' % p['slug'])), _e(p['slug']), pic, _e(cat), badge, _e(p.get('title')), '<span class="bb-hook">%s</span>' % _e(h) if h else '', _e(meta)))


def _cut(s, start):
    """The element that starts at this place, to its own closing tag."""
    tag = re.match(r'<(\w+)', s[start:]).group(1); depth, i = 0, start
    for m in re.finditer(r'<(/?)%s\b[^>]*>' % tag, s[start:]):
        depth += -1 if m.group(1) else 1
        if not depth: return s[start:start + m.end()]
    return ''


def first_screen():
    """/blog/: the newest posts, the Web Stories row, then most read, our picks, and the filters beside the archive they belong to."""
    f = 'blog/index.html'
    if os.path.exists(os.path.join(ROOT, f)) and os.path.exists(os.path.join(ROOT, 'blog/posts.json')):
        s = t = rd(f)
        P = [p for p in (json.loads(rd('blog/posts.json')).get('posts') or []) if p.get('slug') and p.get('title')]
        P.sort(key=lambda p: (p.get('date') or '', _live(p)), reverse=True)
        try: X = json.loads(rd('blog/extras.json')).get('posts') or {}
        except Exception: X = {}
        s = re.sub(r'<!--BB-LATEST-->.*?<!--/BB-LATEST-->\n?', '', s, flags=re.S)
        i = s.find('<div class="filters"'); block = _cut(s, i) if i > -1 else ''
        if len(P) >= 7 and block:
            kinds = ['lead', 'card', 'card', 'card', 'card', 'card', 'wide']; L = P[:7]
            sec = ('<section class="bb bb--latest" data-built="%s" aria-labelledby="bbLatestH"><div class="bb-head"><h2 id="bbLatestH">Latest</h2><p>The newest posts from the studio, newest first.</p></div><ul class="bb-grid bb-grid--latest">' % ' '.join(p['slug'] for p in L)
                   + ''.join(_card(p, kinds[n], n, X, P[0]['slug']) for n, p in enumerate(L))
                   + '<li class="bb-t bb-t--more" style="--i:7"><a href="#bbArchive"><span class="bb-body"><span class="bb-n">%d%s</span><span class="bb-title">Every post, searchable by topic</span><span class="bb-hook">Jump to the full archive below.</span></span></a></li></ul></section>' % (len(P), '+' if len(P) >= 40 else ''))
            try: S = [x for x in json.loads(rd('web-stories/stories.json')).get('stories') or [] if x.get('slug') and x.get('title') and x.get('poster')]
            except Exception: S = []
            if S: sec += ('<section class="bb-stories" data-built aria-labelledby="bbStoriesH-blog"><div class="bb-sh"><h2 id="bbStoriesH-blog">Web Stories</h2><a href="/web-stories/">See all</a></div><ul class="bb-srow">'
                          + ''.join('<li><a href="%s" data-bb="story:%s"><img src="%s" alt="" width="640" height="853" loading="lazy" decoding="async"><span class="bb-sb">%s<span class="bb-st">%s</span></span></a></li>' % (_e(x['url']), _e(x['slug']), _e(x['poster']), '<span class="bb-sv">Video</span>' if x.get('video') else '', _e(x['title'])) for x in S[:12]) + '</ul></section>')
            BAND, END = '<!--BLOG-BAND-->', '<!--/BLOG-BAND-->'                    # what stands between these two is rewritten by build_v9 every time, so nothing of ours goes inside
            if s.count(BAND) == 1 and s.count(END) == 1 and s.count(block) == 1:
                s = s.replace(block + '\n', '', 1) if block + '\n' in s else s.replace(block, '', 1)
                s = s.replace(END, END + '\n' + block, 1).replace(BAND, '<!--BB-LATEST-->' + sec + '<!--/BB-LATEST-->\n' + BAND, 1)
                if 'blog-bento.css' not in s: s = s.replace('</head>', '<link rel="stylesheet" href="/assets/blog-bento.css?v=18.1">\n</head>', 1)
                if s != t: wr(f, s)
                NOTES.append('/blog/: the newest %d posts are in the page itself' % len(L))
    f = 'news/index.html'                                                 # phones open the news60 reader: its first picture is asked for with the page
    if os.path.exists(os.path.join(ROOT, f)):
        s = t = rd(f); s = re.sub(r'<link rel="preload" as="image" data-n60 [^>]*>\n?', '', s); a = s.find('<article class="nb-card'); m = re.search(r'<img\b[^>]*>', s[a:a + 6000]) if a > -1 else None
        src = m and (re.search(r'data-tall="([^"]+)"', m.group(0)) or re.search(r'\bsrc="([^"]+)"', m.group(0)))
        if src: s = s.replace('</title>', '</title>\n<link rel="preload" as="image" data-n60 href="%s" media="(max-width: 720px)" fetchpriority="high">' % src.group(1), 1)
        if s != t: wr(f, s)


# ------------------------------------------------------------------ the check the Creator reads
def _size(p):
    """Width and height of a picture, read from its first bytes (no Pillow needed)."""
    try:
        with open(os.path.join(ROOT, p.lstrip('/')), 'rb') as f: b = f.read(400000)
    except Exception: return None
    try:
        if b[:8] == b'\x89PNG\r\n\x1a\n': return list(struct.unpack('>II', b[16:24]))
        if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
            k = b[12:16]
            if k == b'VP8X': return [1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little')]
            if k == b'VP8L': n = int.from_bytes(b[21:25], 'little'); return [1 + (n & 0x3fff), 1 + ((n >> 14) & 0x3fff)]
            if k == b'VP8 ': return [int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff]
        if b[:2] == b'\xff\xd8':
            i = 2
            while i < len(b) - 9:
                if b[i] != 0xff: i += 1; continue
                m = b[i + 1]
                if 0xc0 <= m <= 0xcf and m not in (0xc4, 0xc8, 0xcc): return [int.from_bytes(b[i + 7:i + 9], 'big'), int.from_bytes(b[i + 5:i + 7], 'big')]
                i += 2 + int.from_bytes(b[i + 2:i + 4], 'big')
    except Exception: return None
    return None


def kind(rel):
    if re.match(r'blog/(?!category/|author/|page/)[a-z0-9-]+/index\.html$', rel): return 'post'
    if re.match(r'news/[a-z0-9-]+/index\.html$', rel): return 'news'
    if re.match(r'(?:web-)?stories/[a-z0-9-]+/index\.html$', rel): return 'story'
    return 'page'


def _text(h):
    h = re.sub(r'<(script|style|svg|nav|footer|form|noscript|figcaption|aside)\b.*?</\1>', ' ', h, flags=re.S | re.I)
    h = re.sub(r'<sup\b.*?</sup>|<a\b[^>]*href="#[^"]*"[^>]*>\s*\[?\d{1,2}\]?\s*</a>', '', h, flags=re.S | re.I)              # the little numbers of the sources
    h = re.sub(r'</(p|li|h[1-6]|td|th|blockquote|div)>', '\n', h, flags=re.I)
    return re.sub(r' +([.,;:!?])', r'\1', re.sub(r'\s*\[\d{1,2}\]', '', html.unescape(re.sub(r'<[^>]+>', ' ', h))))


def _main(s, k):
    if k == 'post' or 'class="prose"' in s:
        i = s.find('class="prose"')
        if i > -1:
            j = min([x for x in (s.find('class="sx-people"', i), s.find('id="comments"', i), s.find('class="notes', i), s.find('class="subscribe', i), s.find('</article>', i)) if x > -1] or [len(s)])
            return s[s.rfind('<', 0, i):j]
    m = re.search(r'<article class="ns-a.*?</article>', s, re.S) or re.search(r'<main\b.*?</main>', s, re.S)
    return m.group(0) if m else s


def _date(txt):
    m = re.search(r'\b(\d{1,2})(?:st|nd|rd|th)?\s+(' + MON + r')\.?,?\s*(20\d\d)?', txt) or None
    if m: d, mo, y = int(m.group(1)), m.group(2), m.group(3)
    else:
        m = re.search(r'\b(' + MON + r')\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s*(20\d\d)\b', txt)
        if m: d, mo, y = int(m.group(2)), m.group(1), m.group(3)
        else:
            m = re.search(r'\b(' + MON + r')\s+(20\d\d)\b', txt)
            if not m: return None
            d, mo, y = 28, m.group(1), m.group(2)
    try: return dt.date(int(y) if y else 0, 1 + [x[:3] for x in MONTHS].index(mo[:3]), d) if y else (d, 1 + [x[:3] for x in MONTHS].index(mo[:3]))
    except Exception: return None


AHEAD = re.compile(r'\b(will|is being|are being|current|currently|running (?:from|until|till)|due|until|till|expected|plans? to|planned|scheduled|set to|takes? effect|comes? into force|goes live|opens? on|begins? on|starts? on|starts? from|launches on|arrives? on|rolls? out (?:on|from)|rolling out|by the end of)\b', re.I)
PAST = re.compile(r'\b(was|were|had|did|started|began|launched|opened|reached|announced|said|rose|fell|went)\b', re.I)
REL = [(re.compile(r'\b(this week|yesterday|tomorrow|next week|last week|earlier today|(?:\w+ )?days ago)\b(?![’\']s)', re.I), 10), (re.compile(r'\b(this month|next month|last month|(?:\w+ )?weeks ago)\b(?![’\']s)', re.I), 35)]
NOWISH = re.compile(r'\b(as of (?:now|today|this writing)|at the time of writing|coming soon|yet to (?:launch|arrive|open)|(?:is|are) not yet|isn’t yet|aren’t yet|still in beta|in (?:public )?beta)\b(?!”)', re.I)
ADVICE = re.compile(r'\b(you|your|yours|yourself|someone|somebody|a customer|a client|a buyer|the client|if|when|when the|let’s|imagine)\b', re.I)
PRICE = re.compile(r'(₹\s?\d[\d,.]*\d|\bRs\.?\s?\d[\d,.]*\d|\$\s?\d[\d,.]*\d|\$\d)')
TAG = re.compile(r'\b(starts? at|begins? at|starting (?:at|from)|costs?|priced?|prices|fees?|a month|per month|a year|per year|per class|per person|plans?|subscriptions?|charges?|roughly)\b', re.I)      # a price list, not a figure of speech


def aged(txt, pub, mod, today):
    """Sentences a reader would find out of date: a coming date that has passed, 'this week' written weeks ago, old prices."""
    base = mod or pub; out, prices = [], []
    if not base: return out
    age = (today - base).days
    for para in txt.split('\n'):
        para = re.sub(r'\s+', ' ', para).strip()
        if len(para) < 30: continue
        for s in re.split(r'(?<=[.!?])\s+(?=[A-Z₹“"‘])', para):
            if len(s) < 25: continue
            hit = None
            if AHEAD.search(s) and not s.endswith('?') and not PAST.search(s):
                d = _date(s)
                if isinstance(d, tuple):
                    try:
                        d = dt.date(base.year, d[1], d[0])
                        if (base - d).days > 200: d = dt.date(base.year + 1, d.month, d.day)
                    except Exception: d = None
                if d and base < d <= today: hit = ['date', d.isoformat()]
            if not hit:
                named = re.search(r'(?<=[a-z,;:’0-9] )[A-Z][a-z]{2,}', s)                       # about a brand, a product or a day, not advice
                for rx, n in REL:
                    m = rx.search(s)
                    if m and age > n and named and not ADVICE.search(s): hit = ['now', m.group(0).lower()]; break
                if not hit and age > 45:
                    m = NOWISH.search(s)
                    if m and not s.endswith('?'): hit = ['now', m.group(0).lower()]
            if hit: out.append(hit + [s[:220]])
            elif age > 120 and PRICE.search(s) and TAG.search(s) and not re.search(r'worth more|instead of|is why|ceiling|margin', s): prices.append(['price', PRICE.search(s).group(0), s[:220]])
    seen, keep = set(), []
    for x in out + prices[:3]:
        if x[2] in seen: continue
        seen.add(x[2]); keep.append(x)
    keep.sort(key=lambda x: {'date': 0, 'now': 1, 'price': 2}[x[0]])
    return keep[:8]


OWN_LINK = re.compile(r'(sharer|/intent/|/share\b|shareArticle|wa\.me/|api\.whatsapp|pinterest\.[a-z.]+/pin/create|t\.me/share|//(?:www\.)?google\.[a-z.]+/search|_nmxlabs|@nmxlabs|/nmx-?labs|nmxlabs\.)', re.I)          # share buttons and our own accounts are no sources
QWORD = re.compile(r'^(how|what|why|when|where|which|who|can|do|does|did|is|are|should|will|kya|kaise|kyun|kitna)\b', re.I)


# v134: words a reader should never see: a note to the writer, an AI chat's reference code, a link in raw brackets
LEFT = re.compile(r'\[[^\[\]]{0,30}\bplaceholder\b[^\]]*\]|\[(?:insert|add|todo|tbc|tbd|replace)\b[^\]]{0,200}\]|(?:file)?cite(?:turn\d+[a-z]+\d+)|contentReference\[|\u3010[^\u3011]{1,60}\u3011|\]\(https?://|\bAs an AI (?:language )?model\b', re.I)


def _iso(x):
    try: return dt.date.fromisoformat(x[:10])
    except Exception: return None


def audit(today):
    today = today if isinstance(today, dt.date) else _iso(str(today))
    maps = {}
    for f in glob.glob(os.path.join(ROOT, 'sitemap*.xml')):
        for u in re.findall(r'<loc>([^<]+)</loc>', open(f, encoding='utf-8').read()):
            maps.setdefault(html.unescape(u).replace(SITE, ''), set()).add(os.path.basename(f))
    rows, inn, broken, sentences = [], {}, {}, {}
    ours = set(PRICE.findall(rd('services/index.html'))) if os.path.exists(os.path.join(ROOT, 'services/index.html')) else set()
    ours = {x if isinstance(x, str) else x[0] for x in ours}; ours |= {x.rstrip(',') for x in ours}
    exists = lambda p: os.path.exists(os.path.join(ROOT, p.lstrip('/')))
    for rel in pages():
        s = rd(rel)
        g = lambda rx: (lambda m: html.unescape(m.group(1)) if m else '')(re.search(rx, s, re.I | re.S))
        rob = g(r'<meta name="robots" content="([^"]*)"').lower()
        if '<title>Moved' in s or 'http-equiv="refresh"' in s: continue
        u = '/' + rel.replace('index.html', ''); k = kind(rel)
        ttl, des, can, img = g(r'<title>(.*?)</title>').strip(), g(r'<meta name="description" content="([^"]*)"'), g(r'<link rel="canonical" href="([^"]*)"'), g(r'<meta property="og:image" content="([^"]*)"')
        faq = 0
        types, ldok, who, pub, mod = [], True, '', _iso(g(r'<meta property="article:published_time" content="([^"]*)"')), _iso(g(r'<meta property="article:modified_time" content="([^"]*)"'))
        for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            try: j = json.loads(x)
            except Exception: ldok = False; continue
            for o in (j if isinstance(j, list) else j.get('@graph') or [j]):
                ty = o.get('@type'); types += ty if isinstance(ty, list) else [str(ty)]
                if 'FAQPage' in str(ty) and isinstance(o.get('mainEntity'), list): faq = len(o['mainEntity'])
                a = o.get('author')
                if isinstance(a, dict) and not who: who = str(a.get('name', ''))
                if not pub and o.get('datePublished'): pub = _iso(str(o['datePublished']))
                if not mod and o.get('dateModified'): mod = _iso(str(o['dateModified']))
        lesson = 'LearningResource' in types and bool(re.match(r'learn/[a-z0-9-]+/index\.html$', rel))
        if lesson: k = 'lesson'
        main = _main(s, k); txt = _text(main); words = len(txt.split())
        heads = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip() for h in re.findall(r'<h[23]\b[^>]*>(.*?)</h[23]>', main, re.S)]
        links = set()
        for h in re.findall(r'<a\b[^>]*?href="([^"]+)"', s):
            h = html.unescape(h)
            if h.startswith(SITE): h = h[len(SITE):] or '/'
            if not h.startswith('/') or h.startswith('//'): continue
            p = h.split('#')[0].split('?')[0]
            if p: links.add(p)
        for p in links:
            if not (exists(p + 'index.html') if p.endswith('/') else exists(p) or exists(p + '/index.html')): broken.setdefault(p, []).append(u)
            if p != u and 'noindex' not in rob: inn[p] = inn.get(p, 0) + 1
        r = dict(u=u, k=k, t=ttl, tl=len(ttl), dl=len(des), w=words)
        if 'noindex' in rob: r['no'] = 1
        if can and can != SITE + u: r['can'] = can.replace(SITE, '')
        if len(re.findall(r'<h1\b', s)) != 1: r['h1'] = len(re.findall(r'<h1\b', s))
        na = [x for x in re.findall(r'<img\b[^>]*>', re.sub(r'<noscript>.*?</noscript>', '', s, flags=re.S)) if not re.search(r'\balt=', x)]
        if na: r['alt'] = len(na)
        if img:
            z = _size(img.replace(SITE, '').split('?')[0]) if img.startswith(SITE) else 'ext'
            if z != 'ext': r['og'] = z or 0
        else: r['og'] = 0
        if not ldok: r['ld'] = 0
        if k in ('post', 'news', 'lesson'):
            r.update(q=sum(1 for h in heads if h.endswith('?') or QWORD.match(h)), fq=faq, h=len(heads), pub=pub.isoformat() if pub else '', mod=mod.isoformat() if mod else '', by=who,
                     src=len({re.sub(r'^https?://(www\.)?', '', x).split('/')[0] for x in re.findall(r'<a\b[^>]*?href="(https?://[^"]+)"', main + (re.search(r'class="(?:notes|ns-src).*?(?=id="comments"|</article>|</main>)', s, re.S) or re.match('', '')).group(0)) if SITE not in x and not OWN_LINK.search(x)}),
                     pics=len(re.findall(r'<img\b', main)))
            if 'max-image-preview:large' not in rob: r['big'] = 0
            if k in ('post', 'news') and not any(t in ('Article', 'NewsArticle', 'BlogPosting') for t in types): r['art'] = 0
            top = ' '.join(re.findall(r'<p class="[^"]*\bdek\b[^"]*">.*?</p>|<section class="takeaways".*?</section>', s, re.S)) if k != 'news' else ''            # the summary and the takeaways age like the rest
            f = aged(_text(top) + '\n' + txt, pub, mod, today) if k != 'news' else []                       # a news story is a record of its day
            if f: f = [y for y in f if not (y[0] == 'price' and re.search(r'\b(our|we)\b', y[2], re.I) and y[1] in ours)]      # v134: our own price, the same on the Services page
            if f: r['old'] = f
            if 'notes-method' in s: r['meth'] = 1
            m = LEFT.search(_text(main))
            if m: r['left'] = _text(main)[max(0, m.start() - 20):m.end() + 60].replace('\n', ' ').strip()[:160]
            if k != 'news':
                for p in txt.split('\n'):
                    p = re.sub(r'\s+', ' ', p).strip()
                    if len(p) > 90: sentences.setdefault(p[:200], set()).add(u)
        if not r.get('no') and u not in maps and k != 'page': r['map'] = 0
        rows.append(r)
    for r in rows: r['in'] = inn.get(r['u'], 0)
    same = sorted(([sorted(v), p[:160]] for p, v in sentences.items() if len(v) > 1), key=lambda x: -len(x[0]))[:20]
    idx = [r for r in rows if not r.get('no')]
    d = dict(v=1, day=today.isoformat(), site=SITE, pages=rows, broken={k: sorted(set(v))[:6] for k, v in sorted(broken.items())}, same=same,
             nested=sorted(re.findall(r'<loc>[^<]*?(sitemap_index[^<]*)</loc>', rd('sitemap_index.xml'))) if exists('sitemap_index.xml') else [],
             maps=sorted(os.path.basename(f) for f in glob.glob(os.path.join(ROOT, 'sitemap*.xml'))), ai='ok' if not re.search(r'(?im)^user-agent:\s*google-extended\s*\n\s*disallow:\s*/\s*$', rd('robots.txt') if exists('robots.txt') else '') else 'off')
    old = {}
    try: old = json.loads(rd('dashboard/site-check.json'))
    except Exception: pass
    a, b = dict(d), dict(old); a.pop('day', None); b.pop('day', None)
    if json.loads(json.dumps(a, ensure_ascii=False)) != b or old.get('day', '')[:10] != d['day']:
        wr('dashboard/site-check.json', json.dumps(d, ensure_ascii=False, separators=(',', ':')))
    NOTES.append('site check: %d pages (%d open to search), %d with aged sentences, %d broken links' % (len(rows), len(idx), sum(1 for r in rows if r.get('old')), len(broken)))
    return d


if __name__ == '__main__':
    tidy(); audit(dt.date.today())
    for n in NOTES: print('v133: ' + n)
