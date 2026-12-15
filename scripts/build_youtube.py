"""v101 (15 Dec 2026): videos from the NMX Labs YouTube channel on the site.

Neeraj: "I want a section on the website to show YouTube videos from the channel."

- On GitHub, every build reads the channel's public feed (no key, no sign-in) and keeps the list in
  content/youtube.json: title, date, views, and whether each one is a Short. The feed only lists the latest 15,
  so older videos stay in the saved list; once a day the saved ones are checked and anything deleted or made
  private is dropped. If YouTube can't be reached, the last saved list is used and nothing breaks.
- /videos/ gets "From our YouTube channel" at the top: Shorts in a row and longer videos in a grid. They play on
  the page only after a tap (youtube-nocookie), so the page stays light. Each has VideoObject data for Google.
- The homepage gets the latest Shorts in a row that opens them on YouTube, above the Pinterest section.
- The Content Creator's YouTube ideas desk reads content/youtube.json, so new ideas don't repeat a video.
- Every page's Organization data lists the channel under sameAs. Nothing visible is added to menus or footers.
- The 30-minute check (build.py --due) asks for a build when the feed shows a video the site doesn't have yet.
"""
import os, re, json, html, datetime as dt
import urllib.request, urllib.error
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
CHANNEL_ID = 'UC-Y-8OmJ7tm285GW8VNRBwQ'
FEED = 'https://www.youtube.com/feeds/videos.xml?channel_id=' + CHANNEL_ID
CHANNEL_URL = 'https://www.youtube.com/channel/' + CHANNEL_ID
DATA = os.path.join(ROOT, 'content', 'youtube.json')
UA = 'Mozilla/5.0 (compatible; labsnmx-build/1.0; +https://labsnmx.com)'
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015', 'm': 'http://search.yahoo.com/mrss/'}
KEEP = 60
WRITTEN, NOTES = [], []


def esc(t): return html.escape(str(t or ''), quote=True)
def rd(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f: return f.read()
def wr(rel, s):
    p = os.path.join(ROOT, rel)
    old = None
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f: old = f.read()
    if old == s: return False
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: f.write(s)
    WRITTEN.append(rel); return True


def saved():
    try:
        with open(DATA, encoding='utf-8') as f: d = json.load(f)
        return d if isinstance(d, dict) and isinstance(d.get('videos'), list) else {}
    except Exception: return {}


def get(url, timeout=15):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-IN,en;q=0.8'})
    with urllib.request.urlopen(req, timeout=timeout) as r: return r.read()


def parse(xml_bytes):
    """The channel feed -> [{id, title, published, updated, description, views, thumb}] (newest first)."""
    root = ET.fromstring(xml_bytes)
    out = []
    for e in root.findall('a:entry', NS):
        vid = (e.findtext('yt:videoId', '', NS) or '').strip()
        if not re.fullmatch(r'[\w-]{11}', vid): continue
        g = e.find('m:group', NS)
        st = g.find('m:community/m:statistics', NS) if g is not None else None
        th = g.find('m:thumbnail', NS) if g is not None else None
        out.append({'id': vid, 'title': (e.findtext('a:title', '', NS) or '').strip(),
                    'published': (e.findtext('a:published', '', NS) or '').strip(), 'updated': (e.findtext('a:updated', '', NS) or '').strip(),
                    'description': ((g.findtext('m:description', '', NS) if g is not None else '') or '').strip()[:600],
                    'views': int(st.get('views')) if st is not None and str(st.get('views') or '').isdigit() else None,
                    'thumb': th.get('url') if th is not None and str(th.get('url') or '').startswith('https://') else f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg'})
    return out


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None


def is_short(vid):
    """True when youtube.com/shorts/<id> answers itself (a Short); False when it sends you to /watch; None if unsure."""
    op = urllib.request.build_opener(_NoRedirect)
    req = urllib.request.Request(f'https://www.youtube.com/shorts/{vid}', method='HEAD', headers={'User-Agent': UA})
    try:
        with op.open(req, timeout=10) as r: return r.status == 200
    except urllib.error.HTTPError as e:
        loc = e.headers.get('Location', '') if e.headers else ''
        if e.code in (301, 302, 303, 307, 308) and '/watch' in loc: return False
        return None
    except Exception: return None


def gone(vid):
    """True when YouTube says the video no longer exists or isn't public (oEmbed 401/403/404)."""
    try: get(f'https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={vid}', 10); return False
    except urllib.error.HTTPError as e: return e.code in (401, 403, 404)
    except Exception: return False


def refresh(today, fetch=True):
    """Updates content/youtube.json from the feed. Returns the list to show (the saved one if YouTube can't be read)."""
    old = saved(); have = {v['id']: v for v in old.get('videos', []) if isinstance(v, dict) and v.get('id')}
    if not fetch: return old.get('videos', [])
    try: feed = parse(get(FEED))
    except Exception as e:
        NOTES.append('YouTube feed not read (' + str(e)[:120] + '); the last saved list is shown.'); return old.get('videos', [])
    merged = dict(have)
    for v in feed:
        prev = have.get(v['id'], {})
        x = dict(prev); x.update({k: val for k, val in v.items() if val is not None})
        if x.get('short') is None:
            s = is_short(v['id'])
            if s is None and re.search(r'#shorts?\b', (v['title'] + ' ' + v['description']).lower()): s = True
            if s is not None: x['short'] = s
        merged[v['id']] = x
    in_feed = {v['id'] for v in feed}
    if old.get('checked') != today:                                     # once a day: drop older ones that were deleted or made private
        for vid in [k for k in merged if k not in in_feed]:
            if gone(vid): merged.pop(vid, None); NOTES.append(f'YouTube video {vid} is no longer public; taken off the site.')
    vids = sorted(merged.values(), key=lambda v: v.get('published') or '', reverse=True)[:KEEP]
    d = {'_how': 'Written by scripts/build_youtube.py from the public feed of ' + CHANNEL_URL + '. Edit nothing here; it refreshes on every build.',
         'channel': CHANNEL_URL, 'checked': today, 'videos': vids}
    body = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
    if old.get('videos') == vids and old.get('checked') == today: return vids
    wr('content/youtube.json', body)
    return vids


def due():
    """For the 30-minute check: a reason when the feed has a video the site doesn't show yet."""
    have = {v.get('id') for v in saved().get('videos', []) if isinstance(v, dict)}
    try: feed = parse(get(FEED, 10))
    except Exception: return []
    new = [v for v in feed if v['id'] not in have]
    return [f'YouTube: “{new[0]["title"][:60]}”' + (f' and {len(new) - 1} more' if len(new) > 1 else '')] if new else []


# ------------------------------------------------------------------ pages
def _date(iso):
    try: return dt.datetime.fromisoformat(iso.replace('Z', '+00:00')).strftime('%-d %b %Y')
    except Exception: return ''


def _url(v): return f'https://www.youtube.com/shorts/{v["id"]}' if v.get('short') else f'https://www.youtube.com/watch?v={v["id"]}'


def _ld(v):
    o = {'@context': 'https://schema.org', '@type': 'VideoObject', 'name': v.get('title', ''), 'description': (v.get('description') or v.get('title', ''))[:300],
         'thumbnailUrl': f'https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg', 'uploadDate': v.get('published') or '',
         'embedUrl': f'https://www.youtube.com/embed/{v["id"]}', 'url': _url(v),
         'publisher': {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/'}}
    if isinstance(v.get('views'), int):
        o['interactionStatistic'] = {'@type': 'InteractionCounter', 'interactionType': {'@type': 'WatchAction'}, 'userInteractionCount': v['views']}
    return o


PLAY = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 6.3v11.4a.8.8 0 0 0 1.2.7l9-5.7a.8.8 0 0 0 0-1.4l-9-5.7a.8.8 0 0 0-1.2.7z" fill="currentColor"/></svg>')

PAGE_CSS = ('<style>.ytc{margin:8px 0 48px}.ytc-top{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:10px 24px;margin:0 0 16px}'
            '.ytc-top h2{margin:0;font-weight:500;font-size:clamp(24px,3vw,34px);letter-spacing:-.02em}.ytc-top a{color:inherit;font-weight:500;text-decoration:underline;text-underline-offset:4px}'
            '.ytc h3{font-weight:500;font-size:15px;margin:22px 0 10px;color:var(--muted,#6f6d67)}'
            '.ytc-row{list-style:none;margin:0;padding:2px 0 8px;display:flex;gap:14px;overflow-x:auto;scroll-snap-type:x proximity;scrollbar-width:thin}'
            '.ytc-row li{flex:0 0 clamp(150px,17vw,200px);scroll-snap-align:start}'
            '.ytc-grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px}'
            '.ytc-play{appearance:none;border:0;padding:0;margin:0;display:block;width:100%;position:relative;border-radius:18px;overflow:hidden;background:#111110;cursor:pointer;color:#fff}'
            '.ytc-row .ytc-play,.ytc-row iframe{aspect-ratio:9/16}.ytc-grid .ytc-play,.ytc-grid iframe{aspect-ratio:16/9}'
            '.ytc-play img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}'
            '.ytc-play span{position:absolute;left:50%;top:50%;width:52px;height:52px;margin:-26px 0 0 -26px;border-radius:50%;background:#ff0033;display:grid;place-items:center}'
            '.ytc-play span svg{width:24px;height:24px}.ytc iframe{display:block;width:100%;border:0;border-radius:18px;background:#000}'
            '.ytc-t{display:block;margin-top:8px;font-size:14px;line-height:1.35;color:inherit;text-decoration:none;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}'
            '.ytc-t:hover{text-decoration:underline}.ytc small{display:block;margin-top:2px;font-size:12.5px;color:var(--muted,#6f6d67)}</style>')
PAGE_JS = ('<script>document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".ytc-play");if(!b)return;'
           'var f=document.createElement("iframe");f.src="https://www.youtube-nocookie.com/embed/"+b.getAttribute("data-yt")+"?autoplay=1&playsinline=1&rel=0";'
           'f.title=b.getAttribute("aria-label")||"YouTube video";f.allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";'
           'f.referrerPolicy="strict-origin-when-cross-origin";f.allowFullscreen=true;b.replaceWith(f);});</script>')


def _tile(v):
    t = esc(v.get('title'))
    return (f'<li><button class="ytc-play" type="button" data-yt="{esc(v["id"])}" aria-label="Play: {t}">'
            f'<img src="https://i.ytimg.com/vi/{esc(v["id"])}/hqdefault.jpg" alt="" loading="lazy" decoding="async" width="480" height="360"><span>{PLAY}</span></button>'
            f'<a class="ytc-t" href="{esc(_url(v))}" target="_blank" rel="noopener">{t}</a><small>{esc(_date(v.get("published", "")))}</small></li>')


def page_section(vids):
    shorts = [v for v in vids if v.get('short') is True]
    longs = [v for v in vids if v.get('short') is not True]
    if not vids: return ''
    h = (f'<!--YT-CHANNEL--><section class="ytc" id="youtube" aria-labelledby="ytcH">{PAGE_CSS}<div class="ytc-top"><h2 id="ytcH">From our YouTube channel</h2>'
         f'<a href="{CHANNEL_URL}" target="_blank" rel="noopener">See the channel</a></div>')
    if shorts: h += ('<h3>Shorts</h3>' if longs else '') + '<ul class="ytc-row">' + ''.join(_tile(v) for v in shorts[:24]) + '</ul>'
    if longs: h += ('<h3>Videos</h3>' if shorts else '') + '<ul class="ytc-grid">' + ''.join(_tile(v) for v in longs[:12]) + '</ul>'
    return h + PAGE_JS + '</section><!--/YT-CHANNEL-->'


HOME_CSS = ('<style>.ytx{position:relative;z-index:2;padding:8px 0 28px}.ytx-top{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:12px 40px;margin-bottom:20px}'
            '.ytx-top h2{font-family:var(--font-display);font-size:clamp(32px,4.6vw,56px);line-height:.98;letter-spacing:-.03em;margin:0}'
            '.ytx-top p{color:var(--muted,#6f6d67);font-size:15px;line-height:1.6;max-width:46ch;margin:10px 0 0}'
            '.ytx-row{list-style:none;margin:0;padding:2px 0 8px;display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x proximity;scrollbar-width:thin}'
            '.ytx-row li{flex:0 0 clamp(140px,15vw,184px);scroll-snap-align:start}.ytx-row a{display:block;color:inherit;text-decoration:none}'
            '.ytx-pic{display:block;position:relative;aspect-ratio:9/16;border-radius:18px;overflow:hidden;background:#111110}'
            '.ytx-pic img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .6s cubic-bezier(.16,1,.3,1)}.ytx-row a:hover img{transform:scale(1.04)}'
            '.ytx-t{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin-top:8px;font-size:14px;line-height:1.35}'
            '.ytx-wide .ytx-row li{flex-basis:clamp(220px,26vw,300px)}.ytx-wide .ytx-pic{aspect-ratio:16/9}</style>')


def home_section(vids):
    shorts = [v for v in vids if v.get('short') is True]
    pick, wide = (shorts, False) if len(shorts) >= 3 else (vids, not shorts)
    if not pick: return ''
    li = ''.join(f'<li><a href="{esc(_url(v))}" target="_blank" rel="noopener" data-pixel-event="youtube" data-pixel-source="home_shorts">'
                 f'<span class="ytx-pic"><img src="https://i.ytimg.com/vi/{esc(v["id"])}/hqdefault.jpg" alt="" loading="lazy" decoding="async" width="480" height="360"></span>'
                 f'<span class="ytx-t">{esc(v.get("title"))}</span></a></li>' for v in pick[:10])
    return (f'<!--YT-HOME--><section class="ytx{" ytx-wide" if wide else ""}" aria-labelledby="ytxH">{HOME_CSS}<div class="ytx-top"><div><h2 id="ytxH">On our YouTube</h2>'
            '<p>Short videos on the design and marketing decisions hiding in everyday things.</p></div>'
            '<a class="bh-all" href="/videos/#youtube">See all videos</a></div>'
            f'<ul class="ytx-row">{li}</ul></section><!--/YT-HOME-->')


def put_page(vids):
    rel = 'videos/index.html'
    if not os.path.exists(os.path.join(ROOT, rel)): return
    s = rd(rel); sec = page_section(vids)
    s2 = re.sub(r'\s*<!--YT-CHANNEL-->.*?<!--/YT-CHANNEL-->', '', s, flags=re.S)
    s2 = re.sub(r'<script type="application/ld\+json" data-yt>.*?</script>\n?', '', s2, flags=re.S)
    if sec:
        m = re.search(r'<section class="video-grid"', s2) or re.search(r'</header>', s2)
        if not m: NOTES.append('videos page: no place found for the YouTube section'); return
        at = m.start() if m.group(0).startswith('<section') else m.end()
        s2 = s2[:at] + sec + '\n' + s2[at:]
        ld = ''.join('<script type="application/ld+json" data-yt>\n' + json.dumps(_ld(v), ensure_ascii=False, indent=1) + '\n</script>\n' for v in vids[:24])
        s2 = s2.replace('</head>', ld + '</head>', 1)
    if s2 != s: wr(rel, s2)


def put_home(vids):
    rel = 'index.html'
    s = rd(rel); sec = home_section(vids)
    s2 = re.sub(r'\s*<!--YT-HOME-->.*?<!--/YT-HOME-->', '', s, flags=re.S)
    if sec:
        if '<!--PINTEREST-HOME-->' in s2: s2 = s2.replace('<!--PINTEREST-HOME-->', sec + '\n\n    <!--PINTEREST-HOME-->', 1)
        elif '<!--/HOME-BLOG-ORBIT-->' in s2: s2 = s2.replace('<!--/HOME-BLOG-ORBIT-->', '<!--/HOME-BLOG-ORBIT-->\n\n    ' + sec, 1)
        else: NOTES.append('home page: no place found for the YouTube row'); return
    if s2 != s: wr(rel, s2)


def same_as(s):
    """Adds the channel to the Organization's sameAs on any page. Safe to run any number of times."""
    if CHANNEL_URL in s or '"sameAs"' not in s: return s
    def one(m):
        body = m.group(1)
        if 'instagram.com/_nmxlabs' not in body: return m.group(0)
        last = list(re.finditer(r'"https://[^"]+"', body))[-1]
        ind = re.search(r'\n(\s*)"https://', body)
        sep = (',\n' + ind.group(1)) if ind else ', '
        return '"sameAs": [' + body[:last.end()] + sep + f'"{CHANNEL_URL}"' + body[last.end():] + ']'
    return re.sub(r'"sameAs": \[(.*?)\]', one, s, flags=re.S)


def build(today, fetch=True):
    vids = refresh(today, fetch)
    put_page(vids); put_home(vids)
    n = sum(1 for v in vids if v.get('short') is True)
    print(f'YouTube: {len(vids)} videos on the site ({n} Shorts)')
    return vids
