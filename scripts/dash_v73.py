"""v73 (11 Dec 2026): two small files that let the owner dashboard speak plainly.

1. dashboard/pages.json: every live page's address and its name, so the dashboard can say "Homepage" instead of "/"
   and show a post's title instead of its address. Read from the sitemaps (so only live, public pages are listed) and
   each page's <title>. Written on every build, only when something changed.

2. dashboard/devices/<c>.json: Android model codes and the phone's name ("SM-S911B" -> "Samsung Galaxy S23"), split
   by the first character of the code so the dashboard downloads only what it needs. The list is Google Play's own list
   of certified Android devices. On GitHub the build refreshes it once a week; if the download fails, the files already
   in the repository stay as they are.
"""
import csv, glob, html, io, json, os, re, datetime as dt, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DASH = os.path.join(ROOT, 'dashboard')
DEV_DIR = os.path.join(DASH, 'devices')
SITE = 'https://labsnmx.com'
WRITTEN, NOTES = [], []

GOOGLE_CSV = 'https://storage.googleapis.com/play_public/supported_devices.csv'          # Google Play's list (UTF-16 CSV)
MIRROR_JSON = 'https://raw.githubusercontent.com/androidtrackers/certified-android-devices/master/by_model.json'  # daily copy of it
REFRESH_DAYS = 7
MIN_MODELS = 20000          # a download with fewer rows than this is treated as broken and ignored

# Names for the main sections, used instead of their longer <title>s.
FIXED = {'/': 'Homepage', '/blog/': 'Blog', '/news/': 'News', '/learn/': 'Learn', '/play/': 'Play', '/services/': 'Services',
         '/clients/': 'Clients', '/about/': 'About', '/contact/': 'Contact', '/saved/': 'Saved posts', '/web-stories/': 'Web Stories',
         '/videos/': 'Videos', '/editorial-standards/': 'Editorial standards', '/affiliate/': 'Affiliate links and codes', '/privacy-policy.html': 'Privacy policy',
         '/unsubscribe/': 'Unsubscribe page', '/sitemap/': 'Sitemap page', '/tools/': 'Tools'}


def _write(path, text):
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
    if old == text: return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(text); WRITTEN.append(os.path.relpath(path, ROOT)); return True


# ---------------------------------------------------------------- 1. page names
def _title(path):
    f = os.path.join(ROOT, path.lstrip('/'))
    if path.endswith('/'): f = os.path.join(f, 'index.html')
    if not os.path.exists(f): return ''
    m = re.search(r'<title>(.*?)</title>', open(f, encoding='utf-8', errors='ignore').read(200000), re.S | re.I)
    if not m: return ''
    t = html.unescape(re.sub(r'\s+', ' ', m.group(1))).strip()
    t = re.split(r'\s+[|·–—]\s+NMX Labs\b|\s+\|\s+', t)[0].strip()
    return t[:140]


def page_index():
    urls = set()
    for sm in glob.glob(os.path.join(ROOT, 'sitemap*.xml')):
        if os.path.basename(sm) == 'sitemap_index.xml': continue
        for loc in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', open(sm, encoding='utf-8', errors='ignore').read()):
            if loc.startswith(SITE): urls.add(loc[len(SITE):] or '/')
    urls.update(FIXED)
    titles = {}                                                     # a post's own headline, not its shorter search title
    try:
        for x in json.load(open(os.path.join(ROOT, 'blog', 'posts.json'), encoding='utf-8')).get('posts', []):
            if x.get('slug') and x.get('title'): titles['/blog/%s/' % x['slug']] = re.sub(r'\s+', ' ', html.unescape(str(x['title']))).strip()[:140]
    except Exception: pass
    out = {}
    for u in sorted(urls):
        if not u.startswith('/') or re.search(r'\.(xml|json|txt|jpg|jpeg|png|webp|gif|mp4|pdf)$', u, re.I): continue
        name = FIXED.get(u) or titles.get(u) or _title(u)
        if name and u.startswith('/blog/author/'): name = 'Author page: ' + name.split(',')[0]
        elif name and u.startswith('/blog/category/'): name = 'Blog category: ' + name.split(':')[0]
        if name: out[u] = name
    if len(out) < 5: NOTES.append('dashboard/pages.json not written: no pages found'); return 0
    _write(os.path.join(DASH, 'pages.json'), json.dumps({'pages': out}, ensure_ascii=False, separators=(',', ':')))
    return len(out)


# ---------------------------------------------------------------- 2. phone names
SUB_BRANDS = ('redmi', 'poco', 'iqoo', 'nokia', 'realme', 'oneplus', 'nothing', 'motorola', 'xiaomi', 'honor', 'infinix', 'tecno', 'lava', 'cmf')
BRAND_FIX = {'oppo': 'OPPO', 'vivo': 'vivo', 'lge': 'LG', 'tct (alcatel)': 'Alcatel', 'hmd global': 'Nokia', 'oneplus': 'OnePlus', 'sony mobile': 'Sony',
             'realme': 'realme', 'iqoo': 'iQOO', 'poco': 'POCO', 'zte': 'ZTE', 'htc': 'HTC', 'tcl': 'TCL', 'blu': 'BLU', 'asus': 'ASUS'}


def _label(brand, name):
    b = re.sub(r'\s+', ' ', str(brand or '')).strip(); n = re.sub(r'\s+', ' ', str(name or '')).strip()
    if not n: return ''
    b = BRAND_FIX.get(b.lower(), b)
    low = n.lower()
    if not b or low.startswith(b.lower()) or low.startswith(SUB_BRANDS): return n
    return b + ' ' + n


def _models_from_rows(rows):
    """rows: (brand, name, model) -> {MODEL: 'Brand Name' or 'Name A or Name B'}"""
    tmp = {}
    for brand, name, model in rows:
        k = re.sub(r'\s+', ' ', str(model or '')).strip().upper()
        if not k or len(k) > 40: continue
        lab = _label(brand, name)
        if not lab: continue
        lst = tmp.setdefault(k, [])
        if lab not in lst: lst.append(lab)
    def join(v):
        if len(v) < 2: return v[0]
        a, b = v[0], v[1]; w = a.split(' ')[0]
        if b.startswith(w + ' ') and b != w: b = b[len(w) + 1:]          # "realme 12 Lite or C67"
        return a + ' or ' + b
    return {k: join(v) for k, v in tmp.items()}


def parse_google_csv(raw):
    if raw[:2] in (b'\xff\xfe', b'\xfe\xff'): text = raw.decode('utf-16')
    else: text = raw.decode('utf-8-sig', errors='replace')
    r = csv.reader(io.StringIO(text)); head = [h.strip() for h in next(r)]
    ib, iname, imodel = head.index('Retail Branding'), head.index('Marketing Name'), head.index('Model')
    return _models_from_rows((row[ib], row[iname], row[imodel]) for row in r if len(row) > max(ib, iname, imodel))


def parse_mirror_json(raw):
    d = json.loads(raw.decode('utf-8'))
    return _models_from_rows((e.get('brand'), e.get('name'), k) for k, lst in d.items() for e in (lst or []))


def shard_key(k):
    c = k[:1].lower()
    return c if re.match(r'[0-9a-z]', c) else '_'


def write_devices(models, source):
    shards = {}
    for k, v in models.items(): shards.setdefault(shard_key(k), {})[k] = v
    for c in [chr(x) for x in range(48, 58)] + [chr(x) for x in range(97, 123)] + ['_']:
        _write(os.path.join(DEV_DIR, c + '.json'), json.dumps(dict(sorted(shards.get(c, {}).items())), ensure_ascii=False, separators=(',', ':')))
    _write(os.path.join(DEV_DIR, 'stamp.json'), json.dumps({'updated': dt.date.today().isoformat(), 'source': source, 'models': len(models)}, indent=1))


def _get(url, timeout=40):
    req = urllib.request.Request(url, headers={'User-Agent': 'labsnmx.com build (dashboard device names)'})
    with urllib.request.urlopen(req, timeout=timeout) as r: return r.read()


def refresh_devices(fetch):
    stamp = os.path.join(DEV_DIR, 'stamp.json')
    try: last = dt.date.fromisoformat(json.load(open(stamp))['updated'])
    except Exception: last = None
    if not fetch or (last and (dt.date.today() - last).days < REFRESH_DAYS): return 0
    for url, parse, source in ((GOOGLE_CSV, parse_google_csv, 'Google Play supported devices'),
                               (MIRROR_JSON, parse_mirror_json, 'Google Play supported devices (androidtrackers copy)')):
        try:
            models = parse(_get(url))
            if len(models) < MIN_MODELS: NOTES.append(f'{source}: only {len(models)} models, ignored'); continue
            write_devices(models, source); NOTES.append(f'phone names refreshed: {len(models)} models from {source}'); return len(models)
        except Exception as e: NOTES.append(f'{source}: {e}')
    return 0


def build(today=None, fetch=False):
    n = page_index()
    refresh_devices(fetch)
    return n
