"""v170 (2 Jan 2027): the asterisk behind a fact stands everywhere it belongs.

1. After the full stop or the comma, never before it, and high like any asterisk (assets/site.css).
2. Key takeaways open their sources, too. The Creator writes them that way now; TAKE below holds the numbers of the posts that were live
   before, which an earlier step had taken out with the brackets.
3. What only repeats the article (the opening paragraph, a key takeaway, a quick answer) gets a mark when every figure in it (an amount, a
   share, a large number, a full date) stands elsewhere in the same article with a source behind it. Then it is the same source. Nothing is
   guessed: no such figure, no mark. Our own sums, opinions and every other paragraph stay as they were written. Running it again changes nothing.
"""
import hashlib, html, re

# key takeaways of live posts: a fingerprint of the sentence and the sources it had when it was published
TAKE = {
 'apollo-tyres-runs-ai-in-its-plants-and-cricket-in-its-ads': {'d4fe9fd4d9': [1], '6cac273890': [6], '1b239a9702': [6], '2ecb471a1d': [6]},
 'asia-cup-2026-cricket-sponsorship-brands': {'b43d0664eb': [2], '66bda290ce': [1]},
 'desi-batman-viral-sujal-jaiswar-ai-content': {'aa2d8af585': [1, 2], 'a117b803c7': [4, 5], '531b366bfa': [1, 2, 6]},
 'five-indian-ad-campaigns-that-kept-winning-in-2026': {'61e0a950de': [1, 2, 3, 4, 5, 6, 7, 8, 9], '3f9f90ba13': [1, 2, 12, 13, 14, 15, 16, 17, 18, 19], '960cd6eab7': [2, 20, 21, 23], 'f9e321b54d': [22]},
 'instagram-for-tv-india-reels-living-room-brands': {'8e58343d65': [1], '5fc2d5312b': [1], '4d867f7267': [1, 2]},
 'one-indian-brand-two-ai-search-scores-and-a-44-point-gap': {'dbfd18c592': [1], '0658c53e93': [1, 2], 'c00df04b81': [5], '56465510a1': [2, 3]},
 'openai-skydive-usage-limits-the-cost-of-idle-listening': {'836f880e47': [1], '68ccb8d478': [2], '8246b360d7': [1], 'e0726c922c': [1, 3]},
 'panchayat-makes-fans-work-for-its-release-date-a-d2c-brand': {'5ef050a484': [1, 3, 5], '3bfe86dbbc': [4], 'ed120c8d03': [1, 2], 'dbd9a27764': [1, 2]},
 'searching-for-nano-banana-3-several-top-results-arent': {'f40e98dda4': [1], 'faaf7dd0ef': [2], '483d81b2f6': [4], 'af606c67ef': [6, 7]},
 'spotifys-advertiser-wrapped-is-a-planning-tool-not-proof-of': {'bac5f3493b': [1], 'c89b351ca1': [2, 3], '21b18aa40b': [4, 5, 6]},
 'the-office-secret-santa-problem-starts-with-a-name': {'f383239bc2': [1, 2], 'c21cf5b791': [6], '86430d7cdd': [3, 4], 'a569da2717': [6, 7]},
 'ultraviolette-sells-ev-design-its-779-crore-plant-now-has-to': {'50f02d4a36': [1], 'ed1d19404e': [1], '3c953bab9c': [3], '3cccb78c93': [4]},
 'whatsapp-scheduled-messages-feature-latest-updates': {'4817679d43': [1], '63c6cae551': [1, 2], '784482c402': [1]},
 'youtubes-new-india-creator-shows-four-asks-of-brands': {'15410cb995': [1], '5b62e6bcea': [1], '0d0e02a614': [3], '73b7ac8786': [4]},
}

SUP = r'<sup class="fn fns">(?:(?!</sup>).)*</sup>'
NUM = re.compile(r'data-n="([\d ]+)"')
MON = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'
TOK = re.compile(r'\b\d{1,2} ' + MON + r'(?: \d{4})?|(?:[₹$€£]\s?)?\d[\d,]*(?:\.\d+)?(?:\s?%|\s(?:per cent|crore|lakh|million|billion|thousand)\b|(?:K|M|B|x)\b)?')
OWN = re.compile(r'\b(?:our (?:arithmetic|sum|sums|count|maths|estimate|reckoning|view|read)|we (?:counted|worked out|estimate|tested|tracked|think|noticed)|by our|NMX Labs|should|would|could|sounds?|works|lessons?|because|probably|may have been)\b', re.I)


def plain(t): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t or ''))).strip()
def key(t): return hashlib.sha1(re.sub(r'[\W_]+', '', plain(t)).lower().encode()).hexdigest()[:10]


def star(ns):
    ns = list(dict.fromkeys(str(n) for n in ns))
    return f'<sup class="fn fns"><a href="#note-{ns[0]}" data-n="{" ".join(ns)}" aria-label="{"Source" if len(ns) == 1 else str(len(ns)) + " sources"}"></a></sup>'


def lift(h):
    """Asia*. It  ->  Asia.* It"""
    h = re.sub(r'\s*(' + SUP + r')([”’"\')]*[.,;:!?…]+[”’"\')]*)', r'\2\1', h, flags=re.S)
    return re.sub(r'(?<=[^\s>])\s+(?=' + SUP + ')', '', h, flags=re.S)


def figures(t):
    out = []
    for m in TOK.finditer(plain(t)):
        x = re.sub(r'\s+', ' ', m[0]).replace('per cent', '%').replace(' %', '%').strip().rstrip(','); d = re.sub(r'\D', '', x.split('.')[0])
        if re.search(MON, x) or re.search(r'[₹$€£%.]|crore|lakh|million|billion|thousand|[KMBx]$', x) or (len(d) >= 3 and not re.fullmatch(r'(?:19|20)\d\d', d)): out.append(x.lower().replace(' ', ''))
    return list(dict.fromkeys(out))


def known(body):
    """figure -> the sources that stand behind it somewhere in this article"""
    K = {}
    for p in re.findall(r'<(?:p|li|td)\b[^>]*>(.*?)</(?:p|li|td)>', body, re.S):
        last = 0
        for m in re.finditer(SUP, p, re.S):
            n = NUM.search(m[0]); part = p[last:m.start()]; last = m.end(); S = re.split(r'(?<=[.!?])\s+(?=[A-Z“‘₹])', plain(part))[-3:]
            if n:
                for f in figures(' '.join(S)): K.setdefault(f, []).append([int(x) for x in n[1].split()])
    return K


def behind(t, K):
    F = figures(t)
    if not F or any(f not in K for f in F) or OWN.search(plain(t)) or len(F) < len(re.split(r'(?<=[.!?])\s+(?=[A-Z“‘₹])', plain(t))) - 1: return []
    sets = [set(x for s in K[f] for x in s) for f in F]; both = set.intersection(*sets)
    if both:                                                                 # one source for all of it: the one that stands behind them most often
        c = {n: sum(s.count(n) for f in F for s in K[f]) for n in both}; return [sorted(both, key=lambda n: (-c[n], n))[0]]
    need, got = list(range(len(F))), []
    while need and len(got) < 3:
        c = {n: sum(n in sets[i] for i in need) for n in set.union(*[sets[i] for i in need])}; n = sorted(c, key=lambda n: (-c[n], n))[0]; got.append(n); need = [i for i in need if n not in sets[i]]
    return sorted(got) if not need else []


def put(inner, ns):
    """after the sentence that holds the last figure"""
    t = inner.rstrip(); F = figures(t); last = max((t.rfind(m[0]) for m in re.finditer(r'\d[\d,.]*', t)), default=-1)
    m = re.compile(r'[.!?][”’"\')]*(?:</(?:a|b|strong|em|i|mark|span)>)*(?=\s|$)').search(t, last) if last > -1 and F else None
    return t[:m.end()] + star(ns) + t[m.end():] if m else t + star(ns)


def brackets(h):
    """[1][2] in a key takeaway, as older drafts wrote it"""
    have = set(re.findall(r'<li id="note-(\d+)"', h))

    def item(m):
        ns = [n for n in re.findall(r'\[(\d{1,2})\]', m[2]) if n in have]; t = re.sub(r'\s*(?:\[\d{1,2}\])+(?!\()', '', m[2]).rstrip(); return m[1] + t + (star(ns) if ns else '') + m[3]
    return re.sub(r'<section class="takeaways".*?</section>', lambda s: re.sub(r'(<li>)(.*?)(</li>)', item, s[0], flags=re.S), h, count=1, flags=re.S)


def told(slug, h):
    i = h.find('class="prose'); z = min([x for x in (h.find('<h2 id="notes"'), h.find('class="notes-h"')) if x > i] or [-1])
    if i < 0 or z < 0 or '<li id="note-' not in h: return h
    have = {int(n) for n in re.findall(r'<li id="note-(\d+)"', h)}; take = TAKE.get(slug, {}); K = known(h[i:z])

    def item(m):
        if 'class="fn' in m[2]: return m[0]
        ns = [n for n in take.get(key(m[2]), []) if n in have]
        if ns: return m[1] + m[2].rstrip() + star(ns) + m[3]
        ns = [n for n in behind(m[2], K) if n in have]; return m[1] + put(m[2], ns) + m[3] if ns else m[0]
    h = re.sub(r'<section class="takeaways".*?</section>', lambda s: re.sub(r'(<li>)(.*?)(</li>)', item, s[0], flags=re.S), h, count=1, flags=re.S)
    i = h.find('class="prose'); z = min([x for x in (h.find('<h2 id="notes"'), h.find('class="notes-h"')) if x > i])

    def para(m):
        if 'class="fn' in m[2] or len(plain(m[2])) < 40: return m[0]
        ns = [n for n in behind(m[2], K) if n in have]; return m[1] + put(m[2], ns) + m[3] if ns else m[0]
    part = h[i:z]; P = re.compile(r'(<p>)((?:(?!</p>).)*)(</p>)', re.S); first = P.search(part); q = part.find('<h2 id="faq"')
    if q > -1: part = part[:q] + P.sub(para, part[q:])
    if first and (q < 0 or first.start() < q) and '<h2' not in part[:first.start()]: part = P.sub(para, part, count=1)
    return h[:i] + part + h[z:]
