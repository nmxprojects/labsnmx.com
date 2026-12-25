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

v126 (23 Dec 2026): both sections redrawn in YouTube's own manner (assets/yt.css and yt.js): the channel with Subscribe and
Watch on YouTube, chips, and a real grid instead of a sideways row. A tap plays on our page; YouTube is one press away.
Each video's own picture is kept here as a small WebP (assets/yt/<id>.webp), tall for a Short, so the grid is light and sharp.

v127 (23 Dec 2026): the homepage section is a player: covers in glass frames that fan out around the one in front, his Subscribe
Now graphic above them and one glass bar below (previous, play, pause, next, seek, sound, YouTube, all videos), in a grey and white
tint. assets/yt-home.css and yt-home.js. /videos/ keeps the grid (yt.css, yt.js).

v130 (24 Dec 2026): in step with the channel. A video that was deleted, hidden or renamed on YouTube is taken off (or renamed)
at the next build, whatever its age: our own backend compares the two lists every 5 minutes, starts the build and says here what
changed (action=yt). Until the build is live, assets/yt-sync.js takes it off the page. No Subscribe graphic any more.
"""
import os, re, json, html, datetime as dt
import urllib.request, urllib.error
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
CHANNEL_ID = 'UC-Y-8OmJ7tm285GW8VNRBwQ'
FEED = 'https://www.youtube.com/feeds/videos.xml?channel_id=' + CHANNEL_ID
CHANNEL_URL = 'https://www.youtube.com/channel/' + CHANNEL_ID
HANDLE = '@nmxlabs'
HANDLE_URL = 'https://www.youtube.com/' + HANDLE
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


PICS = 'assets/yt'


def _pillow():
    try:
        from PIL import Image; return Image
    except Exception:
        try:
            import build_news; return build_news._pil()
        except Exception: return None


def _download(vid, short):
    """The best picture YouTube has. For a Short: the tall cover that was picked, else a tall frame; then the wide ones."""
    for name in (('oardefault', 'oar2') if short else ()) + ('maxresdefault', 'sddefault', 'hqdefault'):
        try: b = get(f'https://i.ytimg.com/vi/{vid}/{name}.jpg', 12)
        except urllib.error.HTTPError: continue                          # a missing size answers 404 (with a small grey picture)
        if len(b) > 1500: return name, b
    return '', b''


def _shrink(Image, raw, short):
    """A light WebP in the shape the tile has: 360 x 640 for a Short, 720 x 405 for a video (about 20 to 40 KB instead of 200)."""
    import io
    im = Image.open(io.BytesIO(raw)).convert('RGB'); w, h = im.size
    if w <= 130: return b''
    W, H = (360, 640) if short else (720, 405)
    k = max(W / w, H / h); nw, nh = max(W, round(w * k)), max(H, round(h * k))
    im = im.resize((nw, nh), Image.LANCZOS); x, y = (nw - W) // 2, (nh - H) // 2
    out = io.BytesIO(); im.crop((x, y, x + W, y + H)).save(out, 'WEBP', quality=80, method=6); return out.getvalue()


def pictures(vids, today):
    """v126: keeps a small copy of each video's own picture on the site, so the grid is light and sharp. A new video is asked again
    once a day for ten days, because YouTube makes the big sizes late and the cover can still be changed."""
    Image = _pillow()
    if Image is None: NOTES.append('YouTube pictures: Pillow is not here, so the pictures come from YouTube directly.'); return
    fresh = (dt.date.fromisoformat(today) - dt.timedelta(days=10)).isoformat(); os.makedirs(os.path.join(ROOT, PICS), exist_ok=True); asked = 0
    for v in vids:
        rel = f'{PICS}/{v["id"]}.webp'; f = os.path.join(ROOT, rel); here = os.path.exists(f)
        young = (v.get('published') or '')[:10] >= fresh and v.get('picday') != today
        if here and v.get('pic') == '/' + rel and not young: continue
        if asked >= 45: break
        asked += 1
        try:
            name, raw = _download(v['id'], v.get('short') is True); body = _shrink(Image, raw, v.get('short') is True) if raw else b''
        except Exception as e: NOTES.append(f'YouTube picture of {v["id"]} not read: {str(e)[:80]}'); continue
        if not body: continue
        if (v.get('published') or '')[:10] >= fresh: v['picday'] = today
        else: v.pop('picday', None)
        if not here or open(f, 'rb').read() != body:
            with open(f, 'wb') as o: o.write(body)
            WRITTEN.append(rel)
        v['pic'] = '/' + rel
    keep = {v['id'] + '.webp' for v in vids}
    for n in os.listdir(os.path.join(ROOT, PICS)):
        if re.fullmatch(r'[\w-]{11}\.webp', n) and n not in keep: os.remove(os.path.join(ROOT, PICS, n))


def missing(v, feed):
    """v129: True when a video is newer than the oldest one in the channel's feed and still isn't in it. That only happens when it was taken down."""
    first = min((x.get('published') or '9' for x in feed), default='9')
    return (v.get('published') or '') > first and v.get('id') not in {x['id'] for x in feed}


def backend_says(have):
    """v130: what our own backend saw on the channel: (ids that are gone, {id: new title}). Nothing when it can't be asked."""
    try:
        m = re.search(r"BACKEND_URL:\s*'(https://script\.google\.com/macros/s/[\w-]+/exec)'", rd('assets/nmx.js'))
        j = json.loads(get(m.group(1) + '?action=yt', 30)) if m else {}
        if not j.get('ok'): return set(), {}
        off = {x for x in j.get('gone') or [] if isinstance(x, str) and re.fullmatch(r'[\w-]{11}', x) and x in have}
        if len(off) > max(3, len(have) // 2): off = {x for x in off if gone(x)}          # half the channel at once: YouTube is asked about each one again
        names = {k: ' '.join(str(v).split())[:200] for k, v in (j.get('titles') or {}).items() if k in have and str(v).strip()}
        return off, names
    except Exception: return set(), {}


def refresh(today, fetch=True):
    """Updates content/youtube.json from the feed. Returns the list to show (the saved one if YouTube can't be read)."""
    old = saved(); was = json.dumps(old.get('videos'), sort_keys=True); have = {v['id']: v for v in old.get('videos', []) if isinstance(v, dict) and v.get('id')}
    if not fetch: return old.get('videos', [])
    try: feed = parse(get(FEED))
    except Exception as e:
        NOTES.append('YouTube feed not read (' + str(e)[:120] + '); the last saved list is shown.'); return old.get('videos', [])
    merged = dict(have); off, names = backend_says(have)
    for v in feed:
        if v['id'] in off or (v['id'] not in have and gone(v['id'])): continue                                    # v130: taken down, but the feed still lists it for a while
        prev = have.get(v['id'], {})
        x = dict(prev); x.update({k: val for k, val in v.items() if val is not None})
        if x.get('short') is None:
            s = is_short(v['id'])
            if s is None and re.search(r'#shorts?\b', (v['title'] + ' ' + v['description']).lower()): s = True
            if s is not None: x['short'] = s
        merged[v['id']] = x
    for vid in off:
        if merged.pop(vid, None): NOTES.append(f'YouTube video {vid} was taken down or hidden; taken off the site.')
    for vid, t in names.items():
        if vid in merged and vid not in {v['id'] for v in feed}: merged[vid]['title'] = t
    for vid in [k for k in merged if k not in {v['id'] for v in feed}]:  # deleted or made private: a recent one is looked up at once (v129), older ones once a day
        if (old.get('checked') != today or missing(merged[vid], feed)) and gone(vid): merged.pop(vid, None); NOTES.append(f'YouTube video {vid} is no longer public; taken off the site.')
    vids = sorted(merged.values(), key=lambda v: v.get('published') or '', reverse=True)[:KEEP]
    try: pictures(vids, today)
    except Exception as e: NOTES.append('YouTube pictures not checked: ' + str(e)[:120])
    d = {'_how': 'Written by scripts/build_youtube.py from the public feed of ' + CHANNEL_URL + '. Edit nothing here; it refreshes on every build.',
         'channel': CHANNEL_URL, 'checked': today, 'videos': vids}
    body = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
    if was == json.dumps(vids, sort_keys=True) and old.get('checked') == today: return vids                 # nothing new since this morning
    wr('content/youtube.json', body)
    return vids


def due():
    """For the 30-minute check: a reason when the feed has a video the site doesn't show yet, or the site shows one that was taken down."""
    have = {v.get('id') for v in saved().get('videos', []) if isinstance(v, dict)}
    try: feed = parse(get(FEED, 10))
    except Exception: return []
    new = [v for v in feed if v['id'] not in have and not gone(v['id'])]                                          # v130: a deleted one can stay in the feed for a while
    if not new:
        off = [v for v in saved().get('videos', []) if isinstance(v, dict) and v.get('id') and missing(v, feed) and gone(v['id'])]
        if off: return [f'YouTube: “{str(off[0].get("title"))[:60]}” was taken down']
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
         'creator': {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/', 'sameAs': [CHANNEL_URL]},                     # v132: Google reads it since September 2026
         'publisher': {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/'}}
    if isinstance(v.get('views'), int):
        o['interactionStatistic'] = {'@type': 'InteractionCounter', 'interactionType': {'@type': 'WatchAction'}, 'userInteractionCount': v['views']}
    return o


# YouTube's own icon, unaltered: the red is #FF0033, as brand.youtube asks since its last update
ICON = ('<svg viewBox="0 0 256 180" aria-hidden="true"><path fill="#f03" d="M250.346 28.075A32.18 32.18 0 0 0 227.69 5.418C207.824 0 127.87 0 127.87 0S47.912.164 28.046 5.582A32.18 32.18 0 0 0 5.39 28.24'
        'c-6.009 35.298-8.34 89.084.165 122.97a32.18 32.18 0 0 0 22.656 22.657c19.866 5.418 99.822 5.418 99.822 5.418s79.955 0 99.82-5.418a32.18 32.18 0 0 0 22.657-22.657c6.338-35.348 8.291-89.1-.164-123.134"/>'
        '<path fill="#fff" d="m102.421 128.06l66.328-38.418l-66.328-38.418z"/></svg>')
VER = '132'
CSS = f'<link rel="stylesheet" href="/assets/yt.css?v={VER}">'
JS = f'<script src="/assets/yt.js?v={VER}" defer></script><script src="/assets/yt-sync.js?v={VER}" defer></script>'


def _views(n):
    """882 views, 57K views, 1.4K views: YouTube's own way of rounding. Under a hundred it says nothing."""
    if not isinstance(n, int) or n < 100: return ''
    if n < 1000: return f'{n} views'
    if n < 10000: return f'{n // 100 / 10:g}K views'
    if n < 1000000: return f'{n // 1000}K views'
    return f'{n // 100000 / 10:g}M views'


def _pic(v):
    if v.get('pic', '').startswith('/') and os.path.exists(os.path.join(ROOT, v['pic'].lstrip('/'))): return v['pic']
    return f'https://i.ytimg.com/vi/{v["id"]}/' + ('oar2' if v.get('short') is True else 'hqdefault') + '.jpg'


def _ms(v):
    try: return int(dt.datetime.fromisoformat((v.get('published') or '').replace('Z', '+00:00')).timestamp())
    except Exception: return 0


def _tile(v, src):
    t, sh = esc(v.get('title')), v.get('short') is True
    n, d = _views(v.get('views')), _date(v.get('published', ''))
    w, h = (360, 640) if sh else (640, 360)
    meta = (n + ' · ' if n and d else n) + (f'<time datetime="{esc(v.get("published"))}">{d}</time>' if d else '')
    return (f'<li data-t="{_ms(v)}" data-v="{int(v.get("views") or 0)}"><a class="yt-v" href="{esc(_url(v))}" target="_blank" rel="noopener" data-yt="{esc(v["id"])}"{" data-short" if sh else ""} data-pixel-event="youtube" data-pixel-source="{src}">'
            f'<span class="yt-pic"><img src="{esc(_pic(v))}" data-id="{esc(v["id"])}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async"></span>'
            f'<span class="yt-t">{t}</span><span class="yt-m">{meta}</span></a></li>')


def _head(hid, title, about, src, nshorts, nlong):
    n = [f'{nshorts} Short' + ('s' if nshorts != 1 else '')] * bool(nshorts) + [f'{nlong} video' + ('s' if nlong != 1 else '')] * bool(nlong)
    return (f'<div class="yt-head"><a class="yt-av" href="{HANDLE_URL}" target="_blank" rel="noopener" aria-label="NMX Labs on YouTube" data-pixel-event="youtube" data-pixel-source="{src}"><img src="/assets/pwa/icon-192.png" alt="" width="88" height="88" loading="lazy" decoding="async"></a>'
            f'<div class="yt-id"><h2 id="{hid}">{title}</h2><p class="yt-hd">{ICON}<b>/{HANDLE}</b><span>· {" · ".join(n)}</span></p><p class="yt-about">{about}</p></div>'
            f'<div class="yt-cta"><a class="yt-b yt-b--on" href="{HANDLE_URL}?sub_confirmation=1" target="_blank" rel="noopener" data-pixel-event="youtube" data-pixel-source="{src}_subscribe">Subscribe</a>'
            f'<a class="yt-b" href="{HANDLE_URL}" target="_blank" rel="noopener" data-pixel-event="youtube" data-pixel-source="{src}_watch">{ICON}Watch on YouTube</a></div></div>')


ABOUT = 'Short videos on the design and marketing decisions hiding in everyday things.'


def page_section(vids):
    shorts = [v for v in vids if v.get('short') is True]
    longs = [v for v in vids if v.get('short') is not True]
    if not vids: return ''
    both = bool(shorts and longs)
    h = (f'<!--YT-CHANNEL--><section class="yt yt-page" id="youtube" aria-labelledby="ytcH">{CSS}' + _head('ytcH', 'NMX Labs', ABOUT, 'videos', len(shorts), len(longs)) + '<div class="yt-bar"><div class="yt-chips">')
    if both: h += '<button type="button" class="yt-c" data-ytshow="all" aria-pressed="true">All</button><button type="button" class="yt-c" data-ytshow="shorts" aria-pressed="false">Shorts</button><button type="button" class="yt-c" data-ytshow="videos" aria-pressed="false">Videos</button>'
    h += '</div><div class="yt-chips" style="margin-left:auto"><button type="button" class="yt-c" data-ytsort="new" aria-pressed="true">Latest</button><button type="button" class="yt-c" data-ytsort="top" aria-pressed="false">Popular</button></div></div>'
    if shorts:
        more = len(shorts) > 10
        h += ('<div data-ytpane="all shorts">' + ('<h3 class="yt-h3">Shorts</h3>' if both else '') + f'<ul class="yt-shorts" id="ytShorts" data-ytlist{" data-fold=10" if more else ""}>' + ''.join(_tile(v, 'videos_short') for v in shorts[:48]) + '</ul>'
              + ('<div class="yt-more"><button type="button" class="yt-b" data-ytmore="ytShorts">Show more</button></div>' if more else '') + '</div>')
    if longs: h += '<div data-ytpane="all videos">' + ('<h3 class="yt-h3">Videos</h3>' if both else '') + f'<ul class="yt-long" data-n="{len(longs[:24])}" data-ytlist>' + ''.join(_tile(v, 'videos_long') for v in longs[:24]) + '</ul></div>'
    return h + JS + '</section><!--/YT-CHANNEL-->'


HOME_NEW, HOME_TOP = 9, 3


def home_pick(vids):
    """The newest nine to the right of the front cover, and the three most watched of the rest to its left (it goes round)."""
    new = vids[:HOME_NEW]
    top = sorted(vids[HOME_NEW:], key=lambda v: v.get('views') or 0, reverse=True)[:HOME_TOP]
    return new + top[::-1]


def _ic(d, extra=''): return f'<svg viewBox="0 0 24 24" aria-hidden="true"{extra}>{d}</svg>'


def _cover(v, i):
    sh = v.get('short') is True; n, d = _views(v.get('views')), _date(v.get('published', '')); w, h = (360, 640) if sh else (640, 360)
    meta = (n + ' · ' if n and d else n) + (f'<time datetime="{esc(v.get("published"))}">{d}</time>' if d else '')
    return (f'<li class="vs-c{"" if sh else " w"}"><a href="{esc(_url(v))}" target="_blank" rel="noopener" data-yt="{esc(v["id"])}" data-pixel-event="youtube" data-pixel-source="home_cover">'
            f'<span class="vs-pic"><img src="{esc(_pic(v))}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async"></span>'
            f'<span class="vs-cap"><span class="vs-t">{esc(v.get("title"))}</span><span class="vs-m">{meta}</span></span></a></li>')


def home_tone():
    """The look chosen in the Creator (Homepage news): flip, match or dark. The same choice as scripts/build_news.py, so both blocks agree."""
    try: v = json.load(open(os.path.join(ROOT, 'content', 'home-carousel.json'), encoding='utf-8')).get('tone')
    except Exception: v = None
    return v if v in ('flip', 'match', 'dark') else 'flip'


def home_section(vids):
    if not vids: return ''
    L = home_pick(vids); v = L[0]
    back = _ic('<path d="M11 6.7v10.6L3.7 12zM20.3 6.7v10.6L13 12z"/>'); fwd = _ic('<path d="M13 6.7v10.6l7.3-5.3zM3.7 6.7v10.6L11 12z"/>')
    play = _ic('<path d="M8 5.4v13.2L18.6 12z"/>', ' class="pl"') + _ic('<path d="M7.2 5.6h2.4v12.8H7.2zM14.4 5.6h2.4v12.8h-2.4z"/>', ' class="pa"')
    grid = _ic('<path d="M5 5h4.6v4.6H5zM14.4 5H19v4.6h-4.6zM5 14.4h4.6V19H5zM14.4 14.4H19V19h-4.6z"/>')
    spk = '<path d="M4 9.6v4.8h3.2l4.6 3.9V5.7L7.2 9.6z"/>'
    sound = _ic(spk + '<path class="wv" d="M15.2 9.2a4 4 0 0 1 0 5.6M17.9 6.6a7.7 7.7 0 0 1 0 10.8"/>', ' class="on"') + _ic(spk + '<path class="wv" d="m15.6 9.6 4.8 4.8M20.4 9.6l-4.8 4.8"/>', ' class="off"')
    return (f'<!--YT-HOME--><section class="vs" id="videos" data-tone="{home_tone()}" aria-labelledby="vsH"><link rel="stylesheet" href="/assets/yt-home.css?v={VER}"><div class="vs-amb" aria-hidden="true"></div>'
            f'<h2 id="vsH" class="vs-sr">Our videos</h2>'
            f'<a class="vs-duo" href="{HANDLE_URL}" target="_blank" rel="noopener" aria-label="NMX Labs on YouTube" data-pixel-event="youtube" data-pixel-source="home_logos">'
            '<img class="nmx dk" src="/assets/nmx-logo-white.png" alt="" width="520" height="96" loading="lazy" decoding="async"><img class="nmx lt" src="/assets/logo.png" alt="" width="760" height="141" loading="lazy" decoding="async"><i></i>'
            '<img class="yt dk" src="/assets/youtube-logo-dark.svg" alt="" width="512" height="113" loading="lazy" decoding="async"><img class="yt lt" src="/assets/youtube-logo-light.svg" alt="" width="512" height="113" loading="lazy" decoding="async"></a>'
            '<div class="vs-flow"><ul>' + ''.join(_cover(x, i) for i, x in enumerate(L)) + '</ul></div>'
            f'<p class="vs-line">{ABOUT} <a href="/videos/#youtube">All videos</a></p>'
            '<div class="vs-bar" role="group" aria-label="Video player">'
            f'<div class="vs-keys"><button type="button" class="vs-k vs-prev" aria-label="Previous video" title="Previous">{back}</button><button type="button" class="vs-k vs-play" aria-label="Play" title="Play or pause">{play}</button><button type="button" class="vs-k vs-next" aria-label="Next video" title="Next">{fwd}</button></div>'
            f'<div class="vs-now"><img class="vs-th" src="{esc(_pic(v))}" alt="" width="48" height="48" loading="lazy" decoding="async"><p class="vs-tx"><b>{esc(v.get("title"))}</b><span></span></p><span class="vs-eq" aria-hidden="true">{"<i></i>" * 11}</span><input type="range" class="vs-seek" min="0" max="1000" value="0" aria-label="Place in the video" disabled></div>'
            f'<div class="vs-keys"><a class="vs-k vs-yt" href="{esc(_url(v))}" target="_blank" rel="noopener" aria-label="Watch on YouTube" title="Watch on YouTube" data-pixel-event="youtube" data-pixel-source="home_watch">{ICON.replace("<svg ", "<svg class=\"yt\" ", 1)}</a><a class="vs-k vs-all" href="/videos/#youtube" aria-label="All videos" title="All videos">{grid}</a><button type="button" class="vs-k vs-snd" aria-label="Turn sound off" aria-pressed="true" title="Sound">{sound}</button></div></div>'
            f'<p class="vs-sr vs-say" aria-live="polite"></p><script src="/assets/yt-home.js?v={VER}" defer></script><script src="/assets/yt-sync.js?v={VER}" defer></script></section><!--/YT-HOME-->')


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
