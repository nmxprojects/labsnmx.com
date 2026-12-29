#!/usr/bin/env python3
"""
NMX Labs v6: the news layer. Called by scripts/build.py on every run (nightly and whenever content changes).

v63 (10 Dec 2026): no change to what this file does. It comes with the v63 upload so that the upload starts the
publish run at once, which fills the display font's DEMO characters from xfont on every page (scripts/sync_chrome.py).

Source (edit this, never the generated parts):  content/news.json
  {"items": [{"date": "2026-11-19", "topic": "Design|AI|Marketing", "tag": "Rebrand", "region": "UK|US|India|Global",
              "title": "...", "summary": "...", "take": "...", "source": "Publisher", "url": "https://...",
              "deep": "/blog/<slug>/ (optional)", "trending": true (optional)}]}

v7, optional:
  - "image": "/assets/home/<file>.webp" (+ "image_alt") on a news item shows a picture at the top of its homepage card.
  - content/home-carousel.json adds graphic slides to the homepage carousel (made with Content Blog Creator.html):
    {"slides": [{"id": "diwali-offer", "image": "/assets/home/diwali-offer.webp", "width": 600, "height": 900,
                 "alt": "...", "kicker": "Offer", "title": "...", "link": "/services/", "position": 2,
                 "size": "tall|wide|xl|", "start": "2026-11-24", "end": "2026-12-31", "active": true}]}
    A slide shows from its start date to its end date (India time), at its position (1 = first card).

Builds:
  - news/index.html     the front page (lead story + bento), "Latest in Design / AI / Marketing" sections, JSON-LD
  - the homepage "The wire" bento carousel (between <!--HOME-NEWS--> markers in index.html)
  - the "Latest in" bar under the menu on blog, news and learn pages (between <!--WIRE-BAR--> markers)
  - news/latest.json    the same headlines as JSON, for anything else that wants them
v11: a story can carry "added_at" (when it was added, UTC) and "notify": true (Content Blog Creator: "Send a browser
notification"). Stories with the same date are listed newest-added first, and Code-Blog.gs v11 sends one browser
notification for each new story marked notify (no emails for news).
A "deep" link to one of our posts only appears once that post is published, so scheduled posts never leak.
v15 (Content Blog Creator v10):
  - "time": "18:30" (India time) keeps a story hidden until that time on its date. Without it, a story shows from its date.
  - "live_at" (UTC) is written into content/news.json the first time a build shows the story. The first v15 run stamps
    every story already live with its date at 09:00 India time, so nothing old is announced.
  - "push": "instant" (+ "push_audience": blog|all, optional "push_title" and "push_text") sends one browser notification
    when the story first goes live: the build writes the notification to the GitHub Actions output "push_news" and the
    workflow sends it through send-push.yml once the story is on labsnmx.com (scripts/push_news.py). Each story gets its
    own notification. "pushed_at" records it, so it never goes out twice. The original "notify": true (sent by the Apps
    Script backend) still works as before.
  - "image_caption" shows under the story's picture on the news page, with the picture credit.
"""
import datetime as dt, html, json, os, re
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
PUSH = []            # v15: notifications to send after this build (see push_jobs)
WENT = []            # v126: every story that goes live in this build, so the backend (and your own phone) hears at once

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
TOPICS = [('Design', 'Latest in design', 'Rebrands, identities and the craft, from London to Mumbai.'),
          ('AI', 'Latest in AI', 'The AI design and creative tools that changed this month, and what they’re actually good for.'),
          ('Marketing', 'Latest in marketing', 'Advertising, search and platform changes, with what to do about each.')]
# blog category -> ticker topic
CAT_TOPIC = {'branding': 'Design', 'design-news': 'Design', 'global': 'Marketing', 'ai-design': 'AI', 'adobe': 'AI',
             'meta-ads': 'Marketing', 'brand-stories': 'Marketing', 'growth': 'Marketing'}
TONE = {'Design': 'y', 'AI': 'p', 'Marketing': 'o'}
WRITTEN = []

def esc(s): return html.escape(str(s), quote=True)
def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, s):
    full = os.path.join(ROOT, p); os.makedirs(os.path.dirname(full), exist_ok=True)
    old = open(full, encoding='utf-8').read() if os.path.exists(full) else None
    if old != s: open(full, 'w', encoding='utf-8').write(s); WRITTEN.append(p)
def short(d): return f'{int(d[8:10])} {MONTHS[int(d[5:7]) - 1][:3]}'
def human(d): return f'{int(d[8:10])} {MONTHS[int(d[5:7]) - 1]} {d[:4]}'
def label(x): return x.get('date_label') or human(x['date'])
def card_date(x, now):                                            # v60: "9 Dec" on a card this year, so the date fits beside the tags
    if x.get('date_label') or not now or x['date'][:4] != str(now.year): return label(x)
    return short(x['date'])
def between(s, start, end, inner):
    if start not in s: return s
    if end not in s: return s.replace(start, start + inner + end, 1)
    a = s.index(start) + len(start); b = s.index(end, a)
    return s[:a] + inner + s[b:]

def due(x, today, now_hm='23:59'):
    """v15: dated before today, or today and its time (if any) has come."""
    d = x.get('date', '9999')
    return d < today or (d == today and (x.get('time') or '00:00') <= now_hm)

def utc_now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).strftime('%Y-%m-%dT%H:%M:%SZ')

def at_nine(d):
    return dt.datetime.fromisoformat(d + 'T09:00:00').replace(tzinfo=IST).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def pending(today, now_hm):
    """v15, for `build.py --due`: stories whose date and time have come but no build has shown yet."""
    p = os.path.join(ROOT, 'content', 'news.json')
    if not os.path.exists(p): return []
    items = [x for x in json.load(open(p, encoding='utf-8')).get('items', []) if x.get('title')]
    if not any(x.get('live_at') for x in items): return ['first v15 run'] if items else []
    return [x['title'][:60] for x in items if not x.get('live_at') and due(x, today, now_hm)] + labels_pending(today, now_hm)   # v98

def clip(s, n):
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0] + '…'

def stamp_live(today, now_hm):
    """v15: gives newly shown stories a live_at, and queues instant notifications. Writes content/news.json if it changed."""
    p = os.path.join(ROOT, 'content', 'news.json')
    if not os.path.exists(p): return
    data = json.load(open(p, encoding='utf-8'))
    items = [x for x in data.get('items', []) if x.get('title')]
    migrating = not any(x.get('live_at') for x in items)
    recent = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M:%SZ')
    now, fresh, changed = utc_now(), [], False
    for x in items:
        if x.get('live_at') or not due(x, today, now_hm): continue
        if migrating and (x.get('added_at') or '') < recent:
            x['live_at'] = at_nine(x['date'])                            # already on the site before v15
        else:
            x['live_at'] = now; fresh.append(x)
            x.setdefault('id', re.sub(r'[^a-z0-9]+', '-', x['title'].lower()).strip('-')[:60]); WENT.append(x)
        changed = True
    for x in fresh:
        if x.get('push') == 'instant' and not x.get('pushed_at'):
            x.setdefault('id', re.sub(r'[^a-z0-9]+', '-', x['title'].lower()).strip('-')[:60])
            x['pushed_at'] = now; PUSH.append(x)
    if changed:
        txt = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
        if txt != open(p, encoding='utf-8').read():
            open(p, 'w', encoding='utf-8').write(txt); WRITTEN.append('content/news.json')

def push_jobs():
    """v127 (23 Dec 2026): every story that goes live. push_news.py waits until it is on the site and tells the backend, and the
    backend alerts the subscribers (Code-Blog v45: every story, unless it says "notify": false). The words and the picture are
    only used from here when the backend is older than that. Before, a story was told only when its box was ticked."""
    jobs = []
    for x in WENT:
        img = str(x.get('image_wide') or x.get('image') or ''); img = SITE + img if img.startswith('/') else ''
        jobs.append({'title': clip(x.get('push_title') or x['title'], 90), 'message': clip(strip_marks(x.get('push_text') or x.get('take') or x.get('summary') or ''), 200),
                     'url': f'{SITE}/news/#{x["id"]}', 'image': img, 'audience': 'all' if x.get('push_audience') == 'all' else 'blog', 'ids': [x['id']]}
                    | ({'quiet': True} if x.get('notify') is False else {}) | ({'hourly': True} if x.get('notify') is True else {}))
    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        with open(out, 'a', encoding='utf-8') as f: f.write('push_news=' + json.dumps(jobs, ensure_ascii=True) + '\n')
    for j in jobs: print(f'Going live{" (no alert, as chosen)" if j.get("quiet") else ", subscribers are told"}: {j["title"]}')
    return jobs

# v62 (10 Dec 2026): a story taken off the site stays off. content/news.json keeps "removed" (story id -> UTC time), written
# by the Content Creator's Remove, or listed in REMOVE below. On every build, a story whose id is in "removed" leaves
# "items" unless it was saved again after that time (a story put back on purpose). So an old copy of news.json uploaded
# later can no longer bring a removed story back, and a removal needs no zip of its own.
REMOVE = {
    'iamai-wants-trai-s-telecom-ai-rules-lighter-while-iff-wanted': '2026-12-10T02:20:00Z',   # Neeraj, 10 Dec 2026
}

def apply_removals():
    p = os.path.join(ROOT, 'content', 'news.json')
    if not os.path.exists(p): return []
    raw = open(p, encoding='utf-8').read(); data = json.loads(raw)
    rem = data.get('removed') if isinstance(data.get('removed'), dict) else {}
    for k, t in REMOVE.items():
        if k not in rem: rem[k] = t
    try:                                                              # v67: requests from the Creator (_remove/news-<id>.json)
        import removals
        for k, t in removals.news_removals().items():
            if k not in rem or rem[k] < t: rem[k] = t
        req_pics = removals.news_pictures()
        req_pics += [re.sub(r'\.(\w+)$', '-tall.' + e, x) for x in list(req_pics) for e in ('webp', 'png', 'jpg') if not x.endswith('-tall.' + e)]   # v92: and its tall news60 copy
        req_pics += [re.sub(r'(-tall)?\.\w+$', '-wide.jpg', x) for x in list(req_pics) if not x.endswith('-wide.jpg')]   # v101: and its 1200 px copy
    except Exception as e:
        print('News removal requests skipped: ' + str(e)); req_pics = []
    keep, gone = [], []
    for x in data.get('items', []):
        xid = x.get('id') or re.sub(r'[^a-z0-9]+', '-', str(x.get('title', '')).lower()).strip('-')[:60]
        t = rem.get(xid)
        if t and (x.get('saved_at') or x.get('added_at') or '') <= t: gone.append(x); continue
        keep.append(x)
    data['items'] = keep
    if rem: data['removed'] = rem
    txt = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
    if txt != raw:
        open(p, 'w', encoding='utf-8').write(txt); WRITTEN.append('content/news.json')
    for x in gone:
        _xid = x.get('id') or re.sub(r'[^a-z0-9]+', '-', str(x.get('title', '')).lower()).strip('-')[:60]
        _wf = os.path.join(ROOT, 'assets', 'home', 'news-' + _xid + '-wide.jpg')          # v101: and its 1200 px copy
        if os.path.exists(_wf): os.remove(_wf); WRITTEN.append('assets/home/news-' + _xid + '-wide.jpg (deleted)')
        for key in ('image', 'image_tall'):                           # v92: the tall news60 picture goes with its story
            img = str(x.get(key) or '')
            if img.startswith('/assets/home/news-') and not any(y.get('image') == img or y.get('image_tall') == img for y in keep):
                f = os.path.join(ROOT, img.lstrip('/'))
                if os.path.exists(f): os.remove(f); WRITTEN.append(img.lstrip('/') + ' (deleted)')
        print('News removed from the site:', x.get('title', '')[:80])
    for img in req_pics:                                              # v67: the story may already be out of news.json
        f = os.path.join(ROOT, img.lstrip('/'))
        if os.path.exists(f) and not any(y.get('image') == img or y.get('image_tall') == img for y in keep):
            os.remove(f); WRITTEN.append(img.lstrip('/') + ' (deleted)'); print('News picture removed:', img)
    return gone

def load(today, live_slugs, now_hm='23:59'):
    p = os.path.join(ROOT, 'content', 'news.json')
    if not os.path.exists(p): return []
    items = [x for x in json.load(open(p, encoding='utf-8')).get('items', []) if due(x, today, now_hm) and x.get('title')]   # v15: date and time
    for x in items:                                                   # v36: research markers like [2.1.3] never reach readers
        for k in ('summary', 'take', 'brief'):
            if isinstance(x.get(k), str): x[k] = re.sub(r'\s*\[(?:\d+(?:\.\d+)+)(?:\s*,\s*\d+(?:\.\d+)+)*\]', '', x[k])
    for x in items:
        x.setdefault('id', re.sub(r'[^a-z0-9]+', '-', x['title'].lower()).strip('-')[:60])
        if x.get('topic') not in TONE: x['topic'] = 'Marketing'
        m = re.match(r'^/blog/([a-z0-9-]+)/$', x.get('deep') or '')
        if m and m.group(1) not in live_slugs: x['deep'] = ''          # don't link a post that isn't live yet
    items.sort(key=lambda x: x.get('live_at') or x.get('added_at') or '', reverse=True)   # v11/v15: same date: the story that went live last comes first
    items.sort(key=lambda x: x['date'], reverse=True)
    return items

# ------------------------------------------------------------------ the "Latest in" bar
def bar_html(items, posts):
    """CSS-only tabs (radio inputs), so it works without JavaScript and costs nothing to load."""
    def post_item(p): return {'href': f'/blog/{p["slug"]}/', 'k': p['category_label'], 't': p['title'], 'd': p['date'], 'own': True}
    def news_item(x): return {'href': f'/news/{x["id"]}/' if SAFE_ID.match(str(x.get('id') or '')) else f'/news/#{x["id"]}', 'k': x.get('region') if x.get('region') not in (None, 'Global') else x['topic'], 't': x['title'], 'd': x['date'], 'own': False}
    trending = [news_item(x) for x in items if x.get('trending')][:4] + [post_item(p) for p in posts[:4]]
    trending.sort(key=lambda r: r['d'], reverse=True)
    tabs = [('trending', 'Trending', trending[:8]), ('news', 'News', [news_item(x) for x in items[:8]])]
    for topic, _, _ in TOPICS:
        rows = [news_item(x) for x in items if x['topic'] == topic][:5] + [post_item(p) for p in posts if CAT_TOPIC.get(p['category']) == topic][:4]
        rows.sort(key=lambda r: r['d'], reverse=True)
        tabs.append((topic.lower(), topic, rows[:8]))
    def lis(rows, dup):
        t = ' tabindex="-1"' if dup else ''
        return ''.join(f'<li><a href="{esc(r["href"])}"{t}><b>{esc(r["k"])}</b>{esc(r["t"])}<time datetime="{r["d"]}">{short(r["d"])}</time></a></li>' for r in rows)
    inputs = ''.join(f'<input type="radio" name="wireTab" id="wt-{k}" class="wire-r"{" checked" if i == 0 else ""}>' for i, (k, _, _) in enumerate(tabs))
    labels = ''.join(f'<label for="wt-{k}">{esc(n)}</label>' for k, n, _ in tabs)
    panels = ''.join(f'<div class="wire-p wire-p--{k}"><div class="wire-track" style="--n:{max(len(r), 1)}"><ul>{lis(r, False)}</ul><ul aria-hidden="true">{lis(r, True)}</ul></div></div>' for k, _, r in tabs)
    return (f'<div class="wire-bar" role="region" aria-label="Latest headlines"><div class="wire-in">{inputs}'
            f'<span class="wire-live" aria-hidden="true"><i></i>Latest in</span><div class="wire-tabs">{labels}</div>'
            f'<div class="wire-panels">{panels}</div><a class="wire-all" href="/news/">All news</a></div></div>')

def add_bar(s, bar, rel):
    """Puts the bar right under the menu of blog, news and learn pages (not posts' AMP copies, not tools)."""
    rel = rel.replace('\\', '/')
    if not re.match(r'^(blog|news|learn)(/|$)', rel) or '/amp' in rel: return s
    if '<!--WIRE-BAR-->' in s: return between(s, '<!--WIRE-BAR-->', '<!--/WIRE-BAR-->', bar)
    m = re.search(r'<div class="mobile-menu" id="mobileMenu">.*?</div>\n?', s, re.S)
    if not m: return s
    return s[:m.end()] + '<!--WIRE-BAR-->' + bar + '<!--/WIRE-BAR-->\n' + s[m.end():]

# ------------------------------------------------------------------ homepage: "The wire" bento carousel
def load_slides(today, pictures=False):
    """v7: your own offers and launches (content/home-carousel.json), live between their start and end dates. v127: a headline is enough; the
    homepage shows words only, so a picture is asked for only where one is shown (pictures=True)."""
    p = os.path.join(ROOT, 'content', 'home-carousel.json')
    if not os.path.exists(p): return []
    try: slides = json.load(open(p, encoding='utf-8')).get('slides', [])
    except Exception as e: print('home-carousel.json not read: ' + str(e)); return []
    ok = []
    for x in slides:
        if x.get('active') is False or not x.get('image' if pictures else 'title'): continue
        if x.get('start') and x['start'] > today: continue
        if x.get('end') and x['end'] < today: continue
        ok.append(x)
    return sorted(ok, key=lambda x: int(x.get('position') or 99))

def slide_html(x):
    size = x.get('size') if x.get('size') in ('tall', 'wide', 'xl') else ''
    link = x.get('link') or '/'
    ext = re.match(r'^https?://', link) and not re.match(r'^https?://(www\.)?labsnmx\.com', link)
    cap = ''
    if x.get('title') or x.get('kicker'):
        cap = f'<span class="hn-gcap">{"<b>" + esc(x["kicker"]) + "</b>" if x.get("kicker") else ""}{esc(x.get("title") or "")}</span>'
    return (f'<a class="hn-card hn-card--graphic{" hn-card--" + size if size else ""}" href="{esc(link)}"{" target=\"_blank\" rel=\"noopener\"" if ext else ""}>'
            f'<img src="{esc(x["image"])}" alt="{esc(x.get("alt") or x.get("title") or "")}" width="{int(x.get("width") or 600)}" height="{int(x.get("height") or 430)}" loading="lazy" decoding="async">{cap}</a>')

BRIEF_WORDS = 30          # v28: the homepage brief is never longer than this
WIRE_HOURS  = 24          # v28: the rolling window the homepage shows
WIRE_MIN    = 6           # if fewer stories than this broke in the window, fall back to the newest ones
WIRE_MAX    = 12

def no_codes(s):
    """v134: an AI chat's own reference codes, which it leaves behind when an answer is copied."""
    s = re.sub(r'[\ue000-\uf8ff]', '', str(s or ''))
    s = re.sub(r'\s*:contentReference\[oaicite:\d+\](\{[^}]*\})?', '', s)
    s = re.sub(r'\s*(?:file)?cite(?:turn\d+[a-z]+\d+)+', '', s)
    return re.sub(r'\s*\u3010[^\u3011]{1,60}\u3011', '', s)

def rich(s):
    """v134: the same text for a story's own page, where [words](address) becomes a real link."""
    out, at, s = '', 0, no_codes(s)
    for m in re.finditer(r'\[([^\[\]\n]{1,140})\]\((https?://[^)\s]+)\)', s):
        a, b = s[at:m.start()], esc(m.group(1)); at = m.end()
        a = strip_marks('\x01' + a + '\x01'); out += esc(a).replace('\x01', '') + '<a href="' + esc(m.group(2)) + '" target="_blank" rel="noopener">' + b + '</a>'
    tail = strip_marks('\x01' + s[at:]).replace('\x01', '')
    return out + esc(tail)

def story_sources(x):
    """v134: every source the desk used, not only the first: the origin, the pages linked in the text, the independent reports."""
    L, seen = [], set()
    key = lambda u: re.sub(r'^https?://(www\.)?', '', str(u)).split('#')[0].split('?ref_src')[0].rstrip('/').lower()
    def add(name, u):
        u = str(u or '').strip()
        if u.startswith('http') and key(u) not in seen: seen.add(key(u)); L.append((strip_marks(name) or re.sub(r'^https?://(www\.)?', '', u).split('/')[0], u))
    add(x.get('source') or source_name(x), x.get('url')); first = list(L)
    for t, u in re.findall(r'\[([^\[\]\n]{1,140})\]\((https?://[^)\s]+)\)', str(x.get('summary') or '') + ' ' + str(x.get('full') or '')): add(t, u)
    for y in x.get('reported_by') or []:
        if isinstance(y, dict): add(y.get('source'), y.get('url'))
    a = lambda n, u: '<a href="' + esc(u) + '" target="_blank" rel="noopener">' + esc(n) + '</a>'
    more = L[len(first):][:4]
    return ('<p class="ns-src">Source: ' + a(*first[0]) + ('. Also read: ' + ', '.join(a(n, u) for n, u in more) if more else '') + '</p>\n') if first else ''

def strip_marks(s):
    """Citation markers ([2.1.3], [3-9]) belong on the news page, never in a 30-word brief."""
    s = no_codes(s)
    s = re.sub(r'\[([^\[\]\n]{1,140})\]\((https?://[^)\s]+)\)', r'\1', s)      # v134: a link's words, never its raw brackets
    s = re.sub(r'\[[0-9][0-9.,\s\u2013-]*\]', '', s)
    s = re.sub(r'\s+([.,;:!?])', r'\1', s)             # the marker took its space with it
    return re.sub(r'\s+', ' ', s).strip()

def brief_of(x, n=BRIEF_WORDS):
    """v28: an Inshorts-style brief - whole sentences, never more than n words.
    Uses the story's own "brief" when the desk wrote one, otherwise builds one from the summary:
    as many complete sentences as fit, and only if even the first will not fit does it trim mid-sentence."""
    s = strip_marks(x.get('brief') or x.get('summary') or x.get('take') or '')
    if not s: return ''
    own = ' '.join(str(x.get(k) or '') for k in ('title', 'summary', 'full'))
    s = re.sub(r'(\d)\.\s+(\d)', lambda m: m.group(1) + '.' + m.group(2) if m.group(1) + '.' + m.group(2) in own else m.group(0), s)     # v128
    if len(s.split()) <= n: return s
    out, used = [], 0
    for sent in re.findall(r'\S.*?(?:[.!?]+(?=\s|$)|$)', s, flags=re.S):
        w = len(sent.split())
        if used + w > n: break
        out.append(sent.strip()); used += w
    if out: return ' '.join(out).strip()
    return ' '.join(s.split()[:n]).rstrip(' ,;:.\u2013-') + '\u2026'

def live_dt(x):
    """When the story went live, as an aware UTC datetime. Falls back to its date at 09:00 India time."""
    for k in ('live_at', 'added_at'):
        v = str(x.get(k) or '')
        if v:
            try: return dt.datetime.fromisoformat(v.replace('Z', '+00:00'))
            except ValueError: pass
    try: return dt.datetime.fromisoformat(x['date'] + 'T09:00:00').replace(tzinfo=IST)
    except Exception: return dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)

def ago(d, now):
    """"12 minutes ago", "3 hours ago", "Yesterday" - what a rolling window should say."""
    secs = max(0, int((now - d).total_seconds()))
    if secs < 120: return 'Just now'
    if secs < 3600: return f'{secs // 60} minutes ago'
    if secs < 7200: return 'An hour ago'
    if secs < 86400: return f'{secs // 3600} hours ago'
    if secs < 172800: return 'Yesterday'
    return f'{secs // 86400} days ago'

def wire_window(items, now=None, hours=WIRE_HOURS):
    """v28: the rolling window. Returns (stories, True) when the window alone filled the strip,
    and (stories, False) when it had to reach further back to have something to show."""
    now = now or dt.datetime.now(dt.timezone.utc)
    cut = now - dt.timedelta(hours=hours)
    fresh = [x for x in items if live_dt(x) >= cut]
    if len(fresh) >= WIRE_MIN: return fresh[:WIRE_MAX], True
    return items[:max(WIRE_MIN, len(fresh))][:WIRE_MAX], False     # had to reach past the window

def brief_card(x, now):
    img = (f'<span class="hw-img"><img src="{esc(x["image"])}" alt="{esc(x.get("image_alt") or "")}" '
           f'width="640" height="400" loading="lazy" decoding="async"></span>') if x.get('image') else ''
    return (f'<a class="hw-card hw-card--{TONE[x["topic"]]}{" hw-card--pic" if img else ""}" href="/news/#{esc(x["id"])}">{img}'
            f'<span class="hw-top"><b>{esc(x["topic"])}</b>'
            f'<time datetime="{esc(x.get("live_at") or x["date"])}">{esc(ago(live_dt(x), now))}</time></span>'
            f'<span class="hw-ttl">{esc(x["title"])}</span>'
            f'<span class="hw-brief">{esc(brief_of(x))}</span>'
            f'<span class="hw-src">{esc(x["source"])}</span></a>')

def home_news_html(items, posts, bar, today=None, now=None):   # bar: built for other pages, not repeated here
    """v28: the homepage wire. A rolling WIRE_HOURS-hour window of what the desk published, each story
    in BRIEF_WORDS words or fewer, so the homepage reads like a news brief rather than a blog index.
    Rebuilt by this script on every publish, so it is never out of step with /news/."""
    now = now or dt.datetime.now(dt.timezone.utc)
    picked, in_window = wire_window(items, now)
    cards = [brief_card(x, now) for x in picked]
    for x in load_slides(today or (items[0]['date'] if items else '9999-12-31'), pictures=True):   # v7: graphic slides keep their places
        cards.insert(max(0, min(len(cards), int(x.get('position') or 99) - 1)), slide_html(x))
    kick = f'Last {WIRE_HOURS} hours' if in_window else 'Latest stories'
    sub = (f'Every story the desk published in the last {WIRE_HOURS} hours, in {BRIEF_WORDS} words or fewer.'
           if in_window else
           f'A quiet {WIRE_HOURS} hours, so here is the newest from the desk, in {BRIEF_WORDS} words or fewer.')
    freshest = ago(live_dt(picked[0]), now).lower() if picked else ''
    return (f'\n<section class="hn hw" id="latest" aria-labelledby="hn-h">\n  <div class="hn-in">\n'
            f'    <div class="hn-top"><div><p class="hn-kick"><i aria-hidden="true"></i>The wire \u00b7 {esc(kick)}'
            f'{" \u00b7 newest " + esc(freshest) if freshest else ""}</p>'
            f'<h2 id="hn-h">Latest in design, AI and marketing</h2>'
            f'<p class="hn-sub">{esc(sub)} Tap any one for the full story and our take.</p></div>'
            f'<div class="hn-acts"><a class="hn-all" href="/news/">All news</a><div class="hn-arrows">'
            f'<button type="button" class="hn-arrow" data-hn="-1" aria-label="Scroll back">&#8249;</button>'
            f'<button type="button" class="hn-arrow" data-hn="1" aria-label="Scroll forward">&#8250;</button></div></div></div>\n'
            f'    <div class="hn-track hw-track" id="hnTrack" tabindex="0" aria-label="Latest stories, scroll sideways">{"".join(cards)}</div>\n'
            f'  </div>\n</section>\n')

# ------------------------------------------------------------------ the news page (v29: bento)
LATEST_HOURS = 36        # a story wears the "Latest" badge for this long after it goes live


def live_dt_news(x):
    """When the story actually appeared, as an aware datetime."""
    for k in ('live_at', 'added_at'):
        v = str(x.get(k) or '')
        if v:
            try:
                d = dt.datetime.fromisoformat(v.replace('Z', '+00:00'))
                return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
            except ValueError:
                pass
    try:
        return dt.datetime.strptime(x['date'], '%Y-%m-%d').replace(hour=9, tzinfo=IST)
    except Exception:
        return dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)


def is_fresh(x, now, hours=LATEST_HOURS):
    return (now - live_dt_news(x)).total_seconds() <= hours * 3600


# ------------------------------------------------------------------ v97: the labels decide themselves
# v97 (15 Dec 2026): Latest, Trending, Developing and Breaking are worked out by the build, never ticked by hand. A newsroom
# ranks by news values: how new it is, how many independent outlets carry it (corroboration), how close it is to the origin,
# and whether it is still moving (follow-ups on the same story). Reader attention ("reads": most read, shared) joins when it
# is known.
# v98 (15 Dec 2026): every label has a time limit, so no story wears one for ever. The limits follow newsroom practice:
# a breaking tag comes off within hours (Facebook's breaking indicator lasts 6 hours; Global Voices takes BREAKING out of
# a headline within 2), "developing" is for a story that is still moving (ABC: "This is a developing story"), and Trending
# is what readers are on now, not last week.
#   Breaking    new in the last 6 hours and carried by 3 or more outlets. Rare on purpose. Off after 6 hours.
#   Developing  the newest story of a thread (same company or product) with another story in the 72 hours before it, itself
#               under 48 hours old. Off after 48 hours, or as soon as a newer story on the thread arrives.
#   Trending    the top 6 of the last 48 hours by score (40 or more), and always the top 2 of the last 72 hours, so the list
#               is only empty when nothing has run for 3 days. Off after 48 hours (72 for the top 2).
#   Latest      went live in the last 36 hours (unchanged).
# The 30-minute check (build.py --due) rebuilds the moment any label would change (news/labels.json holds the last set), the
# nightly run checks them all again, and every badge carries its own end time (data-exp), so a page that is still open, or
# served from a cache, drops it on time too.
ENTITIES = ['google', 'gemini', 'youtube', 'search console', 'ai mode', 'ai overviews', 'apple', 'samsung', 'openai', 'chatgpt', 'anthropic', 'claude',
            'meta', 'instagram', 'whatsapp', 'threads', 'adobe', 'figma', 'canva', 'affinity', 'microsoft', 'amazon', 'flipkart', 'blinkit', 'zepto',
            'swiggy', 'zomato', 'eternal', 'nykaa', 'tata', 'reliance', 'netflix', 'spotify', 'linkedin', 'pinterest', 'x ', 'docker', 'xbox', 'gta']
BUZZ_HALF_LIFE_H = 30.0
LAB_BREAK_H, LAB_DEV_H, LAB_THREAD_H, LAB_TREND_H, LAB_TREND_FLOOR_H, LAB_TREND_N = 6, 48, 72, 48, 72, 6


def story_dt(x, now):
    try:
        d = dt.datetime.fromisoformat(when_iso(x))
        return d if d <= now else min(live_dt_news(x), now)
    except Exception:
        return min(live_dt_news(x), now)


def entities_of(x):
    t = (' ' + str(x.get('title') or '') + ' ' + str(x.get('tag') or '') + ' ').lower()
    t = re.sub(r'[^a-z0-9 ]+', ' ', t); t = ' ' + re.sub(r'\s+', ' ', t) + ' '
    return {e.strip() for e in ENTITIES if (' ' + e.strip() + ' ') in t}


def iso_z(d):
    return d.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def auto_labels(items, now):
    """Sets x['trending'], x['developing'], x['breaking'], x['updates'], x['score'], x['why'] and x['label_exp'] on every story."""
    ents = {x['id']: entities_of(x) for x in items}
    sdt = {x['id']: story_dt(x, now) for x in items}
    rows = []
    for x in items:
        age = max(0.0, (now - sdt[x['id']]).total_seconds() / 3600.0)
        out = len({str(r.get('source') or r.get('url') or '').lower() for r in (x.get('reported_by') or []) if isinstance(r, dict)})
        cover = 1 + out
        plat = str((x.get('origin') or {}).get('platform') or '')
        auth = 1.0 if plat in ('Newsroom', 'Regulator', 'Product blog', 'Executive', 'Official channel') else 0.5
        thread = [y for y in items if y is not x and ents[y['id']] & ents[x['id']] - {'x'}
                  and abs((sdt[y['id']] - sdt[x['id']]).total_seconds()) <= LAB_THREAD_H * 3600]
        try: buzz = float(x.get('reads') or 0)
        except (TypeError, ValueError): buzz = 0.0
        rec = 0.5 ** (age / BUZZ_HALF_LIFE_H)
        manual = 15 if (x.get('trending') and age <= LAB_TREND_H) else 0          # v98: a hand-ticked Trending helps for 48 hours only
        score = 40 * rec + 12 * min(cover, 4) + 10 * auth + 12 * min(len(thread), 3) + min(buzz, 40) + manual
        rows.append((x, age, cover, thread, score))
    by_score = lambda L: sorted(L, key=lambda r: r[4], reverse=True)
    top48 = [r[0]['id'] for r in by_score([r for r in rows if r[1] <= LAB_TREND_H and r[4] >= 40])[:LAB_TREND_N]]
    floor = [r[0]['id'] for r in by_score([r for r in rows if r[1] <= LAB_TREND_FLOOR_H])[:2]]
    hot = set(top48) | set(floor)
    for x, age, cover, thread, score in rows:
        t0 = sdt[x['id']]
        newest = all(sdt[y['id']] <= t0 for y in thread)
        x['breaking'] = bool(age <= LAB_BREAK_H and cover >= 3)
        x['developing'] = bool(thread and newest and age <= LAB_DEV_H)
        x['trending'] = bool(x['id'] in hot or x['breaking'])
        exp = {}
        if x['breaking']: exp['breaking'] = iso_z(t0 + dt.timedelta(hours=LAB_BREAK_H))
        if x['developing']: exp['developing'] = iso_z(t0 + dt.timedelta(hours=LAB_DEV_H))
        if x['trending']: exp['trending'] = iso_z(t0 + dt.timedelta(hours=LAB_TREND_FLOOR_H if x['id'] in floor else LAB_TREND_H if x['id'] in top48 else LAB_BREAK_H))
        exp['fresh'] = iso_z(live_dt_news(x) + dt.timedelta(hours=LATEST_HOURS))
        x['label_exp'] = exp
        x['updates'] = len(thread) + 1 if thread else 0
        x['thread_ids'] = [y['id'] for y in sorted(thread, key=lambda y: sdt[y['id']], reverse=True)][:4]
        x['score'] = round(score, 1)
        why = []
        if cover > 1: why.append('carried by %d outlets' % cover)
        if thread: why.append('%d other stor%s on the same thing' % (len(thread), 'y' if len(thread) == 1 else 'ies'))
        if age < 48: why.append('new today' if age < 24 else 'new yesterday')
        x['why'] = ' · '.join(why)
    return items


def label_state(items, now):
    """v98: the labels each story wears right now, e.g. {"id": "bdtn"} (breaking, developing, trending, latest)."""
    return {x['id']: ''.join(k for k, on in (('b', x.get('breaking')), ('d', x.get('developing')), ('t', x.get('trending')), ('n', is_fresh(x, now))) if on)
            for x in items}


def labels_pending(today, now_hm):
    """v98, for `build.py --due`: a rebuild is due when any story would gain or lose a label now."""
    try:
        items = load(today, set(), now_hm)
        now = dt.datetime.now(dt.timezone.utc)
        auto_labels(items, now)
        new = label_state(items, now)
        p = os.path.join(ROOT, 'news', 'labels.json')
        if not os.path.exists(p): return ['labels: first check'] if items else []
        old = (json.load(open(p, encoding='utf-8')) or {}).get('labels') or {}
        diff = sorted(i for i in set(old) | set(new) if old.get(i, '') != new.get(i, ''))
        return ['labels changed on ' + ', '.join(d[:40] for d in diff[:4]) + (' and %d more' % (len(diff) - 4) if len(diff) > 4 else '')] if diff else []
    except Exception as e:
        return ['label check failed (' + str(e)[:80] + '), building to be safe']


# v98: removes a label from the page once its time is up (cards, chips, story pages, Top news), and shows "3 hours ago"
# on stories under a day old, like a newsroom's front page. The build takes the label off for good on its next run.
LABEL_JS = """<script>
(function(){
  var now = Date.now(), Q = function(s, r){ return [].slice.call((r || document).querySelectorAll(s)); };
  function gone(e){ var t = Date.parse(e.getAttribute('data-exp') || ''); return t && t < now; }
  Q('[data-exp]').forEach(function(e){ if (gone(e)) e.remove(); });
  Q('.nb-card').forEach(function(c){
    [['brk','breaking'],['dev','dev'],['hot','trending'],['new','fresh']].forEach(function(k){
      var t = Date.parse(c.getAttribute('data-' + k[0] + '-exp') || ''); if (t && t < now) c.setAttribute('data-' + k[1], '0');
    });
  });
  Q('.nb-chip').forEach(function(b){
    var f = b.getAttribute('data-filter'), a = {fresh:'fresh', trending:'trending', developing:'dev'}[f]; if (!a) return;
    var n = Q('.nb-card[data-' + a + '="1"]').length, sp = b.querySelector('span'); if (sp) sp.textContent = n; if (!n) b.hidden = true;
  });
  Q('time[data-rel]').forEach(function(t){
    var d = Date.parse(t.getAttribute('datetime') || ''); if (!d) return; var m = Math.round((now - d) / 60000); if (m < 0 || m >= 1440) return;
    t.title = t.textContent; t.textContent = m < 60 ? (m <= 1 ? 'Just now' : m + ' minutes ago') : (Math.floor(m / 60) === 1 ? '1 hour ago' : Math.floor(m / 60) + ' hours ago');
  });
})();
</script>"""


def tile_size(i, x, fresh):
    """Bento rhythm, but earned rather than assigned: a tile only grows if it has something
       to fill it with. A short story on a wide tile is what makes a bento grid look broken."""
    img = bool(x.get('image'))
    body = len(strip_marks(x.get('summary') or '')) + len(str(x.get('take') or ''))
    roomy = body > 260
    if i == 0:
        return 'lead' if img else ('wide' if roomy else '')
    if i % 7 == 3 and roomy:
        return 'wide'
    if i % 5 == 2 and img:
        return 'tall'
    return ''


# v57 (9 Dec 2026): a story whose origin is a post (X, LinkedIn, Instagram, Threads, YouTube) shows that post in its card.
# The markup is the same <figure class="sx"> the blog uses: a plain link card that /assets/social-embeds.js turns into
# the live X or Instagram post when it comes near the screen; LinkedIn, Threads and YouTube are ordinary lazy iframes.
SOCIAL_RE = re.compile(r'^https://(?:www\.|mobile\.|[a-z]{2}\.)?(?:(?:x|twitter)\.com/\w{1,15}/status(?:es)?/\d+|linkedin\.com/(?:posts/[^\s?#]+|(?:embed/)?feed/update/urn:li:(?:activity|share|ugcPost):\d+)'
                       r'|instagram\.com/(?:p|reel)/[\w-]+|threads\.(?:net|com)/@[\w.]+/post/[\w-]+|youtube\.com/(?:watch\?v=[\w-]{11}|shorts/[\w-]{11})|youtu\.be/[\w-]{11})', re.I)
SX_NAME = {'x': 'X', 'instagram': 'Instagram', 'linkedin': 'LinkedIn', 'threads': 'Threads', 'youtube': 'YouTube'}
SX_ICON = {'x': '<svg viewBox="0 0 24 24"><path d="M17.8 3h3.1l-6.8 7.7L22 21h-6.2l-4.9-6.4L5.3 21H2.2l7.3-8.3L2 3h6.4l4.4 5.8L17.8 3zm-1.1 16.2h1.7L7.4 4.7H5.6l11.1 14.5z"/></svg>',
           'instagram': '<svg viewBox="0 0 24 24"><path d="M12 7.3A4.7 4.7 0 1 0 12 16.7 4.7 4.7 0 0 0 12 7.3zm0 7.7a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm4.9-7.9a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0zM12 4.2c2.5 0 2.8 0 3.8.1 2.6.1 3.8 1.3 3.9 3.9.1 1 .1 1.3.1 3.8s0 2.8-.1 3.8c-.1 2.6-1.3 3.8-3.9 3.9-1 .1-1.3.1-3.8.1s-2.8 0-3.8-.1c-2.6-.1-3.8-1.3-3.9-3.9-.1-1-.1-1.3-.1-3.8s0-2.8.1-3.8C4.4 5.6 5.6 4.4 8.2 4.3c1-.1 1.3-.1 3.8-.1z"/></svg>',
           'linkedin': '<svg viewBox="0 0 24 24"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.7-2 4 0 4.7 2.6 4.7 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9z"/></svg>',
           'threads': '<svg viewBox="0 0 24 24"><path d="M12.2 22c-5.4 0-8.9-3.4-8.9-10S6.8 2 12.2 2c4.1 0 7 2 8.2 5.6l-2 .6c-.9-2.8-3-4.2-6.2-4.2-4.2 0-6.7 2.7-6.7 8s2.5 8 6.7 8c3.4 0 5.6-1.7 5.6-4.2 0-1.8-1.1-3-3-3.4-.3 2.4-1.9 3.9-4.4 3.9-2.2 0-3.8-1.3-3.8-3.2 0-2.1 1.8-3.4 4.6-3.4.6 0 1.2 0 1.7.1-.2-1.4-1-2.1-2.5-2.1-1.1 0-2 .4-2.6 1.2l-1.6-1.2c.9-1.3 2.4-2 4.2-2 2.7 0 4.3 1.6 4.6 4.5 2.4.8 3.7 2.6 3.7 5 0 3.7-3.1 6.3-7.6 6.3zm-.4-9.5c-1.6 0-2.5.5-2.5 1.4 0 .8.7 1.3 1.8 1.3 1.4 0 2.3-.9 2.5-2.5-.6-.1-1.2-.2-1.8-.2z"/></svg>',
           'youtube': '<svg viewBox="0 0 24 24"><path d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8zM9.8 15.1V8.9l5.8 3.1-5.8 3.1z"/></svg>'}


def post_url(x):
    """The post to show: the story's own embed, else its origin or source link if that is a post."""
    for u in (x.get('embed'), (x.get('origin') or {}).get('url'), x.get('url')):
        u = str(u or '').strip()
        if u and SOCIAL_RE.match(u):
            return u
    return ''


def post_figure(u, who):
    low = u.lower()
    plat = ('x' if re.search(r'//(?:www\.|mobile\.)?(?:x|twitter)\.com/', low) else 'instagram' if 'instagram.com/' in low else
            'linkedin' if 'linkedin.com/' in low else 'threads' if re.search(r'threads\.(?:net|com)/', low) else 'youtube')
    name, href = SX_NAME[plat], u.split('?')[0] if plat != 'youtube' else u
    card = ('<a href="' + esc(href if plat != 'x' else re.sub(r'^https://(?:www\.|mobile\.)?x\.com/', 'https://twitter.com/', href)) + '" target="_blank" rel="noopener">'
            '<span class="sx-ic" aria-hidden="true">' + SX_ICON[plat] + '</span><span class="sx-l1">' + esc('Post' + (' by ' + who if who else '')) + '</span>'
            '<span class="sx-l2">Open it on ' + name + '</span></a>')
    if plat == 'x':
        inner = '<blockquote class="twitter-tweet sx-fallback" data-dnt="true">' + card + '</blockquote>'
    elif plat == 'instagram':
        inner = ('<blockquote class="instagram-media sx-fallback" data-instgrm-permalink="' + esc(href) + '" data-instgrm-version="14" data-instgrm-captioned>'
                 + card + '</blockquote>')
    elif plat == 'linkedin':
        m = re.search(r'urn:li:(activity|share|ugcPost):(\d+)', u) or re.search(r'(activity|share|ugcPost)-(\d{15,22})', u)
        if not m:
            inner = '<blockquote class="sx-fallback">' + card + '</blockquote>'
        else:
            inner = ('<iframe class="sx-li" src="https://www.linkedin.com/embed/feed/update/urn:li:' + m.group(1) + ':' + m.group(2)
                     + '" height="560" title="' + esc('Post by ' + (who or 'the author') + ' on LinkedIn') + '" loading="lazy" allowfullscreen></iframe>')
    elif plat == 'threads':
        inner = ('<iframe class="sx-li" src="' + esc(href.rstrip('/') + '/embed') + '" height="540" title="' + esc('Post by ' + (who or 'the author') + ' on Threads')
                 + '" loading="lazy"></iframe>')
    else:
        m = re.search(r'(?:v=|youtu\.be/|shorts/)([\w-]{11})', u)
        inner = ('<div class="video-frame' + (' video-frame--short' if '/shorts/' in u else '') + '"><iframe src="https://www.youtube-nocookie.com/embed/' + esc(m.group(1) if m else '')
                 + '" title="' + esc((who + ' on ' if who else '') + 'YouTube') + '" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe></div>')
    return ('<figure class="sx sx--' + plat + '" data-sx="' + plat + '" data-sx-url="' + esc(href) + '"><div class="sx-embed">' + inner + '</div>'
            '<figcaption><a class="sx-src" href="' + esc(href) + '" target="_blank" rel="noopener">' + esc((who + ' on ' if who else 'View on ') + name) + '</a></figcaption></figure>')


# v80 (14 Dec 2026): news in 60 words, Inshorts-style but fuller. Every story is a headline, the whole story in 60 words
# or fewer, its picture, the NMX take in one line and the original post when there is one. Nothing is clipped on the card.
FEED = True

# v83 (14 Dec 2026): the feed reads like Inshorts - one column, the picture on the left and the story on the right (picture on
# top on a phone), a "short by" line, 60 words, our take, and "Read more at" the source. A story with no picture of its own
# shows the official logo of the brand it is about (only files in /assets/brands), or else a plain tile with the source's name.
BRAND_TILES = [   # (file, words that name it, 'flat' = logo on white, 'chip' = a square app icon)
    ('google', ('google', 'gemini', 'search console'), 'flat'), ('adobe', ('adobe', 'photoshop'), 'flat'),
    ('figma', ('figma',), 'flat'), ('canva', ('canva', 'affinity'), 'chip'), ('apple', ('apple', 'iphone'), 'flat'),
    ('blinkit', ('blinkit',), 'chip'), ('eternal', ('eternal',), 'chip'), ('zomato', ('zomato',), 'chip'),
    ('swiggy', ('swiggy',), 'chip'), ('district', ('district app', 'district by zomato'), 'flat'), ('hyperpure', ('hyperpure',), 'chip')]

def brand_tile(x):
    hay = (str(x.get('title') or '') + ' | ' + str(x.get('source') or '')).lower()
    best = None
    for f, words, kind in BRAND_TILES:
        for w in words:
            m = re.search(r'(?<![a-z])' + re.escape(w) + r'(?![a-z])', hay)
            if m and os.path.exists(os.path.join(ROOT, 'assets', 'brands', f + '.webp')) and (best is None or m.start() < best[0]):
                best = (m.start(), f, kind)
    return best[1:] if best else None

def news_time(x):
    """v84: every story shows its date and time (India). Its own time if set, else when it went live on the site that day."""
    t = str(x.get('time') or '')
    if re.match(r'^\d{2}:\d{2}$', t): return t
    for k in ('live_at', 'added_at', 'saved_at'):
        try: d = dt.datetime.fromisoformat(str(x.get(k) or '').replace('Z', '+00:00')).astimezone(IST)
        except ValueError: continue
        if d.strftime('%Y-%m-%d') == x['date']: return d.strftime('%H:%M')
    return '09:00'

def when_label(x):
    t = news_time(x); h = int(t[:2])
    return label(x) + ', ' + str(h % 12 or 12) + ':' + t[3:] + (' am' if h < 12 else ' pm') + ' IST'

def when_iso(x): return x['date'] + 'T' + news_time(x) + '+05:30'

def source_name(x):
    n = re.sub(r'\s*\(.*?\)\s*', ' ', str(x.get('source') or '')).strip()
    return re.split(r',\s*citing\b|:\s', n)[0].strip() or n

def media_tile(x):
    b = brand_tile(x)
    if b:
        return ('<div class="nb-tile nb-tile--' + b[1] + '" aria-hidden="true"><img src="/assets/brands/' + b[0]
                + '.webp" alt="" loading="lazy" decoding="async"></div>')
    return '<div class="nb-tile nb-tile--src" aria-hidden="true"><span>' + esc(source_name(x)) + '</span></div>'


def bento_card(x, i, now):
    fresh = is_fresh(x, now)
    trend = bool(x.get('trending'))
    size = tile_size(i, x, fresh) if not FEED else ''             # v80: the 60-word feed - every card the same, nothing cut
    reg = {'India': 'in', 'UK': 'uk', 'US': 'us', 'Middle East': 'me', 'Gulf': 'me', 'UAE': 'me'}.get(str(x.get('region') or ''), 'global')
    cls = ['nb-card', 'nb-card--' + TONE[x['topic']]]
    post = post_url(x)                                            # v57: the original post, shown in the card
    if post and size in ('', 'tall', 'wide') and not FEED:
        size = 'post'
    if x.get('image') and size in ('', 'tall') and not FEED:      # v60: a picture sits beside its story, never in a tall, narrow card
        size = 'wide'
    if size:
        cls.append('nb-card--' + size)
    if (fresh or trend) and not x.get('image') and size != 'post' and not FEED:  # v60: colour only on what matters now (trending or just in)
        cls.append('nb-card--wash')

    badges = []
    ex = x.get('label_exp') or {}
    xa = lambda k: (' data-exp="' + ex[k] + '"') if ex.get(k) else ''                  # v98: each label knows when it comes off
    if x.get('breaking'):
        badges.append('<span class="nb-badge nb-badge--brk"' + xa('breaking') + '>Breaking</span>')
    if x.get('developing'):
        badges.append('<span class="nb-badge nb-badge--dev"' + xa('developing') + ' title="' + esc(x.get('why') or '') + '">Developing</span>')
    if fresh:
        badges.append('<span class="nb-badge nb-badge--new"' + xa('fresh') + '>Latest</span>')
    if trend:
        badges.append('<span class="nb-badge nb-badge--hot"' + xa('trending') + '>Trending</span>')
    exps = ''.join(' data-' + a + '-exp="' + ex[k] + '"' for a, k in (('brk', 'breaking'), ('dev', 'developing'), ('hot', 'trending'), ('new', 'fresh')) if ex.get(k))

    fig = ''
    if x.get('image'):
        cr = esc(x.get('image_credit') or '')
        if cr and x.get('image_credit_url'):
            cr = '<a href="' + esc(x['image_credit_url']) + '" target="_blank" rel="noopener">' + cr + '</a>'
        cap = ' '.join(b for b in [esc(x.get('image_caption') or ''),
                                   '<span class="nb-credit">Image: ' + cr + '</span>' if cr else ''] if b)
        tall = str(x.get('image_tall') or '')                      # v92-v93: the 4:5 picture with dark space for news60 on phones
        tall = (' data-tall="' + esc(tall) + '"') if tall.startswith('/assets/home/news-') else ''
        fig = ('<figure class="nb-fig"><img src="' + esc(x['image']) + '" alt="' + esc(x.get('image_alt') or '')
               + '" width="640" height="400"' + tall + ' loading="lazy" decoding="async">'
               + ('<figcaption>' + cap + '</figcaption>' if cap else '') + '</figure>')

    links = ['<a href="' + esc(x['url']) + '" target="_blank" rel="noopener">' + ('Read more at <b>' + esc(source_name(x)) + '</b>' if FEED else 'Source: ' + esc(x['source'])) + '</a>']
    if FEED:                                                       # v81: every card says it opens
        links.insert(0, '<a class="nb-readmore" href="/news/' + esc(x['id']) + '/">' + ('Read the full story' if x.get('full') else 'Open the story') + ' \u203a</a>')
    if x.get('deep'):
        links.append('<a href="' + esc(x['deep']) + '">Our deep dive</a>')
    if x.get('youtube'):
        links.append('<a href="https://www.youtube.com/watch?v=' + esc(x['youtube']) + '" target="_blank" rel="noopener">Watch on YouTube</a>')

    # A big tile carries the whole summary. A small one prefers the desk's own brief, written
    # to 30 words in the Content Creator, and only falls back to clipping the summary when
    # no brief was written. A hand-written line always reads better than a machine cut.
    if FEED or size in ('lead', 'wide', 'tall', 'post'):
        summary = esc(x['summary'])
    else:
        summary = esc(x['brief']) if str(x.get('brief') or '').strip() else esc(clip(x['summary'], 180))
    take = ('<p class="nb-take"><strong>NMX take:</strong> ' + esc(x['take']) + '</p>') if x.get('take') and (FEED or size in ('lead', 'tall')) else ''

    # v60 (9 Dec 2026): no card is taller than two rows of the grid, so long text is trimmed on the card, and a click
    # opens the whole story beside the news (/assets/news-cards.js). The full text rides along, hidden.
    full = esc(x['summary'])
    more = ''
    long = [t.strip() for t in re.split(r'\n\s*\n', str(x.get('full') or '')) if t.strip()]   # v81: the full story
    if long:
        more = ('<div class="nb-more" hidden><p class="nb-lede">' + full + '</p>'
                + ''.join('<p>' + esc(t) + '</p>' for t in long)
                + ('<p class="nb-take"><strong>NMX take:</strong> ' + esc(x['take']) + '</p>' if x.get('take') else '')
                + ('<p class="nb-deeplink"><a href="' + esc(x['deep']) + '">Read our full article on this \u2192</a></p>' if x.get('deep') else '')
                + '</div>')
    elif summary != full or (x.get('take') and not take):
        more = ('<div class="nb-more" hidden><p>' + full + '</p>'
                + ('<p class="nb-take"><strong>NMX take:</strong> ' + esc(x['take']) + '</p>' if x.get('take') else '') + '</div>')
    sx = post_figure(post, str((x.get('origin') or {}).get('name') or (x.get('origin') or {}).get('handle') or x.get('source') or '').strip()) if post else ''
    if FEED:
        tpl = ('<template class="nb-sxt">' + sx + '</template>') if sx else ''
        body = ('<div class="nb-body">'
                + '<p class="nb-meta"><span class="nb-tag">' + esc(x['topic']) + '</span>' + ''.join(badges) + '</p>'
                + '<h3>' + esc(x['title']) + '</h3>'
                + '<p class="nb-by">short by <b>NMX Labs</b> · <time data-rel datetime="' + when_iso(x) + '">' + esc(when_label(x)) + '</time></p>'
                + '<p class="nb-sum">' + summary + '</p>'
                + take + more + tpl
                + '<p class="nb-links">' + ' '.join(links) + '</p>'
                + '</div>')
        return ('<article class="' + ' '.join(cls) + '" id="' + esc(x['id']) + '" data-topic="' + esc(x['topic'].lower())
                + '" data-fresh="' + ('1' if fresh else '0') + '" data-trending="' + ('1' if trend else '0') + '" data-dev="' + ('1' if x.get('developing') else '0') + '"' + exps
                + ' data-region="' + reg + '" data-title="' + esc(x['title']) + '" data-src="' + esc(source_name(x)) + '" data-url="' + esc(x['url']) + '">'
                + '<div class="nb-media">' + (fig or media_tile(x)) + '</div>' + body + '</article>')
    body = ('<div class="nb-body">'
            + '<p class="nb-meta"><span class="nb-tag">' + esc(x['topic']) + '</span>'
            + ''.join(badges)
            + '<time datetime="' + x['date'] + '" title="' + esc(label(x)) + '">' + esc(card_date(x, now)) + '</time></p>'
            + '<h3>' + esc(x['title']) + '</h3>'
            + '<p class="nb-sum">' + summary + '</p>'
            + take + more
            + (sx if size != 'post' else '')
            + '<p class="nb-links">' + (' ' if FEED else ' · ').join(links) + '</p>'
            + '</div>')
    inner = ('<div class="nb-pmain">' + fig + body + '</div><div class="nb-pside">' + sx + '</div>') if size == 'post' else (fig + body)
    return ('<article class="' + ' '.join(cls) + '" id="' + esc(x['id']) + '" data-topic="' + esc(x['topic'].lower())
            + '" data-fresh="' + ('1' if fresh else '0') + '" data-trending="' + ('1' if trend else '0') + '" data-dev="' + ('1' if x.get('developing') else '0') + '"' + exps
            + ' data-region="' + reg + '" data-title="' + esc(x['title']) + '">'
            + inner + '</article>')


def chip_row(items, now):
    n_all = len(items)
    n_new = sum(1 for x in items if is_fresh(x, now))
    n_hot = sum(1 for x in items if x.get('trending'))
    n_dev = sum(1 for x in items if x.get('developing'))
    chips = [('all', 'All', n_all), ('fresh', 'Latest', n_new), ('trending', 'Trending', n_hot), ('developing', 'Developing', n_dev)]
    for t, _, _ in TOPICS:
        chips.append((t.lower(), t, sum(1 for x in items if x['topic'] == t)))
    out = []
    for key, lbl, n in chips:
        if not n:
            continue
        out.append('<button type="button" class="nb-chip' + (' is-on' if key == 'all' else '')
                   + '" data-filter="' + key + '"' + (' aria-pressed="true"' if key == 'all' else ' aria-pressed="false"')
                   + '>' + esc(lbl) + '<span>' + str(n) + '</span></button>')
    return '<div class="nb-chips" role="group" aria-label="Filter the news">' + ''.join(out) + '</div>'


NB_JS = """<script>
(function(){
  var grid = document.getElementById('nbGrid');
  if (!grid) return;
  var chips = [].slice.call(document.querySelectorAll('.nb-chip'));
  var cards = [].slice.call(grid.querySelectorAll('.nb-card'));
  var empty = document.getElementById('nbEmpty');
  // captured up front: the replaceState below rewrites the URL and would drop it
  var hash0 = location.hash;
  function show(key){
    var n = 0;
    cards.forEach(function(c){
      var ok = key === 'all'
        || (key === 'fresh' && c.dataset.fresh === '1')
        || (key === 'trending' && c.dataset.trending === '1')
        || (key === 'developing' && c.dataset.dev === '1')
        || c.dataset.topic === key;
      c.hidden = !ok;
      if (ok) n++;
    });
    if (empty) empty.hidden = n > 0;
    chips.forEach(function(b){
      var on = b.dataset.filter === key;
      b.classList.toggle('is-on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    try {
      var qp = new URLSearchParams(location.search);              // v60: keeps ?story= (an open story) as it is
      if (key === 'all') qp.delete('show'); else qp.set('show', key);
      var qs = qp.toString();
      history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + hash0);
    } catch (e) {}
  }
  chips.forEach(function(b){
    b.addEventListener('click', function(){ hash0 = ''; show(b.dataset.filter); });
  });
  var want = new URLSearchParams(location.search).get('show');
  if (want && chips.some(function(b){ return b.dataset.filter === want; })) show(want);
  // a link from the ticker, a search result or the feed must never land on a hidden card
  if (hash0) {
    var t = null;
    try { t = grid.querySelector(hash0.replace(/[^#\\w-]/g, '')); } catch (e) {}
    if (t && t.hidden) { show('all'); t.scrollIntoView({block: 'center'}); }
  }
})();
</script>"""


# v62 (10 Dec 2026): the news front page summarises other outlets' reporting, so while AdSense reviews the site it is kept
# out of Google's index (and out of the sitemaps; scripts/sync_chrome.py) and carries no ads. Readers see it as before.
# Set to False after approval to put it back in search.
NEWS_NOINDEX = False   # v94 (15 Dec 2026): Neeraj chose to open the news to Google now, with a page per story

def news_page(items, posts, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)   # utc_now() returns a string; this needs a datetime
    s = rd('news/index.html')
    if '<!--NEWS-FRONT-->' not in s:
        s = re.sub(r'<section class="news-curated".*?</section>', '<!--NEWS-FRONT--><!--/NEWS-FRONT-->', s, count=1, flags=re.S)
        s = s.replace('<link rel="stylesheet" href="/assets/site.css">',
                      '<link rel="stylesheet" href="/assets/site.css">\n<link rel="stylesheet" href="/assets/news.css">', 1)
    if not items:
        return s

    cards = ''.join(bento_card(x, i, now) for i, x in enumerate(items))
    blog = []
    for t, _, _ in TOPICS:
        for p in [p for p in posts if CAT_TOPIC.get(p['category']) == t][:2]:
            blog.append('<li><a href="/blog/' + p['slug'] + '/"><span>' + esc(p['category_label']) + '</span>' + esc(p['title']) + '</a></li>')

    front = ('\n<p class="nw-updated">Updated ' + human(items[0]['date']) + ' · ' + str(len(items))
             + ' stories · <a href="/news/feed.xml">RSS</a></p>\n'
             + chip_row(items, now) + '\n'
             + '<div class="nb-grid' + (' nb-feed' if FEED else '') + '" id="nbGrid">' + cards + '</div>\n'
             + '<p class="nb-empty" id="nbEmpty" hidden>Nothing under that filter right now. Try <b>All</b>.</p>\n'
             + ('<aside class="nw-blog nb-blog"><h3>From our blog</h3><ul>' + ''.join(blog) + '</ul></aside>\n' if blog else '')
             + LABEL_JS + '\n' + NB_JS + '\n'
             + '<script src="/assets/news-cards.js?v=7" defer></script>\n<script src="/assets/news-reel.js?v=133" defer></script>\n'                       # v60: cards that move; a story opens beside the news
             + ('<script src="/assets/social-embeds.js" defer></script>\n' if 'class="sx ' in cards else ''))
    s = between(s, '<!--NEWS-FRONT-->', '<!--/NEWS-FRONT-->', front)
    s = re.sub(r'href="/assets/news\.css(?:\?v=\d+)?"', 'href="/assets/news.css?v=131"', s)          # v61: a new look shows at once
    if NEWS_NOINDEX:                                                   # v62: out of Google's index while AdSense reviews the site
        s = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, follow">', s, count=1)
    else:                                                              # v94: open to search
        s = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="index, follow, max-image-preview:large">', s, count=1)
    s = re.sub(r'<script type="application/ld\+json">\s*\{\s*"@context": "https://schema.org",\s*"@type": "CollectionPage",\s*"name": "NMX Labs news feed".*?</script>\s*', '', s, count=1, flags=re.S)   # v94: an old hand-written list
    s = re.sub(r'<h1>News(?: feed| under 60)?</h1>', '<h1>News under 60</h1>', s)                 # v83: the page is still called News
    s = re.sub(r'(<header class="page-head">\s*<p class="crumbs">.*?</p>\s*<h1>News under 60</h1>\s*<p>).*?(</p>)',
               lambda m: m.group(1) + 'Design, AI and marketing news in 60 words or fewer, with our take on what it means for your brand. Tap a story for the full piece and the original post.' + m.group(2),
               s, count=1, flags=re.S)
    s = news_ld(s, items)
    return s


# ------------------------------------------------------------------ v29: indexing and feeds
PUB = {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE,
       'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/icons/png/nmx-labs.png'}}


# v101 (15 Dec 2026): Google News looks for clear bylines that lead to a bio of the person behind the story, and for article
# pictures at least 1200 px wide. A news story is now bylined to a person (Neeraj, who writes and edits NMX Labs news; a story
# can name "aanya" in its "author" field instead), linked to the author page, with NMX Labs as the publisher; and every story
# with a large picture gets a 1200 x 675 copy for Google's large previews and for share cards.
NEWS_AUTHORS = {'neeraj': ('Neeraj', '/blog/author/neeraj/'), 'aanya': ('Aanya Sharma', '/blog/author/aanya/')}
NEWS_AUTHOR_DEFAULT = 'neeraj'


def news_author(x):
    k = str(x.get('author') or NEWS_AUTHOR_DEFAULT).strip().lower().split()[0] if str(x.get('author') or '').strip() else NEWS_AUTHOR_DEFAULT
    return NEWS_AUTHORS.get(k, NEWS_AUTHORS[NEWS_AUTHOR_DEFAULT])


_PIL_TRIED = False
def _pil():
    """v102: Pillow, installed on GitHub's runner if it isn't there yet, so the wide pictures don't depend on the workflow file."""
    global _PIL_TRIED
    try:
        from PIL import Image; return Image
    except ImportError:
        if _PIL_TRIED or not os.environ.get('GITHUB_ACTIONS'): raise
        _PIL_TRIED = True
        import subprocess, sys, importlib
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', '--disable-pip-version-check', 'pillow'], timeout=180, check=False)
        importlib.invalidate_caches()
        from PIL import Image; return Image


SHARE_FROM = {'youtube-lets-viewers-question-a-live-stream-without-leaving-': 'ask-youtube-expands-into-select-live-streams-for-real-time-v'}      # v134: both about Ask YouTube
try: from content_v134 import AI_LINE
except Exception: AI_LINE = 'AI tools help us with research and first drafts. We check the facts against their sources before anything goes live.'

def wide_pic(x):
    """v101: a 1200 x 675 (16:9) copy of the story's tall picture, from its top (where the subject is), for Google and shares."""
    try:
        src = str(x.get('image_tall') or '')
        if not src and str(x.get('image') or '').startswith('/assets/home/news-'):                                        # v134: the tall picture is there, the story just doesn't name it
            t = re.sub(r'(\.\w+)$', r'-tall\1', str(x['image']))
            if os.path.exists(os.path.join(ROOT, t.lstrip('/'))): src = t
        if not src.startswith('/assets/home/news-'): return ''
        rel = 'assets/home/news-' + x['id'] + '-wide.jpg'
        out, f = os.path.join(ROOT, rel), os.path.join(ROOT, src.lstrip('/'))
        if not os.path.exists(f): return ''
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(f):
            Image = _pil()
            im = Image.open(f).convert('RGB'); w, h = im.size; ch = int(round(w * 9 / 16)); y0 = int(round(h * 0.04))
            im.crop((0, y0, w, min(h, y0 + ch))).resize((1200, 675), Image.LANCZOS).save(out, 'JPEG', quality=86, optimize=False)
            WRITTEN.append(rel)
        return '/' + rel
    except Exception as e:
        print('Wide news picture skipped for ' + str(x.get('id')) + ': ' + str(e)); return ''


def news_article_ld(x):
    """One NewsArticle. Google and the AI crawlers both read this shape."""
    d = {'@type': 'NewsArticle',
         '@id': SITE + '/news/' + x['id'] + '/#article',
         'headline': clip(x['title'], 110),
         'description': clip(strip_marks(x['summary']), 300),
         'datePublished': live_dt_news(x).isoformat(),
         'dateModified': live_dt_news(x).isoformat(),
         'url': SITE + '/news/' + x['id'] + '/',
         'mainEntityOfPage': {'@type': 'WebPage', '@id': SITE + '/news/' + x['id'] + '/'},
         'isAccessibleForFree': True,
         'inLanguage': 'en',
         'articleSection': x['topic'],
         'publisher': PUB,
         'author': {'@type': 'Person', 'name': news_author(x)[0], 'url': SITE + news_author(x)[1]}}   # v101: a person's byline
    pics = [str(x.get(k) or '') for k in ('image_wide', 'image_tall', 'image')]                        # v101: the 1200 px picture first
    pics = list(dict.fromkeys(SITE + p for p in pics if p.startswith('/')))
    if pics: d['image'] = pics
    if x.get('url'):
        _c = re.findall(r'href="([^"]+)"[^>]*>([^<]*)</a>', story_sources(x))
        d['citation'] = [{'@type': 'CreativeWork', 'name': html.unescape(n), 'url': html.unescape(u)} for u, n in _c] or {'@type': 'CreativeWork', 'name': x.get('source') or 'Source', 'url': x['url']}      # v134: every source
    if x.get('region'):
        d['contentLocation'] = {'@type': 'Place', 'name': x['region']}
    return d


def news_ld(s, items):
    ld = {'@context': 'https://schema.org',
          '@type': 'CollectionPage',
          'name': 'News | NMX Labs',
          'url': SITE + '/news/',
          'dateModified': items[0]['date'],
          'description': 'Design, AI and marketing news, curated and explained by NMX Labs.',
          'publisher': PUB,
          'mainEntity': {'@type': 'ItemList',
                         'numberOfItems': len(items[:30]),
                         'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': news_article_ld(x)}
                                             for i, x in enumerate(items[:30])]}}
    block = '<script type="application/ld+json" id="news-ld">\n' + json.dumps(ld, ensure_ascii=False, indent=1) + '\n</script>'
    if 'id="news-ld"' in s:
        s = re.sub(r'<script type="application/ld\+json" id="news-ld">.*?</script>', lambda m: block, s, count=1, flags=re.S)
    else:
        s = s.replace('</head>', block + '\n</head>', 1)
    # the feed has to be discoverable, or a crawler never looks for it
    link = '<link rel="alternate" type="application/rss+xml" title="NMX Labs News" href="/news/feed.xml">'
    if 'news/feed.xml' not in s:
        s = s.replace('</head>', '  ' + link + '\n</head>', 1)
    return s


def rfc822(d):
    return d.astimezone(dt.timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')


def news_feed_xml(items):
    """A full-text RSS feed. This is the thing AI news readers and aggregators actually ingest,
       and unlike the page it carries each story's whole summary and our take."""
    now = dt.datetime.now(dt.timezone.utc)
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:dc="http://purl.org/dc/elements/1.1/">',
           '<channel>',
           '<title>NMX Labs News</title>',
           '<link>' + SITE + '/news/</link>',
           '<atom:link href="' + SITE + '/news/feed.xml" rel="self" type="application/rss+xml"/>',
           '<description>Design, AI and marketing news, picked by NMX Labs and explained in two minutes with an honest take.</description>',
           '<language>en</language>',
           '<lastBuildDate>' + rfc822(now) + '</lastBuildDate>',
           '<ttl>60</ttl>',
           '<image><url>' + SITE + '/og-image.png</url><title>NMX Labs News</title><link>' + SITE + '/news/</link></image>']
    for x in items[:40]:
        body = ('<p>' + esc(strip_marks(x['summary'])) + '</p>'
                + ''.join('<p>' + esc(strip_marks(t)) + '</p>' for t in story_words(x)[0])   # v94: the full story, no take
                + '<p><a href="' + esc(x['url']) + '">Source: ' + esc(x['source']) + '</a></p>')
        out += ['<item>',
                '<title>' + esc(x['title']) + '</title>',
                '<link>' + SITE + '/news/' + x['id'] + '/</link>',
                '<guid isPermaLink="false">nmx-news-' + esc(x['id']) + '</guid>',
                '<pubDate>' + rfc822(live_dt_news(x)) + '</pubDate>',
                '<dc:creator>NMX Labs</dc:creator>',
                '<category>' + esc(x['topic']) + '</category>',
                '<description>' + esc(clip(strip_marks(x['summary']), 400)) + '</description>',
                '<content:encoded><![CDATA[' + body + ']]></content:encoded>',
                '</item>']
    out += ['</channel>', '</rss>', '']
    return '\n'.join(out)



# ------------------------------------------------------------------ v94: a page per story, for Google
# v94 (15 Dec 2026): Neeraj wants the news found on Google, and a search for "nmx labs" to show what he has just published.
# Every live story gets its own page, /news/<id>/: the headline, the date and time, the picture, the 60 words, the full
# story and the original source, with NewsArticle data, a canonical address and share tags. A story with too little text
# for a page of its own (no full story, fewer than 120 words) is still built, so links work, but kept out of search.
# Pages for stories that leave the news are deleted. The news front page is open to search again (NEWS_NOINDEX).
STORY_MARK = '<!--nmx-news-story v94-->'
SAFE_ID = re.compile(r'^[a-z0-9][a-z0-9-]{1,80}$')
NEWS_SITEMAP = []    # (path, ISO publish time, title) for build_v9's Google News sitemap
STORY_MIN_WORDS = 120


def story_path(x):
    return '/news/' + x['id'] + '/'


def story_words(x):
    long = [t.strip() for t in re.split(r'\n\s*\n', str(x.get('full') or '')) if t.strip()]
    return long, len(strip_marks(x.get('summary') or '').split()) + sum(len(t.split()) for t in long)


def _v139():
    try: import content_v139; return content_v139
    except Exception: return None


def story_indexable(x):
    if _v139() and x.get('id') in _v139().HIDDEN: return False          # v139: readers see it, Google is asked not to list it
    long, n = story_words(x)
    return bool(long) and n >= STORY_MIN_WORDS


STORY_CSS = """<style id="ns-css">
.ns{max-width:1120px}
.ns-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:40px;margin:8px 0 56px}
@media (min-width:980px){.ns-grid{grid-template-columns:minmax(0,1fr) 340px;gap:44px}}
.ns-a .crumbs{margin:0 0 14px}
.ns-a h1{font-family:var(--font-display,'Liliana',Inter,sans-serif);font-weight:400;-webkit-text-stroke:.9px currentColor;font-size:clamp(32px,4.6vw,50px);line-height:1.04;letter-spacing:-.025em;margin:0 0 14px;max-width:20ch}
.ns-by{margin:0 0 22px;font-size:14px;color:var(--muted,#6f6d67)}.ns-by b{font-weight:500;color:var(--ink,#111110)}
.ns-tag{display:inline-block;margin-right:8px;padding:3px 10px;border-radius:999px;background:rgba(17,17,16,.06);font-size:12.5px;color:var(--ink,#111110)}
.ns-fig{margin:0 0 24px}
.ns-fig img{display:block;width:100%;height:auto;border-radius:20px;background:#efeeea}
.ns-fig img.is-tall{aspect-ratio:3/2;object-fit:cover;object-position:50% 0}
.ns-fig figcaption{margin-top:8px;font-size:12.5px;color:var(--muted,#6f6d67)}
.ns-lede{font-size:19px;line-height:1.55;font-weight:500;margin:0 0 18px}
.ns-a p.ns-p{font-size:17px;line-height:1.7;margin:0 0 16px}
.ns-ai{margin:10px 0 0;font-size:13px;line-height:1.55;color:var(--muted,#6f6d67)}.ns-a p.ns-p a{font-weight:500}
.ns-src{margin:22px 0 0;font-size:15px;line-height:1.6}.ns-src a{font-weight:500}
.ns-go{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0 0}
.ns-btn{display:inline-flex;align-items:center;height:46px;padding:0 20px;border-radius:999px;background:#111110;color:#fff!important;text-decoration:none;font-weight:500;font-size:15px}
.ns-btn--soft{background:rgba(17,17,16,.06);color:var(--ink,#111110)!important}
.ns-more .ns-mh{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 12px}
.ns-more h2{font-size:17px;font-weight:500;margin:0;color:var(--ink,#111110);letter-spacing:-.01em}
.ns-more ul{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.ns-more li a{display:flex;gap:12px;align-items:stretch;padding:8px;border-radius:16px;background:rgba(17,17,16,.04);text-decoration:none;color:var(--ink,#111110)}
.ns-more li a:hover{background:rgba(17,17,16,.07)}
.ns-more li img,.ns-nopic{flex:0 0 96px;width:96px;height:72px;border-radius:11px;object-fit:cover;background:#efeeea}
.ns-bt{display:flex;flex-direction:column;gap:3px;justify-content:center;min-width:0}
.ns-bk{font-size:11.5px;color:var(--muted,#6f6d67)}
.ns-bh{font-size:14.5px;line-height:1.3;font-weight:500}
.ns-lab{display:inline-block;align-self:flex-start;margin:0 6px 0 0;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:500;background:#f04e23;color:#fff}
.ns-lab--developing{background:#7c5cff}.ns-lab--breaking{background:#e42030}
.ns-dev{margin:0 0 14px;font-size:14px;line-height:1.5;color:#7c5cff}
.ns-author{color:inherit;font-weight:500;text-decoration:none}.ns-author:hover{text-decoration:underline}
.ns-bt .ns-lab{margin-top:2px}
.ns-pns{display:flex;justify-content:space-between;gap:10px;margin:28px 0 0}
.ns-pn{display:inline-flex;align-items:center;height:42px;padding:0 18px;border-radius:999px;background:rgba(17,17,16,.06);color:var(--ink,#111110);text-decoration:none;font-size:14px;font-weight:500}
.ns-pn.is-off{opacity:.35}.ns-pnw{display:flex;gap:6px}.ns-pnw .ns-pn{height:34px;padding:0 13px;font-size:13px}
.ns-earlier{margin:26px 0 0}.ns-earlier h2{font-size:16px;font-weight:500;margin:0 0 10px}
.ns-earlier ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.ns-earlier a{display:block;padding:12px 14px;border-radius:14px;background:rgba(17,17,16,.04);text-decoration:none;color:var(--ink,#111110);font-size:15px;line-height:1.35}
.ns-earlier time{display:block;font-size:12px;color:var(--muted,#6f6d67);margin-bottom:3px}
@media (min-width:980px){.ns-more{position:sticky;top:96px;align-self:start}}
@media (min-width:721px){.ns-btn--n60{display:none}}
@media (max-width:979px){.ns-more .ns-pnw{display:none}}
:root[data-theme="dark"] .ns-btn{background:#fafaf8;color:#111110!important}
</style>"""


def story_ld(x, others):
    url = SITE + story_path(x)
    d = news_article_ld(x)
    long, n = story_words(x)
    d['wordCount'] = n
    d['articleBody'] = strip_marks(x['summary']) + ('\n\n' + '\n\n'.join(long) if long else '')
    crumbs = {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'News', 'item': SITE + '/news/'},
        {'@type': 'ListItem', 'position': 3, 'name': clip(x['title'], 110), 'item': url}]}
    return {'@context': 'https://schema.org', '@graph': [d, crumbs]}


def story_page(x, items, tpl):
    url = SITE + story_path(x)
    long, n = story_words(x)
    index = story_indexable(x)
    title = x['title']
    desc = clip(strip_marks(x['summary']), 158)
    tall = str(x.get('image_tall') or '')
    img = str(x.get('image_wide') or '') or (tall if tall.startswith('/assets/home/news-') else str(x.get('image') or ''))   # v101: 1200 x 675 first
    og = (SITE + img) if img.startswith('/') else SITE + '/og-image.png'
    if not x.get('image_wide') and SHARE_FROM.get(x['id']):                                                              # v134: a small picture shares the wide one of the story it belongs with
        w = '/assets/home/news-' + SHARE_FROM[x['id']] + '-wide.jpg'
        if os.path.exists(os.path.join(ROOT, w.lstrip('/'))): og = SITE + w
    pub = live_dt_news(x).isoformat()
    s = tpl
    sub = lambda pat, rep: re.sub(pat, lambda m: rep, s, count=1, flags=re.S)
    s = sub(r'<title>.*?</title>', '<title>' + esc(title) + ' | NMX Labs News</title>')
    s = sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + esc(desc) + '">')
    s = sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="' + ('index, follow, max-image-preview:large' if index else 'noindex, follow') + '">')
    s = sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="' + url + '">')
    s = sub(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="article">')
    s = sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + esc(title) + '">')
    s = sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + esc(desc) + '">')
    s = sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="' + url + '">')
    s = sub(r'<meta property="og:image" content="[^"]*">', '<meta property="og:image" content="' + esc(og) + '">\n<meta name="twitter:image" content="' + esc(og) + '">'
            + '\n<meta property="article:published_time" content="' + pub + '">\n<meta property="article:modified_time" content="' + pub + '">'
            + '\n<meta property="article:section" content="' + esc(x.get('topic') or 'News') + '">')
    s = re.sub(r'<script type="application/ld\+json"[^>]*>.*?</script>\s*', '', s, flags=re.S)      # the front page's list data
    s = re.sub(r'\s*<link rel="stylesheet" href="/assets/news\.css[^"]*">', '', s, count=1)
    s = re.sub(r'<link rel="preload" as="image" data-n60 [^>]*>\n?', '', s)      # v133: the front page asks for its first picture early; a story has its own
    s = re.sub(r'[ \t]*<script async\s+src="https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js[^"]*"[^>]*></script>\n?', '', s)   # no ads on news
    s = s.replace('</head>', STORY_MARK + '\n<script type="application/ld+json">\n' + json.dumps(story_ld(x, items), ensure_ascii=False, indent=1)
                  + '\n</script>\n' + STORY_CSS + '\n</head>', 1)
    fig = ''
    if img.startswith('/'):
        cr = esc(x.get('image_credit') or '')
        if cr and x.get('image_credit_url'):
            cr = '<a href="' + esc(x['image_credit_url']) + '" target="_blank" rel="noopener">' + cr + '</a>'
        cap = ' · '.join(b for b in [esc(x.get('image_caption') or ''), ('Image: ' + cr) if cr else ''] if b)
        fig = ('<figure class="ns-fig"><img src="' + esc(img) + '" alt="' + esc(x.get('image_alt') or title) + '"'
               + (' class="is-tall" width="1080" height="1350"' if img == tall else ' width="640" height="400"') + ' fetchpriority="high" decoding="async">'
               + ('<figcaption>' + cap + '</figcaption>' if cap else '') + '</figure>')
    ok = [y for y in items if SAFE_ID.match(str(y.get('id') or ''))]
    ids = [y['id'] for y in ok]
    i = ids.index(x['id']) if x['id'] in ids else -1
    newer = ok[i - 1] if i > 0 else None
    older = ok[i + 1] if 0 <= i < len(ok) - 1 else None
    more = sorted([y for y in ok if y['id'] != x['id']], key=lambda y: y.get('score') or 0, reverse=True)[:7]   # v97: ranked, like a newsroom's "Top news"
    by_id = {y['id']: y for y in ok}
    earlier = [by_id[t] for t in (x.get('thread_ids') or []) if t in by_id]
    def lab(y):
        ex = y.get('label_exp') or {}
        out = [(k, n) for k, n in (('breaking', 'Breaking'), ('developing', 'Developing'), ('trending', 'Trending')) if y.get(k)]
        return ''.join('<span class="ns-lab ns-lab--' + n.lower() + '"' + ((' data-exp="' + ex[k] + '"') if ex.get(k) else '') + '>' + n + '</span>' for k, n in out)
    def pn(y, d):
        if not y: return '<span class="ns-pn is-off">' + ('\u2039 Newer' if d == 'n' else 'Older \u203a') + '</span>'
        return '<a class="ns-pn" rel="' + ('next' if d == 'o' else 'prev') + '" href="' + story_path(y) + '" title="' + esc(y['title']) + '">' + ('\u2039 Newer' if d == 'n' else 'Older \u203a') + '</a>'
    def box(y):
        th = str(y.get('image') or '')
        pic = ('<img src="' + esc(th) + '" alt="" width="640" height="400" loading="lazy" decoding="async">') if th.startswith('/') else '<span class="ns-nopic"></span>'
        return ('<li><a href="' + story_path(y) + '">' + pic + '<span class="ns-bt"><span class="ns-bk">' + esc(y.get('topic') or 'News') + ' \u00b7 '
                + esc(short(y['date'])) + '</span><span class="ns-bh">' + esc(y['title']) + '</span>' + lab(y) + '</span></a></li>')
    main = ('<main class="wrap ns">\n<div class="ns-grid">\n<article class="ns-a">\n'
            + '<p class="crumbs"><a href="/">Home</a> / <a href="/news/">News</a> / ' + esc(x.get('topic') or 'News') + '</p>\n'
            + '<h1>' + esc(title) + '</h1>\n'
            + '<p class="ns-by"><span class="ns-tag">' + esc(x.get('topic_label') or x.get('topic') or 'News') + '</span>' + lab(x) + 'By <a class="ns-author" rel="author" href="' + news_author(x)[1] + '">' + esc(news_author(x)[0]) + '</a>, NMX Labs \u00b7 <time data-rel datetime="' + when_iso(x) + '">' + esc(when_label(x)) + '</time></p>\n'
            + ('<p class="ns-dev" data-exp="' + (x.get('label_exp') or {}).get('developing', '') + '">This story is still developing. We add to it as ' + esc(source_name(x)) + ' shares more.</p>\n' if x.get('developing') else '')
            + fig + '\n<p class="ns-lede">' + esc(strip_marks(x['summary'])) + '</p>\n'
            + ''.join('<p class="ns-p">' + rich(t) + '</p>\n' for t in long)
            + story_sources(x) + '<p class="ns-ai">' + AI_LINE + ' <a href="/editorial-standards/">How we work</a>.</p>\n'      # v134
            + ('<section class="ns-earlier"><h2>Earlier on this story</h2><ul>' + ''.join('<li><a href="' + story_path(y) + '"><time>' + esc(when_label(y)) + '</time>' + esc(y['title']) + '</a></li>' for y in earlier) + '</ul></section>\n' if earlier else '')
            + '<p class="ns-go"><a class="ns-btn ns-btn--n60" href="/news/?story=' + esc(x['id']) + '">More stories in news60</a>'
            + ('<a class="ns-btn ns-btn--soft" href="' + esc(x['deep']) + '">Our full article on this</a>' if x.get('deep') else '')
            + '<a class="ns-btn ns-btn--soft" href="/news/">All news</a></p>\n'
            + '<nav class="ns-pns" aria-label="Next and previous story">' + pn(newer, 'n') + pn(older, 'o') + '</nav>\n</article>\n'
            + ('<aside class="ns-more" aria-labelledby="nsMore"><div class="ns-mh"><h2 id="nsMore">Top news</h2><span class="ns-pnw">' + pn(newer, 'n') + pn(older, 'o') + '</span></div><ul>'
               + ''.join(box(y) for y in more)
               + '</ul></aside>\n' if more else '')
            + '</div>\n</main>')
    s = re.sub(r'<main class="wrap">.*?</main>', lambda m: main, s, count=1, flags=re.S)
    s = s.replace('</body>', LABEL_JS + '\n<script src="/assets/after.js" defer></script>\n</body>', 1)   # v98: labels come off on time; v131: a heart, and ways to send it on
    return s


def home_trending(items):
    """v94: the homepage "Trending in marketing" strip links each story to its own page (assets/home-latest.js refreshes it)."""
    p = os.path.join(ROOT, 'index.html')
    if not items or not os.path.exists(p): return
    s = rd('index.html')
    if 'data-trend>' not in s: return
    lis = ''.join('<li><a href="' + (story_path(x) if SAFE_ID.match(str(x.get('id') or '')) else '/news/#' + esc(x['id'])) + '"><b>' + esc(x.get('topic') or 'News') + '</b>' + esc(x['title']) + '</a></li>' for x in items[:8])
    out = re.sub(r'(<ul class="trend-track" data-trend>).*?(</ul>)', lambda m: m.group(1) + lis + m.group(2), s, count=1, flags=re.S)
    if out != s: wr('index.html', out)


def story_pages(items, tpl):
    """Writes /news/<id>/index.html for every live story and deletes pages of stories that are gone."""
    del NEWS_SITEMAP[:]
    keep, n_index = set(), 0
    if '<main class="wrap">' not in tpl:
        print('v94 story pages skipped: news/index.html has no <main class="wrap">'); return 0
    for x in items:
        if not SAFE_ID.match(str(x.get('id') or '')): continue
        keep.add(x['id'])
        wr('news/' + x['id'] + '/index.html', story_page(x, items, tpl))
        if story_indexable(x):
            n_index += 1
            NEWS_SITEMAP.append((story_path(x), live_dt_news(x).isoformat(), x['title']))
    base = os.path.join(ROOT, 'news')
    for d in sorted(os.listdir(base)):
        f = os.path.join(base, d, 'index.html')
        if d in keep or not os.path.isfile(f): continue
        try: mine = STORY_MARK.split(' ')[0] in open(f, encoding='utf-8').read(4000 * 50)
        except Exception: mine = False
        if mine:
            import shutil; shutil.rmtree(os.path.join(base, d)); WRITTEN.append('news/' + d + '/ (deleted)')
    if _v139(): _v139().old_addresses()                                # v139: and their old address leads there
    print(f'v94: {len(keep)} news story pages, {n_index} open to search')
    return len(keep)


# ------------------------------------------------------------------ v95: the homepage tab bar on phones
# v95 (15 Dec 2026): Neeraj asked for news60 in the phone tab bar in place of "Book a 1:1", and a refresh of the bar.
# The bar is Home, Blog, news60 (the raised red-orange button in the middle, opening the news60 reader), Learn and Cart.
# Services stays in the menu. It floats as one soft rounded bar, no border or shadow, in the site's light look. The build
# writes it into index.html on every run, so it holds whichever way the site is uploaded.
# v150 (29 Dec 2026): the bar is alive. The cap on Learn throws a pencil, a ruler and other small tools that fade out, news60 burns,
# and Home, Blog and Cart answer a touch (assets/tabbar.js). Nothing moves for people who asked their phone for less motion.
TABBAR_CSS = """/* --- bottom tab bar (v150) --- */
    .m-tabbar{
      display:flex; position:fixed; left:0; right:0; bottom:0; z-index:60;
      align-items:center; justify-content:space-around; height:calc(74px + env(safe-area-inset-bottom, 0px));
      padding:0 18px calc(10px + env(safe-area-inset-bottom, 0px)); background:transparent; isolation:isolate;
    }
    .m-tabbar::before{
      content:""; position:absolute; z-index:-1; left:10px; right:10px; top:0; bottom:calc(10px + env(safe-area-inset-bottom, 0px));
      border-radius:24px; background:rgba(255,255,255,.9); backdrop-filter:blur(16px) saturate(1.4); -webkit-backdrop-filter:blur(16px) saturate(1.4);
    }
    .m-tab{
      display:flex; flex-direction:column; align-items:center; gap:4px; flex:1; position:relative;
      font-size:10.5px; font-weight:500; letter-spacing:.01em; color:var(--muted); text-decoration:none;
      background:none; border:none; cursor:pointer; font-family:var(--font-body); -webkit-tap-highlight-color:transparent;
    }
    .m-tab svg{ width:21px; height:21px; }
    .m-tab.active{ color:var(--ink); }
    .m-tab-n60{ flex:0 0 auto; margin:-26px 6px 0; }
    .m-n60{
      display:flex; flex-direction:column; align-items:center; justify-content:center; width:58px; height:58px; border-radius:50%;
      background:linear-gradient(135deg,#ff8c28 0%,#f0592d 52%,#e42030 100%); color:#fff; line-height:1;
    }
    .m-n60 b{ font-weight:500; font-size:10px; letter-spacing:.02em; opacity:.92; }
    .m-n60 i{ font-style:normal; font-family:var(--font-display,'Liliana',Inter,sans-serif); font-size:22px; -webkit-text-stroke:.6px currentColor; margin-top:1px; }
    .m-tab-n60 .m-tab-l{ color:var(--ink); }
    .m-tab-badge{
      position:absolute; top:-4px; right:calc(50% - 20px);
      min-width:16px; height:16px; padding:0 4px; border-radius:999px;
      background:var(--orange); color:#fff; font-size:9px; font-weight:500;
      display:none; align-items:center; justify-content:center;
    }
    .m-tab svg [class^="tb-"]{ transform-box:fill-box; transform-origin:50% 100%; }
    .m-tab-n60{ position:relative; isolation:isolate; }
    .m-n60{ position:relative; overflow:hidden; isolation:isolate; }
    .m-n60::before{ content:""; position:absolute; inset:0; z-index:-1; opacity:0; background:radial-gradient(circle at 50% 108%,#fff0a0 0%,#ffc22e 26%,#ff7a1a 52%,rgba(240,60,30,0) 78%); }
    .m-hot{ position:absolute; z-index:-1; left:50%; bottom:33px; width:62px; height:46px; margin-left:-31px; overflow:visible; pointer-events:none; }
    .m-tab .m-hot{ width:62px; height:46px; }
    .m-hot path{ transform-box:fill-box; transform-origin:50% 100%; }
    .m-hot circle{ opacity:0; transform-box:fill-box; }
    .tb-toss{ position:fixed; left:0; top:0; z-index:61; width:22px; height:22px; margin:-11px 0 0 -11px; pointer-events:none; will-change:transform,opacity; }
    .tb-toss svg{ display:block; width:100%; height:100%; overflow:visible; }
    @media (prefers-reduced-motion:no-preference){
      .m-n60::before{ animation:tbCoal 2.3s ease-in-out infinite alternate; }
      .m-hot path{ animation:tbLick 1.05s ease-in-out infinite alternate; }
      .m-hot path:nth-of-type(2){ animation-duration:.82s; animation-delay:-.5s; } .m-hot path:nth-of-type(3){ animation-duration:1.27s; animation-delay:-.9s; }
      .m-hot g path:nth-of-type(1){ animation-duration:.74s; animation-delay:-.2s; } .m-hot g path:nth-of-type(2){ animation-duration:.95s; animation-delay:-.65s; }
      .m-hot circle{ animation:tbSpark 1.9s linear infinite; } .m-hot circle:nth-of-type(2){ animation-delay:-.7s; animation-duration:2.3s; --sx:7px; } .m-hot circle:nth-of-type(3){ animation-delay:-1.3s; animation-duration:1.6s; --sx:-4px; }
    }
    @keyframes tbCoal{ 0%{ opacity:.25; } 45%{ opacity:.85; } 60%{ opacity:.6; } 100%{ opacity:1; } }
    @keyframes tbLick{ 0%{ transform:scale(1.02,.74) skewX(5deg); } 55%{ transform:scale(.96,1.02) skewX(-4deg); } 100%{ transform:scale(.92,1.16) skewX(3deg); } }
    @keyframes tbSpark{ 0%{ opacity:0; transform:translate(0,6px); } 18%{ opacity:1; } 100%{ opacity:0; transform:translate(var(--sx,4px),-24px); } }
    .m-tab-badge.show{ display:flex; }"""

TABBAR_SVG = lambda body: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + body + '</svg>'
TABBAR_HTML = ('<nav class="m-tabbar" aria-label="Mobile"><!--tabbar v150-->\n'
    '    <a class="m-tab active" href="#top" data-tb="home" aria-label="Home">' + TABBAR_SVG('<path d="M5 9.5V21h14V9.5"/><path class="tb-door" d="M10 21v-6h4v6" opacity="0"/><path class="tb-roof" d="M3 10.5 12 3l9 7.5"/>') + 'Home</a>\n'
    '    <a class="m-tab" href="/blog/" data-tb="blog" aria-label="Blog">' + TABBAR_SVG('<path d="M5 4h11l3 3v13H5z"/><path class="tb-line" pathLength="1" d="M8 10h8"/><path class="tb-line" pathLength="1" d="M8 14h8"/><path class="tb-line" pathLength="1" d="M8 18h5"/>') + 'Blog</a>\n'
    '    <a class="m-tab m-tab-n60" href="/news/" data-tb="news" aria-label="news60: the news in 60 words"><svg class="m-hot" viewBox="0 0 62 46" aria-hidden="true">'
    '<path fill="#ff5a1f" d="M14 46C4 44 2 33 9 24c1 5 4 5 4 0 0-5 2-9 6-12-1 8 6 10 7 19 1 9-4 16-12 15z"/><path fill="#ff5a1f" d="M48 46c10-2 12-12 6-21-1 5-4 4-4 0 0-5-2-8-6-11 1 8-6 9-7 18-1 9 3 15 11 14z"/><path fill="#ff7a1a" d="M31 46c-12 0-16-12-9-23 1 5 5 5 5-1 0-8 2-15 8-20-1 10 8 13 9 25 1 11-4 19-13 19z"/>'
    '<g transform="translate(0 -9)"><path fill="#ffc22e" d="M24 46c-7-1-9-9-4-16 1 4 4 3 4-1 0-4 1-7 4-9 0 6 5 8 5 15s-3 12-9 11z"/><path fill="#ffc22e" d="M39 46c6-1 8-8 4-14-1 3-3 3-3 0 0-4-1-6-4-8 1 6-4 7-4 13s2 10 7 9z"/></g>'
    '<circle cx="16" cy="12" r="1.5" fill="#ff7a1a"/><circle cx="34" cy="4" r="1.7" fill="#ffb01e"/><circle cx="47" cy="11" r="1.4" fill="#ff5a1f"/></svg>'
    '<span class="m-n60" aria-hidden="true"><b>news</b><i>60</i></span></a>\n'
    '    <a class="m-tab" href="/learn/" data-tb="learn" aria-label="Learn">' + TABBAR_SVG('<path d="M6 11.5V16c0 1.4 2.7 3 6 3s6-1.6 6-3v-4.5"/><path class="tb-cap" d="M2 9.5 12 5l10 4.5-10 4.5z"/>') + 'Learn</a>\n'
    '    <button class="m-tab" id="mTabCart" data-tb="cart" aria-label="Open selection">' + TABBAR_SVG('<g class="tb-cart"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/></g>')
    + 'Cart<span class="m-tab-badge" id="cartBadgeMobile">0</span></button>\n'
    '    <script src="/assets/tabbar.js?v=150" defer></script>\n'
    '  </nav>')


# ------------------------------------------------------------------ v128 (23 Dec 2026), v130 (24 Dec): "Latest news" on the homepage
# One story with its picture, its title on the black the picture ends in, and under it up to four more in glass boxes that together
# are as wide as the picture: a picture, a headline of two lines at most, "Read more". assets/home-news.css and home-news.js. The
# section carries its own markers and is put right under the hero, so nothing has to be edited in index.html. "Your own box" from
# the Creator (Homepage news) takes one of the four places between its dates.
HOME_NEWS_BOXES = 4


def home_pic(x):
    """The picture for the big one. The tall one made for phones is the largest, with its subject on top and black below."""
    for k in ('image_tall', 'image_wide', 'image'):
        f = str(x.get(k) or '')
        if f.startswith('/') and os.path.exists(os.path.join(ROOT, f.lstrip('/'))): return f
    return ''


def home_small(x):
    """The picture for a small box: the 640 x 400 one every story card uses, else whatever the story has."""
    for k in ('image', 'image_wide', 'image_tall'):
        f = str(x.get(k) or '')
        if f.startswith('/') and os.path.exists(os.path.join(ROOT, f.lstrip('/'))): return f
    return ''


def home_text(x, most=240):
    """What the story is about, for a small box: its own brief, whole. Never cut at a comma: "retailers in the US, Australia and India"
    would turn into something untrue. A brief that was cut off with "…" is replaced by the full sentence it came from, when that fits."""
    s = brief_of(x)
    if not s.endswith('…'): return s
    for sent in re.findall(r'\S.*?(?:[.!?]+[”"’\']?(?=\s|$)|$)', strip_marks(x.get('summary') or ''), flags=re.S):
        if sent[:40] == s[:40]: return sent.strip() if len(sent) <= most else s
    return s


def home_news_item(x):
    return {'id': x['id'], 'href': story_path(x) if SAFE_ID.match(str(x.get('id') or '')) else '/news/#' + x['id'], 'title': x['title'], 'pic': home_small(x),
            'label': x.get('topic_label') or x.get('topic') or 'News', 'iso': iso_z(live_dt_news(x)), 'when': when_label(x).split(',')[0].replace(' IST', '')}


def home_when(e): return f'<time datetime="{e["iso"]}">{esc(e["when"])}</time>' if e['iso'] else f'<small>{esc(e["when"])}</small>'


def home_box(e):
    """v130: a picture, the headline (two lines at most, cut by the stylesheet), Read more. The whole box is one link, named by its headline."""
    pic = f'<img class="ln-i" src="{esc(e["pic"])}" alt="" width="640" height="400" loading="lazy" decoding="async">' if e.get('pic') else f'<span class="ln-i" aria-hidden="true">{esc(e.get("label") or "News")}</span>'
    return (f'<li{" class=\"own\"" if e.get("own") else ""}><a href="{esc(e["href"])}" data-id="{esc(e["id"])}">{pic}<span class="ln-c"><b>{esc(e["title"])}</b>'
            f'<span class="ln-n"><i aria-hidden="true">{"See more" if e.get("own") else "Read more"}</i>{home_when(e)}</span></span></a></li>')


def home_latest(items, today):
    big = next((x for x in items[:6] if home_pic(x)), items[0] if items else None)
    if not big or len(items) < 3: return ''
    h = home_news_item(big); pic = home_pic(big); rows = [home_news_item(x) for x in items[:HOME_NEWS_BOXES + 1] if x is not big][:HOME_NEWS_BOXES]
    try: slides = load_slides(today)
    except Exception: slides = []
    for s in slides[:2]:                                                   # an offer or a launch made in the Creator, between its dates
        rows.insert(max(0, min(len(rows), int(s.get('position') or 99) - 1)), {'own': True, 'id': 'slide-' + re.sub(r'[^a-z0-9-]+', '-', str(s.get('id') or 'x').lower())[:40], 'href': s.get('link') or '/news/', 'title': s['title'], 'pic': home_small(s), 'label': s.get('kicker') or 'From us', 'iso': '', 'when': s.get('kicker') or 'From us'})
    stack = ' stack' if home_boxes() == 'stack' else ''
    return (f'<!--HOME-LATEST v130--><section class="ln{stack}" id="latest-news" data-tone="{home_tone()}" aria-labelledby="ln-h"><link rel="stylesheet" href="/assets/home-news.css?v=130">'
            + (f'<div class="ln-amb" aria-hidden="true"><img src="{esc(pic)}" alt="" loading="lazy" decoding="async"></div>' if pic else '')
            + '<div class="ln-top"><h2 id="ln-h">Latest news</h2><a href="/news/">All news</a></div>'
            f'<a class="ln-hero" href="{esc(h["href"])}" data-id="{esc(h["id"])}">' + (f'<img src="{esc(pic)}" alt="{esc(big.get("image_alt") or "")}" width="1080" height="1440" fetchpriority="high" decoding="async">' if pic else '')
            + f'<span class="ln-t"><span class="ln-k">{home_when(h)}<span>{esc(h["label"])}</span></span><b>{esc(h["title"])}</b></span></a>'
            '<ul class="ln-more">' + ''.join(home_box(e) for e in rows[:HOME_NEWS_BOXES]) + '</ul>'
            '<script src="/assets/home-news.js?v=130" defer></script></section><!--/HOME-LATEST-->')


def home_choice(key, allowed):
    """What was chosen in the Creator (Homepage news). The first of the allowed values is the standard."""
    try: v = json.load(open(os.path.join(ROOT, 'content', 'home-carousel.json'), encoding='utf-8')).get(key)
    except Exception: v = None
    return v if v in allowed else allowed[0]


def home_boxes():
    """The four boxes stand side by side ("row") or one under another ("stack")."""
    return home_choice('boxes', ('row', 'stack'))


def home_tone():
    """v130: the news and video blocks against the page. flip: dark on the light page, light on the dark one. match: the page's own colour. dark: always dark."""
    return home_choice('tone', ('flip', 'match', 'dark'))


def put_home_latest(items, today):
    p = os.path.join(ROOT, 'index.html')
    if not os.path.exists(p): return
    s = rd('index.html'); sec = home_latest(items, today)
    out = re.sub(r'<!--HOME-LATEST[^>]*-->.*?<!--/HOME-LATEST-->\s*', '', s, flags=re.S)
    if sec:
        if '<!--HOME-BLOG-ORBIT-->' not in out: print('v126: no place found for Latest news on the homepage'); return
        out = out.replace('<!--HOME-BLOG-ORBIT-->', sec + '\n\n<!--HOME-BLOG-ORBIT-->', 1)
    if out != s: wr('index.html', out)


def home_tabbar():
    p = os.path.join(ROOT, 'index.html')
    if not os.path.exists(p): return
    s = rd('index.html')
    if '<nav class="m-tabbar"' not in s: return
    out = re.sub(r'<nav class="m-tabbar" aria-label="Mobile">.*?</nav>', lambda m: TABBAR_HTML, s, count=1, flags=re.S)
    out = re.sub(r'/\* --- bottom tab bar(?: \(v\d+\))? --- \*/.*?\.m-tab-badge\.show\{ display:flex; \}', lambda m: TABBAR_CSS, out, count=1, flags=re.S)
    out = out.replace('body{ padding-bottom:80px; }  /* clear the fixed tab bar */', 'body{ padding-bottom:92px; }  /* clear the fixed tab bar */')
    if out != s: wr('index.html', out)


def alert_of(x):
    """v127: the words chosen for the alert in the Creator, when they differ from the story's own."""
    a = {k: v for k, v in (('title', clip(x.get('push_title') or '', 90)), ('text', clip(x.get('push_text') or '', 200))) if v}
    if x.get('push_audience') == 'all': a['to'] = 'all'
    return a


def latest_json(items, posts):
    return json.dumps({'updated': items[0]['date'] if items else '', 'news': [{k: x.get(k, '') for k in ('id', 'date', 'topic', 'region', 'title', 'summary', 'take', 'source', 'url')} | {'link': f'{SITE}/news/{x["id"]}/'}
                                | ({'added_at': x['added_at']} if x.get('added_at') else {}) | ({'notify': x['notify']} if isinstance(x.get('notify'), bool) else {})   # v11: for news notifications; v127: false = tell nobody
                                | ({'alert': alert_of(x)} if alert_of(x) else {})
                                | ({'live_at': x['live_at']} if x.get('live_at') else {}) | ({'label': x['topic_label']} if x.get('topic_label') else {})          # v126: the homepage and the Creator's alerts read these
                                | ({'wide': SITE + x['image_wide']} if str(x.get('image_wide') or '').startswith('/') else {})
                                | ({'image': SITE + x['image']} if str(x.get('image') or '').startswith('/') else {})
                                | ({'brief': home_text(x)} | ({'tall': SITE + home_pic(x)} if home_pic(x) else {}) if i < 8 else {}) for i, x in enumerate(items[:30])],                 # v128: for the homepage's big picture and its boxes
                       'posts': [{'title': p['title'], 'url': f'{SITE}/blog/{p["slug"]}/', 'date': p['date'], 'category': p['category_label']} for p in posts[:12]]},
                      ensure_ascii=False, indent=1) + '\n'

def apply_rewrites():
    """v81 (14 Dec 2026): older stories rewritten to the 60-word format with a full story behind them.
    scripts/news_rewrite.json holds them by id, each with "was": the start of the summary it replaces. A rewrite is
    applied only while the live story still starts with that text, so a story edited since in the Creator is left alone,
    and it is applied once (the story then carries "rewrite": the batch name)."""
    p, rp = os.path.join(ROOT, 'content', 'news.json'), os.path.join(ROOT, 'scripts', 'news_rewrite.json')
    if not (os.path.exists(p) and os.path.exists(rp)): return
    try: rw = json.load(open(rp, encoding='utf-8'))
    except Exception as e: print('news_rewrite.json not read: ' + str(e)); return
    batch, todo = rw.get('batch') or 'rewrite', rw.get('stories') or {}
    data = json.load(open(p, encoding='utf-8')); n = 0
    for x in data.get('items', []):
        r = todo.get(x.get('id') or '')
        if not r or x.get('rewrite') == batch: continue
        if not str(x.get('summary') or '').startswith(str(r.get('was') or '\0')): continue   # edited since: leave it
        for k in ('title', 'summary', 'take', 'full', 'brief'):
            if r.get(k): x[k] = r[k]
        x['rewrite'] = batch; n += 1
    if n:
        txt = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
        open(p, 'w', encoding='utf-8').write(txt); WRITTEN.append('content/news.json')
        print(f'news: {n} older stories rewritten ({batch})')


def build(today, posts, now_hm='23:59', live_run=False):
    """Returns (items, bar_html, home_news_html). Writes news/index.html and news/latest.json."""
    apply_removals()                                                   # v62: removed stories stay removed
    apply_rewrites()                                                   # v81: older stories in the 60-word format
    if live_run:                                                       # v15: never stamp or notify while previewing a day
        stamp_live(today, now_hm); push_jobs()
    items = load(today, {p['slug'] for p in posts}, now_hm)
    if _v139(): items = [x for x in items if x.get('id') not in _v139().merged()]   # v139: these now live in a post
    for _x in items:                                                     # v101: 1200 px pictures for Google and shares
        _w = wide_pic(_x)
        if _w: _x['image_wide'] = _w
    try:
        _now = dt.datetime.now(dt.timezone.utc)
        auto_labels(items, _now)                                          # v97: Latest, Trending, Developing, Breaking from the stories themselves
        wr('news/labels.json', json.dumps({'labels': label_state(items, _now)}, ensure_ascii=False, indent=1, sort_keys=True) + '\n')   # v98: only changes when a label does
    except Exception as e: print('v97 auto labels skipped: ' + str(e))
    bar = bar_html(items, posts) if items else ''
    if os.path.exists(os.path.join(ROOT, 'news', 'index.html')):
        front = news_page(items, posts); wr('news/index.html', front)
        try: story_pages(items, front); home_trending(items)              # v94: a page per story, for Google
        except Exception as e: print('v94 story pages skipped: ' + str(e))
    wr('news/latest.json', latest_json(items, posts))
    if items: wr('news/feed.xml', news_feed_xml(items))        # v29: full-text RSS for readers and AI crawlers
    try: put_home_latest(items, today)                                 # v127: Latest news under the hero
    except Exception as e: print('v126 latest news on the homepage skipped: ' + str(e))
    try:
        import build_theme; build_theme.build()                        # v130: the light and dark button on the homepage and the Clients page
    except Exception as e: print('v130 theme button skipped: ' + str(e))
    try: home_tabbar()                                                 # v95: news60 in the phone tab bar
    except Exception as e: print('v95 tab bar skipped: ' + str(e))
    # v29: the homepage no longer carries the wire. The builder above is left in place
    # so the strip can be brought back by returning it again, but nothing is emitted now.
    return items, bar, ''
