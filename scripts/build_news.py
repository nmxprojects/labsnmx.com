#!/usr/bin/env python3
"""
NMX Labs v6: the news layer. Called by scripts/build.py on every run (nightly and whenever content changes).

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
    return [x['title'][:60] for x in items if not x.get('live_at') and due(x, today, now_hm)]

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
    """v15: one notification per story marked "push": "instant", the moment it goes live."""
    jobs = []
    for x in PUSH:
        img = (SITE + x['image']) if str(x.get('image') or '').startswith('/') else ''
        jobs.append({'title': clip(x.get('push_title') or x['title'], 90), 'message': clip(x.get('push_text') or x.get('take') or x.get('summary'), 200),
                     'url': f'{SITE}/news/#{x["id"]}', 'image': img, 'audience': 'all' if x.get('push_audience') == 'all' else 'blog', 'ids': [x['id']]})
    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        with open(out, 'a', encoding='utf-8') as f: f.write('push_news=' + json.dumps(jobs, ensure_ascii=True) + '\n')
    for j in jobs: print(f'Instant notification queued ({j["audience"]}): {j["title"]}')
    return jobs

def load(today, live_slugs, now_hm='23:59'):
    p = os.path.join(ROOT, 'content', 'news.json')
    if not os.path.exists(p): return []
    items = [x for x in json.load(open(p, encoding='utf-8')).get('items', []) if due(x, today, now_hm) and x.get('title')]   # v15: date and time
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
    def news_item(x): return {'href': f'/news/#{x["id"]}', 'k': x.get('region') if x.get('region') not in (None, 'Global') else x['topic'], 't': x['title'], 'd': x['date'], 'own': False}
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
def load_slides(today):
    """v7: graphic slides for the homepage carousel (content/home-carousel.json), live between their start and end dates."""
    p = os.path.join(ROOT, 'content', 'home-carousel.json')
    if not os.path.exists(p): return []
    try: slides = json.load(open(p, encoding='utf-8')).get('slides', [])
    except Exception as e: print('home-carousel.json not read: ' + str(e)); return []
    ok = []
    for x in slides:
        if not x.get('image') or x.get('active') is False: continue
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

def strip_marks(s):
    """Citation markers ([2.1.3], [3-9]) belong on the news page, never in a 30-word brief."""
    s = re.sub(r'\[[0-9][0-9.,\s\u2013-]*\]', '', str(s or ''))
    s = re.sub(r'\s+([.,;:!?])', r'\1', s)             # the marker took its space with it
    return re.sub(r'\s+', ' ', s).strip()

def brief_of(x, n=BRIEF_WORDS):
    """v28: an Inshorts-style brief - whole sentences, never more than n words.
    Uses the story's own "brief" when the desk wrote one, otherwise builds one from the summary:
    as many complete sentences as fit, and only if even the first will not fit does it trim mid-sentence."""
    s = strip_marks(x.get('brief') or x.get('summary') or x.get('take') or '')
    if not s: return ''
    if len(s.split()) <= n: return s
    out, used = [], 0
    for sent in re.findall(r'[^.!?]+(?:[.!?]+|$)', s):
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
    for x in load_slides(today or (items[0]['date'] if items else '9999-12-31')):   # v7: graphic slides keep their places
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

# ------------------------------------------------------------------ the news page
def item_card(x, with_id=True, lead=False):
    links = [f'<a href="{esc(x["url"])}" target="_blank" rel="noopener">Source: {esc(x["source"])}</a>']
    if x.get('deep'): links.append(f'<a href="{esc(x["deep"])}">Our deep dive</a>')
    idattr = ' id="' + esc(x['id']) + '"' if with_id else ''
    reg = {'India': 'in', 'UK': 'uk', 'US': 'us', 'Middle East': 'me', 'Gulf': 'me', 'UAE': 'me'}.get(str(x.get('region') or ''), 'global')   # v9: for picks by country
    if x.get('youtube'): links.append(f'<a href="https://www.youtube.com/watch?v={esc(x["youtube"])}" target="_blank" rel="noopener">Watch on YouTube</a>')   # v9: optional "youtube": "<video id>"
    fig = ''
    if x.get('image'):                                                 # v15: the story's picture, with its caption and credit
        cr = esc(x.get('image_credit') or '')
        if cr and x.get('image_credit_url'): cr = f'<a href="{esc(x["image_credit_url"])}" target="_blank" rel="noopener">{cr}</a>'
        cap = ' '.join(b for b in [esc(x.get('image_caption') or ''), f'<span class="nw-credit">Image: {cr}</span>' if cr else ''] if b)
        fig = (f'<figure class="nw-fig"><img src="{esc(x["image"])}" alt="{esc(x.get("image_alt") or "")}" width="640" height="400" loading="lazy" decoding="async" style="width:100%;height:auto">'
               + (f'<figcaption>{cap}</figcaption>' if cap else '') + '</figure>')
    return (f'<article class="nw-item nw-item--{TONE[x["topic"]]}{" nw-item--lead" if lead else ""}"{idattr} data-region="{reg}" data-title="{esc(x["title"])}">{fig}'
            f'<p class="nw-meta"><span class="nw-tag">{esc(x["topic"])}</span><span>{esc(x.get("tag") or "")}{" · " + esc(x["region"]) if x.get("region") else ""}</span><time datetime="{x["date"]}">{esc(label(x))}</time></p>'
            f'<h3>{esc(x["title"])}</h3><p>{esc(x["summary"])}</p>'
            f'<p class="nw-take"><strong>NMX take:</strong> {esc(x["take"])}</p>'
            f'<p class="nw-links">{" · ".join(links)}</p></article>')

def news_page(items, posts):
    s = rd('news/index.html')
    if '<!--NEWS-FRONT-->' not in s:
        s = re.sub(r'<section class="news-curated".*?</section>', '<!--NEWS-FRONT--><!--/NEWS-FRONT-->', s, count=1, flags=re.S)
        s = s.replace('<link rel="stylesheet" href="/assets/site.css">', '<link rel="stylesheet" href="/assets/site.css">\n<link rel="stylesheet" href="/assets/news.css">', 1)
    if not items: return s
    lead, side = items[0], items[1:5]
    by = {t: [x for x in items if x['topic'] == t] for t, _, _ in TOPICS}
    blog_by = {t: [p for p in posts if CAT_TOPIC.get(p['category']) == t][:3] for t, _, _ in TOPICS}
    secs = []
    for t, title, line in TOPICS:
        rel = ''.join(f'<li><a href="/blog/{p["slug"]}/"><span>{esc(p["category_label"])}</span>{esc(p["title"])}</a></li>' for p in blog_by[t])
        secs.append(f'<section class="nw-sec" id="{t.lower()}" aria-labelledby="h-{t.lower()}"><div class="nw-sec-head"><h2 id="h-{t.lower()}">{title}</h2><p>{line}</p></div>'
                    f'<div class="nw-grid">{"".join(item_card(x) for x in by[t])}</div>'
                    + (f'<aside class="nw-blog"><h3>From our blog</h3><ul>{rel}</ul></aside>' if rel else '') + '</section>')
    jump = ''.join(f'<a href="#{t.lower()}">{title}</a>' for t, title, _ in TOPICS)
    front = (f'\n<p class="nw-updated">Updated {human(items[0]["date"])} · {len(items)} stories · new articles on the blog 3–4 times a week</p>\n'
             f'<nav class="nw-jump" aria-label="News sections">{jump}<a href="#wireH">Live wire</a></nav>\n'
             f'<section class="nw-front" aria-label="Top stories">{item_card(lead, False, True)}<div class="nw-side">'
             + ''.join(f'<a class="nw-mini nw-item--{TONE[x["topic"]]}" href="#{esc(x["id"])}"><span class="nw-tag">{esc(x["topic"])}</span><b>{esc(x["title"])}</b><time datetime="{x["date"]}">{esc(label(x))}</time></a>' for x in side)
             + '</div></section>\n' + '\n'.join(secs) + '\n')
    s = between(s, '<!--NEWS-FRONT-->', '<!--/NEWS-FRONT-->', front)
    s = re.sub(r'<h1>News feed</h1>', '<h1>News</h1>', s)
    s = re.sub(r'(<header class="page-head">\s*<p class="crumbs">.*?</p>\s*<h1>News</h1>\s*<p>).*?(</p>)',
               lambda m: m.group(1) + 'Design, AI and marketing news from around the world, picked by the studio and explained in two minutes, with an honest take on what it means for your brand. Every story links to its original source. Below it, a live wire of headlines refreshes itself through the day.' + m.group(2), s, count=1, flags=re.S)
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'News | NMX Labs', 'url': f'{SITE}/news/',
          'dateModified': items[0]['date'], 'description': 'Design, AI and marketing news, curated and explained by NMX Labs.',
          'mainEntity': {'@type': 'ItemList', 'itemListElement': [
              {'@type': 'ListItem', 'position': i + 1, 'url': f'{SITE}/news/#{x["id"]}', 'name': x['title']} for i, x in enumerate(items[:20])]}}
    block = '<script type="application/ld+json" id="news-ld">\n' + json.dumps(ld, ensure_ascii=False, indent=1) + '\n</script>'
    if 'id="news-ld"' in s: s = re.sub(r'<script type="application/ld\+json" id="news-ld">.*?</script>', lambda m: block, s, count=1, flags=re.S)
    else: s = s.replace('</head>', block + '\n</head>', 1)
    return s

def latest_json(items, posts):
    return json.dumps({'updated': items[0]['date'] if items else '', 'news': [{k: x.get(k, '') for k in ('id', 'date', 'topic', 'region', 'title', 'summary', 'take', 'source', 'url')} | {'link': f'{SITE}/news/#{x["id"]}'}
                                | ({'added_at': x['added_at']} if x.get('added_at') else {}) | ({'notify': True} if x.get('notify') else {})   # v11: for news notifications
                                | ({'image': SITE + x['image']} if str(x.get('image') or '').startswith('/') else {}) for x in items[:30]],
                       'posts': [{'title': p['title'], 'url': f'{SITE}/blog/{p["slug"]}/', 'date': p['date'], 'category': p['category_label']} for p in posts[:12]]},
                      ensure_ascii=False, indent=1) + '\n'

def build(today, posts, now_hm='23:59', live_run=False):
    """Returns (items, bar_html, home_news_html). Writes news/index.html and news/latest.json."""
    if live_run:                                                       # v15: never stamp or notify while previewing a day
        stamp_live(today, now_hm); push_jobs()
    items = load(today, {p['slug'] for p in posts}, now_hm)
    bar = bar_html(items, posts) if items else ''
    if os.path.exists(os.path.join(ROOT, 'news', 'index.html')): wr('news/index.html', news_page(items, posts))
    wr('news/latest.json', latest_json(items, posts))
    return items, bar, home_news_html(items, posts, bar, today) if items else ''
