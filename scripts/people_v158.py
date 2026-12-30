"""v158 (30 Dec 2026): “Who's in this story” in posts that are already live.
The box listed everything a post named, campaigns, award shows and trade titles included, each with one or two buttons called “Website”.
Here every live post gets the same rule the Creator now follows: four at most, only people and the brands the story is really about, one small
row each, one address for each platform. Whoever leaves the box keeps the link in the text, and moves from "about" to "mentions" in the data
Google reads. It works on the finished pages, changes nothing in the text, and running it again changes nothing.
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []
SEC = re.compile(r'<section class="sx-people"[^>]*>.*?</section>', re.S)
PER = re.compile(r'<div class="sx-person" data-type="(\w+)">(.*?)</div>', re.S)
LINK = re.compile(r'<a\b[^>]*\bhref="([^"]+)"[^>]*>(.*?)</a>', re.S)
LD = re.compile(r'(<script type="application/ld\+json">\s*)(\{.*?\})(\s*</script>)', re.S)
THING = re.compile(r"\b(awards?|honou?rs|prize|festival|lions|one asia|the one show|spikes asia|effies?|abbys?|abby one|d&ad|clios?|pencils?|summit|conference|expo|report|index|survey|study|census|campaign india|adweek|ad age|afaqs|exchange4media|brand equity|financial express|economic times|times of india|the hindu|mint|moneycontrol|the drum|storyboard18|social samosa|medianews4u|best media info|bestmediainfo|reuters|pti)\b", re.I)
ROLE = re.compile(r"^(?:(?:an?|the)\s+)?(?:[\w’'&.-]+\s+){0,5}?(?:campaigns?|adverts?|ads?|ad films?|films?|commercials?|awards?|award shows?|competition|jury|festival|summit|conference|report|survey|ranking|magazine|publication|publisher|newspaper|journal|news (?:site|outlet|portal|website)|trade (?:title|press|publication|magazine)|spot|jingle|series|song)\b", re.I)
HUMAN = re.compile(r"\b(founder|co-founder|director|ceo|cmo|cto|chief|head|editor|writer|actor|actress|creator|cricketer|designer|manager|president|singer|artist|host|author|comedian|film-?maker|chair\w*|partner|lead|strategist|copywriter|photographer|professor|influencer|player|captain|minister)\b", re.I)
FIRM = re.compile(r"\b(agency|company|brand|maker|studio|platform|bank|retailer|start-?up|app)\b", re.I)
KINDS = [(r'(^|\.)instagram\.com$', 'Instagram'), (r'(^|\.)(x|twitter)\.com$', 'X'), (r'(^|\.)linkedin\.com$', 'LinkedIn'), (r'(^|\.)(youtube\.com|youtu\.be)$', 'YouTube'), (r'threads\.(net|com)$', 'Threads'),
         (r'facebook\.com$', 'Facebook'), (r'tiktok\.com$', 'TikTok'), (r'wikipedia\.org$', 'Wikipedia'), (r'imdb\.com$', 'IMDb')]
ORDER = ['Website', 'Instagram', 'YouTube', 'X', 'LinkedIn']


def text(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()


def kind(u):
    h = re.sub(r'^(www|m|in|mobile)\.', '', (re.match(r'https?://([^/?#:]+)', u or '', re.I) or [0, ''])[1].lower())
    for rx, n in KINDS:
        if re.search(rx, h): return n
    return 'Website'


def path(u): return len(re.sub(r'^https?://[^/]+', '', u).split('?')[0].rstrip('/'))


def one_each(links):
    by, out = {}, []
    for u in links:
        k = kind(u)
        if k not in by: by[k] = u; out.append(k)
        elif k == 'Website' and path(u) < path(by[k]): by[k] = u
    out.sort(key=lambda k: ORDER.index(k) if k in ORDER else 9)
    return [by[k] for k in out]


def is_thing(x):
    if HUMAN.search(x['desc']) and x['type'] != 'Organization': return False
    return bool(THING.search(x['name']) or ROLE.search(x['desc']) and not HUMAN.search(x['desc']) and not FIRM.search(x['desc']))


def times(t, n):
    n = re.sub(r'\s+', ' ', n).strip().lower()
    return len(re.findall(r'(?<![a-z0-9])' + re.escape(n) + r'(?![a-z0-9])', t)) if len(n) > 1 else 0


def box(P, top, body):
    few, W = len(P) < 3, []
    for i, x in enumerate(P):
        a, n, so, man = times(top, x['name']), times(body, x['name']), any(kind(u) != 'Website' for u in x['links']), x['type'] != 'Organization'
        if not is_thing(x) and (a or ((man or few) and n > 0) or (so and n > 1)): W.append((-((6 if a else 0) + min(n, 6) + (2 if man else 0) + (2 if so else 0)), i, x))
    return [w[2] for w in sorted(W, key=lambda w: w[:2])[:4]]


def esc(t): return html.escape(str(t), quote=True).replace('&#x27;', "'")


def draw(L):
    if not L: return ''
    out = ['<section class="sx-people" aria-label="Who’s in this story">', '<p class="sx-people-h">Who’s in this story</p>']
    for x in L:
        row = f'<div class="sx-person" data-type="{x["type"]}"><p class="sx-pn">{esc(x["name"])}</p>' + (f'<p class="sx-pd">{esc(x["desc"])}</p>' if x['desc'] else '')
        A = []
        for u in one_each(x['links'])[:4]:
            k = kind(u); t = esc(x['name'] + ('’s website' if k == 'Website' else ' on ' + k)); A.append(f'<a href="{html.escape(u, quote=True)}" target="_blank" rel="noopener" aria-label="{t}" title="{t}">{x["svg"].get(u, "")}</a>')
        out.append(row + (f'<p class="sx-pl">{"".join(A)}</p>' if A else '') + '</div>')
    return '\n'.join(out) + '\n</section>'


def ld(x):
    o = {'@type': 'Thing' if is_thing(x) else x['type'], 'name': x['name']}
    if x['desc']: o['description'] = x['desc']
    if x['links']: o['sameAs'] = one_each(x['links'])
    return o


def fix(h):
    m = SEC.search(h)
    if not m: return h, ''
    P = []
    for t, inner in PER.findall(m.group(0)):
        L = LINK.findall(inner); g = lambda c: text((re.search(r'<p class="' + c + r'">(.*?)</p>', inner, re.S) or [0, ''])[1])
        P.append({'type': 'Organization' if t == 'Organization' else 'Person', 'name': g('sx-pn'), 'desc': g('sx-pd'), 'links': [html.unescape(u) for u, _ in L], 'svg': {html.unescape(u): (re.search(r'<svg.*?</svg>', s, re.S) or [''])[0] for u, s in L}})
    P = [x for x in P if x['name']]
    if not P: return h, ''
    pr = re.search(r'<div class="[^"]*\bprose\b[^"]*"', h); head = ' '.join(x for t in ('<h1[^>]*>(.*?)</h1>', '<p class="dek"[^>]*>(.*?)</p>') for x in re.findall(t, h[:pr.start() if pr else m.start()], re.S)[:1])
    top = ' ' + text((re.search(r'<title>(.*?)</title>', h, re.S) or [0, ''])[1] + ' ' + head).lower() + ' '; body = ' ' + text((h[pr.start():m.start()] if pr and pr.start() < m.start() else h[:m.start()])).lower() + ' '
    done = 'aria-label="' in ''.join(re.findall(r'<p class="sx-pl">.*?</p>', m.group(0), re.S))
    if done and len(P) <= 4: return h, ''                                       # made by the Creator from v158 on, or by this step: his choice stands
    B = box(P, top, body); rest = [x for x in P if x not in B]; new = draw(B); s, e = m.start(), m.end()
    if not new:
        while h[s - 1] == '\n' and h[s - 2] == '\n': s -= 1
    h = h[:s] + new + h[e:]
    def data(j):
        try: o = json.loads(j.group(2))
        except ValueError: return j.group(0)
        if not isinstance(o, dict) or 'headline' not in o or 'about' not in o: return j.group(0)
        ab = o['about'] if isinstance(o['about'], list) else [o['about']]
        if not all(isinstance(x, dict) and x.get('name') in [p['name'] for p in P] for x in ab): return j.group(0)
        q = [ld(x) for x in B]; r = [ld(x) for x in rest]; z = {}
        for k, v in o.items():
            if k == 'about':
                if q: z['about'] = q[0] if len(q) == 1 else q
                if r and 'mentions' not in o: z['mentions'] = r[0] if len(r) == 1 else r
            else: z[k] = v
        return j.group(1) + json.dumps(z, ensure_ascii=False, indent=1) + j.group(3)
    return LD.sub(data, h), f'{len(B)} of {len(P)} stay in the box'


def run():
    n = 0
    for f in sorted(glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html'))):
        h = open(f, encoding='utf-8').read()
        if 'class="sx-people"' not in h: continue
        try: z, note = fix(h)
        except Exception as e: NOTES.append(f'{os.path.relpath(f, ROOT)} left as it is: {e}'); continue
        if z != h:
            open(f, 'w', encoding='utf-8').write(z); WRITTEN.append(os.path.relpath(f, ROOT)); n += 1; NOTES.append(f'{os.path.basename(os.path.dirname(f))}: {note}')
    if n: NOTES.append(f'“Who’s in this story” made small in {n} post{"" if n == 1 else "s"}')
