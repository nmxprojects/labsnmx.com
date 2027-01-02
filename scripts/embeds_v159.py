"""v159 (30 Dec 2026): two things on finished pages, for posts that are live and for every new one.

1. Sources. A row of numbers after a sentence becomes one small link mark. The numbers are kept in data-n, the anchors the list at the
   end jumps back to are kept too, and assets/blog.js shows the sources in a small card when the mark is pressed.
2. Videos and posts. A YouTube video, and an Instagram, LinkedIn or X post, stands on a tablet drawn in CSS (assets/site.css, .dv).
   A video loads nothing but one still until somebody presses play (assets/social-embeds.js). The title and the channel come from YouTube's
   own public answer (oEmbed), asked once for each video on GitHub and kept in content/embeds.json.
3. Bare [1] and [2]. Key takeaways, the data search engines read, the news cards and the lists made for other tools carried them with nothing
   behind them. They go; the sentence in the text keeps its source.
v170: the mark stands after the full stop, and key takeaways and quick answers have theirs (marks_v170.py). Any link to a video plays on the
   page (assets/watch.js), so the button on the tablet says Watch.
4. Two posts whose pictures had been saved under one name (see PICTURES): a picture never stands under another picture's caption.
Running it again changes nothing.
"""
import glob, html, json, os, re, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try: import marks_v170
except Exception: marks_v170 = None
KEEP = os.path.join(ROOT, 'content', 'embeds.json')
WRITTEN, NOTES = [], []
MARK = ''          # the asterisk itself is written by assets/site.css, so that copied text and our lists stay clean
STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5v17M4.6 7.75l14.8 8.5M19.4 7.75 4.6 16.25"/></svg>'          # a drawing, for a few hours on 2 January 2027
CHAIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 14.5l5-5M8 11l-2.3 2.3a3.5 3.5 0 0 0 5 5L13 16M16 13l2.3-2.3a3.5 3.5 0 0 0-5-5L11 8"/></svg>'          # until 1 January 2027
PLAY = '<svg class="yt-play" viewBox="0 0 68 48" aria-hidden="true"><path d="M66.5 7.7a8.5 8.5 0 0 0-6-6C55.2.3 34 .3 34 .3s-21.2 0-26.5 1.4a8.5 8.5 0 0 0-6 6C0 13 0 24 0 24s0 11 1.5 16.3a8.5 8.5 0 0 0 6 6C12.8 47.7 34 47.7 34 47.7s21.2 0 26.5-1.4a8.5 8.5 0 0 0 6-6C68 35 68 24 68 24s0-11-1.5-16.3z" fill="#ff0000"/><path d="M45 24 27 14v20z" fill="#fff"/></svg>'
NAME = {'instagram': 'Instagram', 'x': 'X', 'linkedin': 'LinkedIn', 'youtube': 'YouTube'}
def _icon(n):                                                               # the site's own copies, assets/icons/brand
    try: return re.sub(r'\s*xmlns="[^"]*"', '', open(os.path.join(ROOT, 'assets', 'icons', 'brand', n + '.svg'), encoding='utf-8').read().strip()).replace('<svg ', '<svg aria-hidden="true" ', 1)
    except OSError: return ''
# what YouTube answered on 30 December 2026 for the videos in posts that were live then
SEED = {
 'EECnymmNdqU': ['Band Baaja Bitiya | Goel TMT', 'GOEL TMT', 1],
 'suIHOhNhgao': ['Introducing Skydive in ChatGPT: Use your computer at the speed of thought', 'OpenAI', 1],
 'z8CervZDrDU': ["Adobe Max 2026 Keynote: Generative AI Expands in Adobe's Creative Cloud Apps", 'PCMag', 1],
 'ciY3ytKVzO8': ['Adobe Creative Cloud MCP: AI Agents Edit For You', 'Mike Russell', 1],
 'td5jTgnOigw': ['Adobe MAX 2026: Everything Announced in Under 20 Minutes', 'App Design Tips', 1],
 'vXlck0LAAfs': ["How Desi Batman Became India's Viral AI Sensation | Jist", 'Jist', 1],
 'IeYlhKLHVuM': ['Desi Batman Sajan Sajan | देसी बॅटमॅन का होतोय Viral? Indian Creator Sujal Jaiswar | N18S', 'News18 Marathi', 1],
}
CAPTION = {'IeYlhKLHVuM': ('Four creative ingredients that help explain the Desi Batman format’s shareability.', 'News18 Marathi asks why Desi Batman is going viral.')}   # these words belong to the picture below it
YT = re.compile(r'(?:youtube(?:-nocookie)?\.com/(?:watch\?(?:[^"#]*&(?:amp;)?)?v=|shorts/|embed/|live/)|youtu\.be/)([A-Za-z0-9_-]{11})')
_KNOWN = None


def e(t): return html.escape(str(t or ''), quote=True).replace('&#x27;', '&#39;')
def plain(t): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t or ''))).strip()


def known():
    global _KNOWN
    if _KNOWN is None:
        try: _KNOWN = json.load(open(KEEP, encoding='utf-8'))
        except (OSError, ValueError): _KNOWN = {}
    return _KNOWN


def about(vid):
    """[title, channel, has a wide still]; asks YouTube once, on GitHub only"""
    k = known()
    if vid in k: return k[vid]
    if vid in SEED: return SEED[vid]
    if not os.environ.get('GITHUB_ACTIONS'): return ['', '', 0]
    try:
        q = urllib.parse.quote(f'https://www.youtube.com/watch?v={vid}', safe='')
        o = json.load(urllib.request.urlopen(urllib.request.Request(f'https://www.youtube.com/oembed?format=json&url={q}', headers={'User-Agent': 'labsnmx.com'}), timeout=8)); wide = 0
        try: wide = 1 if urllib.request.urlopen(urllib.request.Request(f'https://i.ytimg.com/vi/{vid}/maxresdefault.jpg', method='HEAD'), timeout=8).status == 200 else 0
        except Exception: pass
        k[vid] = [str(o.get('title') or '')[:200], str(o.get('author_name') or '')[:80], wide]
        os.makedirs(os.path.dirname(KEEP), exist_ok=True); json.dump(k, open(KEEP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); WRITTEN.append('content/embeds.json') if 'content/embeds.json' not in WRITTEN else None
        return k[vid]
    except Exception as x:
        NOTES.append(f'YouTube did not answer for {vid}: {x}'); return ['', '', 0]


# ---------------------------------------------------------------- 1. sources
RUN = re.compile(r'(?:\s*<sup class="fn"><a href="#note-\d+"[^>]*>\s*\[?\d+\]?\s*</a></sup>)+')
ONE = re.compile(r'<sup class="fn"><a href="#note-(\d+)"([^>]*)>')


def mark(m):
    seen, ids = [], []
    for n, rest in ONE.findall(m.group(0)):
        if n not in seen: seen.append(n)
        i = re.search(r'\bid="([^"]+)"', rest); ids.append(i[1] if i else '')
    first = f' id="{ids[0]}"' if ids and ids[0] else ''; k = len(seen)
    return (f'<sup class="fn fns"><a href="#note-{seen[0]}"{first} data-n="{" ".join(seen)}" aria-label="{"Source" if k == 1 else str(k) + " sources"}">{MARK}</a>'
            + ''.join(f'<i id="{i}"></i>' for i in ids[1:] if i) + '</sup>')


def sources(h):
    h = RUN.sub(mark, h).replace(CHAIN, MARK).replace(STAR, MARK); say = 'The asterisks in the text open these sources.'
    return h.replace('Numbered markers in the text link here.', say).replace('The small link marks in the text open these sources.', say).replace('The small stars in the text open these sources.', say) if 'class="fn fns"' in h else h


# ---------------------------------------------------------------- 2. the tablet
def video(vid, short=False, title='', who=''):
    t, a, wide = about(vid); t = t or title; a = a or who; url = f'https://www.youtube.com/{"shorts/" if short else "watch?v="}{vid}'; name = t or (a + ' on YouTube' if a else 'Video on YouTube')
    still = f'https://i.ytimg.com/vi/{vid}/{"maxresdefault" if wide else "hqdefault"}.jpg'; w, hh = (1280, 720) if wide else (480, 360)
    return (f'<div class="dv dv--yt{" dv--short" if short else ""}" data-yt="{vid}"{" data-short" if short else ""} data-title="{e(name)}"><div class="dv-s">'
            '<div class="dv-bar" aria-hidden="true"><img class="dv-l" src="/assets/youtube-logo-light.svg" alt="" width="100" height="22" loading="lazy" decoding="async"><img class="dv-d" src="/assets/youtube-logo-dark.svg" alt="" width="100" height="22" loading="lazy" decoding="async"><span class="dv-q">Search</span><span class="dv-u"></span></div>'
            f'<a class="dv-p" href="{url}" target="_blank" rel="noopener" aria-label="Play: {e(name)}"><img src="{still}" alt="" width="{w}" height="{hh}" loading="lazy" decoding="async">{PLAY}</a>'
            f'<div class="dv-i"><span class="dv-t">{e(name)}</span><span class="dv-c">' + (f'<span class="dv-a" aria-hidden="true">{e(a[0].upper())}</span><span class="dv-n">{e(a)}</span>' if a else '<span class="dv-n"></span>')
            + f'<a class="dv-b" href="{url}" target="_blank" rel="noopener" aria-label="Watch: {e(name)}">Watch</a></span></div></div></div>')


def post(plat, inner):
    top = _icon(plat); word = f'<span class="dv-w">{NAME[plat]}</span>'
    return f'<div class="dv dv--post dv--{plat}"><div class="dv-s"><div class="dv-bar" aria-hidden="true">{top}{word}<span class="dv-u"></span></div>{inner}</div></div>'


FIG = re.compile(r'<figure class="([^"]*)"([^>]*)>(.*?)</figure>', re.S)


def figure(m):
    cls, attrs, inner = m.groups(); c = cls.split(); cap = re.search(r'<figcaption\b.*?</figcaption>', inner, re.S); cap = cap[0] if cap else ''; at = lambda k: html.unescape((re.search(k + r'="([^"]*)"', attrs) or [0, ''])[1])
    if 'dv dv--' in inner and 'sx--youtube' not in c and 'video--dv' not in c: return m.group(0)
    if 'sx' in c and at('data-sx') == 'youtube':
        v = YT.search(at('data-sx-url'))
        if not v: return m.group(0)
        short = at('data-sx-kind') == 'short' or '/shorts/' in at('data-sx-url'); new = video(v[1], short, '', at('data-sx-handle'))
        cap2 = re.sub(r'\s*<a class="sx-src".*?</a>', '', cap, flags=re.S); cap2 = cap2 if plain(cap2) else ''      # the button on the tablet says it already
        return f'<figure class="{" ".join(c + ([] if "sx--dv" in c else ["sx--dv"]))}"{attrs}>{new}{cap2}</figure>'
    if 'sx' in c and at('data-sx') in ('instagram', 'x', 'linkedin'):
        b = re.search(r'<div class="sx-embed">.*</div>(?=\s*(?:<figcaption|$))', inner, re.S)
        return f'<figure class="{" ".join(c + ["sx--dv"])}"{attrs}>{post(at("data-sx"), b[0])}{cap}</figure>' if b else m.group(0)
    if 'video' in c:
        fr = re.search(r'<div class="video-frame"([^>]*)>\s*<iframe\b([^>]*)></iframe>\s*</div>', inner, re.S); old = re.search(r'<div class="dv dv--yt[^"]*" data-yt="([\w-]{11})"( data-short)? data-title="([^"]*)"', inner)
        if old: vid, short, t = old[1], bool(old[2]), html.unescape(old[3])
        elif fr and YT.search(fr[2]): vid, short, t = YT.search(fr[2])[1], '9/16' in fr[1].replace(' ', ''), html.unescape((re.search(r'title="([^"]*)"', fr[2]) or [0, ''])[1])
        else: return m.group(0)
        return f'<figure class="{" ".join(c + ([] if "video--dv" in c else ["video--dv"]))}"{attrs}>{video(vid, short, t)}{cap}</figure>'
    if 'src-card' in c and not cap.count('dv--yt'):                             # a picture that was only linked, because it is a video: the video itself
        a = re.search(r'<a class="src-card-link" href="([^"]+)"', inner); v = a and YT.search(html.unescape(a[1]))
        if v and v[1] in CAPTION: cap = cap.replace(*CAPTION[v[1]])
        if v: return f'<figure class="video video--dv"{attrs}>{video(v[1], "/shorts/" in a[1])}{cap}</figure>'
    return m.group(0)


BARE = re.compile(r'(?<=[\w.;!?%)…’”])\s*(?:\[\d{1,2}\])+(?!\()')


def bare(h):
    """the numbers in brackets that lead nowhere"""
    if marks_v170: h = marks_v170.brackets(h)
    h = re.sub(r'<section class="takeaways".*?</section>|<script type="application/ld\+json">.*?</script>', lambda m: BARE.sub('', m[0]), h, flags=re.S)
    return re.sub(r'<article class="nb-card.*?</article>', lambda m: re.sub(r'>[^<]+', lambda t: re.sub(r'\s*\[\d+(?:\s*[,\u2013-]\s*\d+)*\]', '', t[0]), m[0]), h, flags=re.S)


def devices(h):
    a = re.search(r'<div class="[^"]*\bprose\b[^"]*"', h) or re.search(r'<article class="nb-card', h)
    if not a: return h
    z = FIG.sub(figure, h[a.start():]); h = h[:a.start()] + z
    if ('class="dv dv--' in h) and '/assets/social-embeds.js' not in h: h = h.replace('</body>', '<script src="/assets/social-embeds.js" defer></script>\n</body>', 1)
    if YT.search(h[a.start():]) and '/assets/watch.js' not in h: h = h.replace('</body>', '<script src="/assets/watch.js?v=170" defer></script>\n</body>', 1)
    n = h.find('id="notes"'); n = n if n > -1 else len(h)
    if YT.search(h[n:]): h = h.replace('Each source opens in a new tab. Facts', 'Each source opens in a new tab; videos play here. Facts')
    return h


# Until 30 December 2026 the Creator could give two pictures the same file name, so the last one took the place of the others. These captions stand
# over a picture that is not theirs. The billboard was still there as a .jpg and has its own name now; the others can be added again in the Creator.
PICTURES = {
 'five-indian-ad-campaigns-that-kept-winning-in-2026': [('Official Band Baaja Bitiya film by Goel TMT.', '', '2'), ('Original HDFC ERGO Playable campaign case-study image.', '', '3'),
                                                        ('Original Pahado Wali and Baarish Wali Maggi OOH campaign creative.', '-2', '')],
 'openai-skydive-usage-limits-the-cost-of-idle-listening': [("OpenAI's instructions for muting Skydive, stopping a task and handling usage pauses.", '', '')],
}


def pictures(slug, h):
    for alt, to, credit in PICTURES.get(slug, ()):
        src = f'/assets/blog/{slug}-1.webp'
        m = next((x for x in re.finditer(r'\s*<figure class="infographic">\s*<img src="([^"]*)" alt="([^"]*)".*?</figure>', h, re.S) if x[1] == src and html.unescape(x[2]) == alt), None)
        if not m or h.count(f'src="{src}"') < 2: continue
        if to: h = h[:m.start()] + m[0].replace(src, f'/assets/blog/{slug}{to}.webp') + h[m.end():]
        else:
            h = h[:m.start()] + '\n' + h[m.end():]
            if credit: h = re.sub(r'\s*<li id="credit-' + credit + r'">.*?</li>', '', h, count=1, flags=re.S)
    return h


def run():
    for f in ('blog/posts.json', 'news/latest.json', 'llms.txt', 'llms-full.txt'):                      # lists for other tools and for our own pages
        p = os.path.join(ROOT, f)
        try: s = open(p, encoding='utf-8').read(); z = BARE.sub('', s); (json.loads(z) if f.endswith('.json') else None)
        except (OSError, ValueError): continue
        if z != s: open(p, 'w', encoding='utf-8').write(z); WRITTEN.append(f)
    n = [0, 0]
    for f in sorted(glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html')) + glob.glob(os.path.join(ROOT, 'news', '**', '*.html'), recursive=True)):
        h = open(f, encoding='utf-8').read()
        if '<sup class="fn">' not in h and CHAIN not in h and STAR not in h and '<figure class="' not in h and not YT.search(h) and not BARE.search(h): continue
        try:
            slug = os.path.basename(os.path.dirname(f)); a = bare(sources(pictures(slug, h)))
            if marks_v170 and 'class="fn fns"' in a: a = marks_v170.told(slug, marks_v170.lift(a))
            z = devices(a)
        except Exception as x: NOTES.append(f'{os.path.relpath(f, ROOT)} left as it is: {x}'); continue
        if z != h:
            open(f, 'w', encoding='utf-8').write(z); WRITTEN.append(os.path.relpath(f, ROOT)); n[0] += a != h; n[1] += z != a
    if any(n): NOTES.append(f'sources made quiet in {n[0]} pages, videos and posts put on a tablet in {n[1]}')
