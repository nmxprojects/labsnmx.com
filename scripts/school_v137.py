#!/usr/bin/env python3
"""v137, redrawn in v138 (26 Dec 2026): the seven paths in Learn, with six lessons each, shown like the shelves of a shop.

content/school/<path>.json   one file per path: title, colour, and its lessons with text, practice piece, quiz, sources and the
                             60-second version. Edit those, never the pages in learn/. A lesson with a date in the future waits for it.
content/school/videos.json   optional: {"lesson-slug": "YouTube id"}. The video then stands above the 60-second version.
assets/learn/obj/            our own objects, one picture each: the object on the left, its shadow on the right, plus obj.json with the sizes.

The lessons open with the Workshop pass (name, email, phone; assets/learn-pass.js). Without it a page shows what the lesson is about, its short
answer and the start of its practice piece (scripts/peeks_v145.py); everything inside .sl-in opens with the pass. The text is in the page, so search engines can read it, and the structured data
says plainly which part needs a sign-up. OPEN lists the lessons anybody can try without a pass.

lessons()/paths()  build learn/<slug>/index.html and learn/<path>/index.html
hub()              the part of /learn/ between the 3D studio and the premium courses; hub_end() what stands at the foot of it
index()            learn/lessons.json, a list for machines: what each lesson teaches, for whom, how long, with which tools
urls(), llms()     for the sitemap and for llms.txt and llms-full.txt
pictures()         one picture per lesson and path for sharing, drawn once (needs Pillow; without it the studio picture is used)"""
import os, json, html, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE, VER = 'https://labsnmx.com', '150'
esc = lambda s: html.escape(str(s), quote=True)
nb = lambda t: re.sub(r'(\w+-\w+)', r'<span style="white-space:nowrap">\1</span>', esc(t))   # a hyphenated word stays on one line
LV = {1: 'Beginner', 2: 'Intermediate', 3: 'Advanced'}
TICK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
ARR = '<svg class="ar" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
KEYI = '<svg class="ky" viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="5" width="19" height="14" rx="2.6"/><path d="M6.5 9.4h4.2M6.5 15h7"/></svg>'
OPEN = set()                                                               # v143: every lesson needs the studio pass. A slug in here opens one completely
# the object that stands for each lesson
ITEM = {'write-a-good-prompt': 'bubble', 'show-ai-an-example': 'cards', 'check-what-ai-tells-you': 'lens2', 'claude-or-chatgpt': 'bubble2', 'make-a-web-page-with-ai': 'phone2', 'give-ai-standing-instructions': 'key',
        'find-the-light': 'lamp', 'crop-a-photo': 'ruler', 'headline-people-can-read': 'pencil', 'colour-contrast': 'swatch', 'fix-a-poster': 'eraser2', 'fix-photo-colour': 'camera2',
        'photoshop-layer-mask': 'layers', 'remove-object-photoshop': 'eraser', 'photoshop-generative-fill': 'spark', 'edit-without-destroying': 'layers2', 'illustrator-pen-tool': 'handle', 'one-picture-every-format': 'phones2',
        'cut-pauses-in-premiere': 'clapper', 'captions-people-can-read': 'bubble3', 'j-cut-and-l-cut': 'timeline', 'mix-voice-and-music': 'mic2', 'easing-in-after-effects': 'handle2', 'wide-video-to-vertical': 'phones',
        'camera-moves-for-ai-video': 'camera', 'first-heygen-avatar-video': 'clapper2', 'spot-ai-mistakes': 'lens', 'light-prompts-for-ai': 'lamp2', 'same-character-every-shot': 'cards2', 'translate-a-video-heygen': 'reel2',
        'first-line-that-stops-people': 'pencil2', 'sixty-second-script': 'book', 'one-idea-many-posts': 'spark2', 'carousel-people-swipe': 'phone', 'b-roll-that-means-something': 'reel', 'read-a-retention-graph': 'ruler2',
        'which-ai-tool-for-what': 'snap', 'adobe-in-claude-and-chatgpt': 'brush', 'connect-higgsfield-heygen-claude': 'remote', 'product-photo-to-video-ad': 'snap2', 'presenter-video-with-b-roll': 'mic', 'one-video-everywhere': 'cable'}
SET = {'start-with-ai': ('Claude and ChatGPT', '#d9deec'), 'design-basics': ('Design by hand', '#f0e3c4'), 'photoshop-and-illustrator': ('Photoshop and Illustrator', '#f1dde1'), 'premiere-and-after-effects': ('Premiere and After Effects', '#dbe4d6'),
       'higgsfield-and-heygen': ('Higgsfield and HeyGen', '#f3ded3'), 'content-creation': ('Content without AI', '#ece4d4'), 'mix-and-match': ('Mix and match', '#d8dcea')}
FIRST = ['find-the-light', 'write-a-good-prompt', 'first-line-that-stops-people', 'photoshop-layer-mask', 'cut-pauses-in-premiere', 'camera-moves-for-ai-video', 'captions-people-can-read', 'which-ai-tool-for-what']   # the shelf "Start here"

def data(today=None):
    d, out = os.path.join(ROOT, 'content', 'school'), []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.endswith('.json') or f == 'videos.json': continue
        try: t = json.load(open(os.path.join(d, f), encoding='utf-8'))
        except Exception as e: print(f'content/school/{f}: not valid JSON ({e}); skipped'); continue
        t['lessons'] = [l for l in t.get('lessons', []) if not today or l.get('date', '') <= today]
        if t['lessons']: out.append(t)
    return sorted(out, key=lambda t: t.get('order', 99))
def videos():
    p = os.path.join(ROOT, 'content', 'school', 'videos.json')
    try: return {k: v for k, v in json.load(open(p, encoding='utf-8')).items() if re.fullmatch(r'[\w-]{11}', str(v))} if os.path.exists(p) else {}
    except Exception as e: print(f'content/school/videos.json: {e}; skipped'); return {}
def link(s):   # an address to copy inside a step: one tap selects it
    return re.sub(r'(https://[^\s<“”]+?)(?=[.,;:]?(?:\s|$))', r'<code class="sl-code">\1</code>', esc(s))
def clip(s, n=156):
    if len(s) <= n: return s
    c = s[:n]; k = max(c.rfind('. '), c.rfind('? '))
    return c[:k + 1] if k > 70 else c[:c.rfind(' ')].rstrip(',;:') + '…'
def share(kind, slug): p = f'assets/learn/card/{slug}.jpg'; return f'{SITE}/{p}' if os.path.exists(os.path.join(ROOT, p)) else f'{SITE}/assets/studio/still-home.jpg'
ORG = {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': f'{SITE}/favicon-512.png'}}
crumbs = lambda *L: {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(L)]}

# ------------------------------------------------------------------ the objects
def _obj():
    try: return json.load(open(os.path.join(ROOT, 'assets', 'learn', 'obj', 'obj.json'), encoding='utf-8'))
    except Exception: return {}
OBJ = _obj()
def ob(n, style='', cls='', eager=False, tile=False):
    """one object: its shadow and itself, two layers of the same picture. Sizes are in units (--u); it stands on its own middle in a tile, on its foot in a scene."""
    m = OBJ.get(n)
    if not m: return ''
    ax, ay = (m['cx'], m['cy']) if tile else (m['ax'], m['ay']); k = min(1.5, 1.62 / max(m['ow'], m['oh'] * 1.1)) if tile else 1
    src = f'/assets/learn/obj/{n}.webp?v={VER}'; at = f'width="{m["pw"]}" height="{m["ph"]}" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async"'
    return f'<span class="ob{" " + cls if cls else ""}" style="--w:{m["w"]};--h:{m["h"]};--ax:{ax};--ay:{ay}{f";--k:{k:.2f}" if tile else ""}{";" + style if style else ""}"><img class="s" src="{src}" alt="" {at}><img class="o" src="{src}" alt="" {at}></span>'
# six places on the table, along the two directions of the grid: right, down, and where each one comes from
_A, _B = (.804, .456), (.595, -.616)
SPOT = [(-1, -.5), (0, -.5), (1, -.5), (-1, .5), (0, .5), (1, .5)]
def scene(t, eager=False, step=1.78):
    out = ''
    for i, l in enumerate(t['lessons'][:6]):
        a, b = SPOT[i]; x, y = step * (a * _A[0] + b * _B[0] * 1.06), step * (a * _A[1] + b * _B[1] * 1.06)
        m = OBJ.get(ITEM.get(l['slug'])); up = m['ay'] - m['cy'] + m['oh'] / 2 if m else 0; y += max(0, up - .62) if a == -1 and b > 0 else 0             # a tall one at the back stands a little further in, so its head stays in the picture
        f = [(-1.5, 0), (0, -1.5), (1.5, 0), (-1.5, 0), (0, 1.5), (1.5, 0)][i]; fx, fy = f[0] * _A[0] + f[1] * _B[0], f[0] * _A[1] + f[1] * _B[1]
        out += ob(ITEM.get(l['slug'], 'cards'), f'--x:{x:.3f};--y:{y:.3f};--fx:{fx:.2f};--fy:{fy:.2f};--d:{[1, 0, 2, 3, 1, 4][i]}', eager=eager)
    return f'<div class="scn" aria-hidden="true">{out}</div>'
def about(l): return f'{LV[l["level"]]}, {l["min"]} min'
def card(l, t, cls='', n=0, h='h3'):
    tools = '|'.join(l['tools']); first = f' data-first="{FIRST.index(l["slug"])}"' if l['slug'] in FIRST else ''
    return (f'<li{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} data-done="{l["slug"]}" data-lv="{l["level"]}" data-ai="{int(l["ai"])}" data-tools="{esc(tools)}"{first}><a href="/learn/{l["slug"]}/"><span class="tile">{ob(ITEM.get(l["slug"], "cards"), tile=True)}<i class="dn" aria-hidden="true">{TICK}</i></span>'
            f'<{h}>{f"{n}. " if n else ""}{esc(l["short"])}</{h}><small>{about(l)}</small></a></li>')

# ------------------------------------------------------------------ hearts, sharing, comments, the pass
HEART = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.6s-7.6-4.6-9.4-9.3C1.4 8.1 3.4 4.6 6.9 4.6c2.1 0 3.6 1.2 5.1 3 1.5-1.8 3-3 5.1-3 3.5 0 5.5 3.5 4.3 6.7-1.8 4.7-9.4 9.3-9.4 9.3z"/></svg>'
TALK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5.5h14A1.5 1.5 0 0 1 20.5 7v8.5A1.5 1.5 0 0 1 19 17h-7l-4.5 3.5V17H5a1.5 1.5 0 0 1-1.5-1.5V7A1.5 1.5 0 0 1 5 5.5z"/></svg>'
SEND = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V4M8 7.5L12 3.5l4 4M5.5 12.5v5A2.5 2.5 0 0 0 8 20h8a2.5 2.5 0 0 0 2.5-2.5v-5"/></svg>'
def social(what, comments=True, heart=True):
    """the row with the heart, the comments and Share. The heart is the same one as at the end of the lesson (assets/likes.js keeps the count)."""
    return (f'<div class="soc" data-social aria-label="Like, comment or share {what}" role="group">' + (f'<button type="button" data-heart aria-pressed="false">{HEART}<span>Like</span><b class="num"></b></button>' if heart else '')
            + (f'<a href="#comments">{TALK}<span>Comment</span><b class="num" data-c-n></b></a>' if comments else '') + f'<button type="button" data-share aria-expanded="false">{SEND}<span>Share</span></button><div class="soc-m" data-share-menu hidden></div></div>')
def comments(slug, intro, title='Comments'):
    p = os.path.join(ROOT, 'scripts', 'comments-snippet.html')
    if not os.path.exists(p): return ''
    s = open(p, encoding='utf-8').read().replace('{slug}', slug)
    s = re.sub(r'(<p class="c-intro">).*?(</p>)', lambda m: m.group(1) + intro + m.group(2), s, count=1, flags=re.S)
    return s.replace('>Comments</h2>', f'>{title}</h2>', 1)
def pass_card(): return f'<div class="pc3" aria-hidden="true">{ob("passcard")}<b data-pc-name></b></div>'
def gate(ts, where, h, p, first='What’s your email address?'):
    import studio_v135 as st; return st.studio_gate(where, h, p, first)         # v144: the whole screen
import studio_v135 as _st
GATE_JS = _st.ROOM + _st.PEEK + _st.SEEN
CSS = f'<link rel="stylesheet" href="/assets/studio.css?v={VER}">\n<link rel="stylesheet" href="/assets/labs.css?v={VER}">\n<link rel="stylesheet" href="/assets/learn-shop.css?v={VER}">\n' + GATE_JS
JS = f'<script type="module" src="/assets/labs.js?v={VER}"></script>\n<script defer src="/assets/paths.js?v={VER}"></script>\n<script defer src="/assets/learn-shop.js?v={VER}"></script>\n'
PASS = f'<script defer src="/assets/pass-room.js?v=168"></script>\n<script defer src="/assets/learn-pass.js?v=168"></script>\n<script defer src="/assets/google-ask.js?v=169"></script>\n'
AI = 'AI tools help us with research and first drafts. We check the facts against their sources before anything goes live.'
def small(ps, tag='div'): return ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in ps)

def lab(l, t, h='h2', go='#now', go_t='Do it for real'):
    cfg = json.dumps(l['lab']['cfg'], ensure_ascii=False).replace('</', '<\\/')
    return f'''<section class="lab" data-lab="{l['lab']['type']}" data-slug="{l['slug']}" style="--ac:{t['wall']}" aria-label="Practice: {esc(l['short'])}">
<div class="lab-top"><{h} class="lab-goal">{nb(l['goal'])}</{h}><button type="button" data-reset>Start over</button></div>
<div class="lab-stage" data-stage><noscript><p class="wait">The practice piece needs JavaScript. The steps below work without it.</p></noscript></div>
<p class="lab-say" role="status" aria-live="polite"></p>
<div class="lab-win" hidden>{TICK}<p class="lab-win-t">{esc(l['win'])}</p><a class="btn" href="{go}">{go_t}</a></div>
<script type="application/json">{cfg}</script>
</section>
'''
def rows(t, here=''):
    return '<ol class="pl6">' + ''.join(f'<li data-done="{l["slug"]}"><a href="/learn/{l["slug"]}/"{" aria-current=page" if l["slug"] == here else ""}><i class="tk6" aria-hidden="true"></i><span>{esc(l["short"])}</span></a></li>' for l in t['lessons']) + '</ol>'

def lesson(BL, t, i, ts, vids):
    l = t['lessons'][i]; L = t['lessons']; url = f"/learn/{l['slug']}/"; k = ts.index(t); free = l['slug'] in OPEN; total = sum(len(x['lessons']) for x in ts)
    prev = L[i - 1] if i else None; nxt = L[i + 1] if i + 1 < len(L) else None; after = ts[(k + 1) % len(ts)]
    at, beats = 0, ''
    for s, say, show in l['sixty']:
        beats += f'<li data-d="{s}"><button type="button"><span class="s6-t">0:{at:02d}</span><b>{esc(say)}</b><small>On screen: {esc(show[0].lower() + show[1:] if show[:2] not in ("AI", "F9") and not show.startswith("“") else show)}</small></button></li>'; at += s
    v = vids.get(l['slug']); vid = f'<iframe class="s6-v" src="https://www.youtube-nocookie.com/embed/{v}" title="{esc(l["short"])}, the 60-second video" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen"></iframe>' if v else ''
    see = '<ul class="sl-see">' + ''.join(f'<li><a href="{u}">{esc(n)}</a>{", a premium course" if pre else ""}</li>' for n, u, pre in l.get('see', [])) + '</ul>\n' if l.get('see') else ''
    src = f'<section class="sl-src"><h2>Sources</h2><ul>{"".join(f"<li><a href={chr(34)}{esc(u)}{chr(34)} rel=noopener target=_blank>{esc(n)}</a></li>" for n, u in l["src"])}</ul></section>' if l.get('src') else ''
    navl = '<nav class="lesson-nav" aria-label="Lessons">' + (f'<a class="prev" href="/learn/{prev["slug"]}/"><small>Before this</small><b>{esc(prev["short"])}</b></a>' if prev else '<span></span>') + \
        (f'<a class="next" href="/learn/{nxt["slug"]}/"><small>Next lesson</small><b>{esc(nxt["short"])}</b></a>' if nxt else f'<a class="next" href="/learn/{after["slug"]}/"><small>Next path</small><b>{esc(after["title"])}</b></a>') + '</nav>'
    rest = [x for x in L if x is not l]
    g = gate(ts, 'lesson', 'That was one of ' + str(total) if free else 'Open this lesson', f'Your Workshop pass opens the other {total - 1} lessons.' if free else f'Your Workshop pass opens this one, the other {total - 1} lessons and every shop on Mill Street.')
    try: import peeks_v145 as pk; peek = '' if free else pk.one(l, t, total)
    except Exception as e: peek = ''; print('preview skipped for ' + l['slug'] + ': ' + str(e))
    body = f'''<main class="shp wrap sl" style="--wall:{t['wall']};--g:{SET.get(t['slug'], ('', '#e9e7e3'))[1]}">
<article id="article" data-lesson="{l['slug']}">
<header class="pd"><div class="pd-v" data-glide>{ob(ITEM.get(l['slug'], 'cards'), eager=True, tile=True)}</div>
<div class="pd-t"><p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / <a href="/learn/{t['slug']}/">{esc(SET.get(t['slug'], (t['title'],))[0])}</a></p>
<h1>{nb(l['title'])}</h1>
<p class="dek">{esc(l['dek'])}</p>
<dl class="pd-f"><div><dt>Level</dt><dd>{LV[l['level']]}</dd></div><div><dt>Time</dt><dd>{l['min']} minutes</dd></div><div><dt>Tools</dt><dd>{esc(', '.join(l['tools'])) if l['tools'] else 'None'}</dd></div><div><dt>AI</dt><dd>{'Yes' if l['ai'] else 'Not needed'}</dd></div></dl>
<p class="pd-b"><a class="bx" href="#{'practice' if free else 'open'}" data-begin data-open-text="Start the lesson">{'Start the lesson' if free else 'Open this lesson'}</a></p>
{social('this lesson')}</div></header>
<section class="pd-a"><h2 id="short">In short</h2><p class="sl-ans">{esc(l['ans'])}</p></section>
{'' if free else peek + g}<div class="{'sl-all' if free else 'sl-in'}" id="practice"><p class="hi" data-hi hidden tabindex="-1"></p>
{lab(l, t)}<div class="sl-grid"><div class="sl-main"><div class="prose sl-prose">
<h2 id="now">{esc(l['do'])}</h2>
<ol class="sl-steps">{''.join(f'<li>{link(s)}</li>' for s in l['steps'])}</ol>
<p class="sl-free"><b>Without a paid plan:</b> {esc(l['free'])}</p>
<h2>If it goes wrong</h2>
<dl class="sl-fix">{''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a, b in l['fix'])}</dl>
<h2>Take it further</h2>
<p>{esc(l['more'])}</p>
{see}<section class="s6" data-sixty aria-labelledby="h-60"><h2 id="h-60">The same lesson in 60 seconds</h2>
{vid}<p>Press play and read along. It’s also a script: film it with your own example.</p>
<div class="s6-bar"><button type="button" data-go>Play</button><span aria-hidden="true"><i></i></span></div>
<ol>{beats}</ol></section>
<section class="qcheck" aria-labelledby="h-q"><h2 id="h-q">Two quick questions</h2><div data-quiz><noscript>The quiz needs JavaScript.</noscript></div>
<script type="application/json" id="lessonQuiz">{json.dumps(l['quiz'], ensure_ascii=False).replace('</', '<' + chr(92) + '/')}</script></section>
{src}
<p class="notes-meta">Written by NMX Labs, <time datetime="{l['date']}">{BL.human(l['date'])}</time>. {AI} Programs change, so a menu may have moved since. Spotted an error? Email <a href="mailto:nmxprojects@gmail.com">nmxprojects@gmail.com</a>.</p>
</div></div>
<aside class="sl-side"><h2><a href="/learn/{t['slug']}/">{esc(t['title'])}</a></h2>{rows(t, l['slug'])}</aside></div>
{navl}
</div>
{g if free else ''}</article>
{comments('learn-' + l['slug'], 'Stuck on a step, or did it work? Tell us. We read every comment and publish it after a quick check for spam.')}
<section class="shx" aria-labelledby="h-rest"><h2 id="h-rest">More from this path</h2><ol class="shg shg--5">{''.join(card(x, t) for x in rest)}</ol></section>
</main>
'''
    mins = BL.iso_minutes(l['min'])
    ld = [{'@context': 'https://schema.org', '@type': ['Article', 'LearningResource'], 'headline': l['title'], 'name': l['title'], 'description': clip(l['ans']), 'abstract': l['ans'], 'url': SITE + url, 'mainEntityOfPage': SITE + url, 'image': share('l', l['slug']),
           'datePublished': l['date'], 'dateModified': max(l.get('modified', l['date']), '2026-12-26'), 'inLanguage': 'en', 'isAccessibleForFree': free, 'educationalLevel': LV[l['level']], 'learningResourceType': ['Tutorial', 'Interactive exercise'], 'interactivityType': 'active', 'educationalUse': 'practice', 'timeRequired': mins,
           'teaches': l['short'], 'keywords': l['tools'] + (['AI'] if l['ai'] else []), 'author': ORG, 'publisher': ORG,
           'isPartOf': {'@type': 'Course', 'name': t['title'], 'description': t['desc'], 'url': f"{SITE}/learn/{t['slug']}/", 'provider': ORG}, 'citation': [u for n, u in l.get('src', [])]},
          crumbs(('Home', '/'), ('Learn', '/learn/'), (t['title'], f"/learn/{t['slug']}/"), (l['short'], url))]
    if not l.get('src'): ld[0].pop('citation')
    if not free: ld[0]['hasPart'] = {'@type': 'WebPageElement', 'isAccessibleForFree': False, 'cssSelector': ['.sl-in', '.pd-a']}          # the part that opens with a sign-up
    ti = l['title'] if len(l['title']) > 50 else l['title'] + ' | NMX Labs'
    out(BL, f"learn/{l['slug']}/index.html", url, ti, clip(l['ans']), body, ld, share('l', l['slug']), 'article', '<script defer src="/assets/school.js"></script>\n' + PASS)

def out(BL, p, url, title, desc, body, ld, img, og='website', js=''):
    s = BL.page(url, title, desc, body, ld, '/learn/', img, extra_css=CSS, extra_js=js + JS + (f'<script defer src="/assets/peek.js?v={VER}"></script>\n' if 'data-peek=' in body else ''), og_type=og)
    BL.wr(p, s.replace('<html lang="en-IN">', '<html lang="en">', 1))

def path(BL, t, ts):
    L = t['lessons']; url = f"/learn/{t['slug']}/"; mins = sum(l['min'] for l in L); lv = sorted({l['level'] for l in L}); tools = list(dict.fromkeys(x for l in L for x in l['tools'])); total = sum(len(x['lessons']) for x in ts)
    faq = [('What do I need?', t['who']), ('How do I open the lessons?', f'With your Workshop pass. You get it with your email, name and phone number, and it opens all {total} lessons. We don’t ask for payment details.'),
           ('Does it work on a phone?', 'Yes. Every practice piece works with a finger, a mouse or the keyboard.'), ('Is this an official certificate?', 'No. The card at the end is there to keep or to share. It says what you’ve practised, not that you’ve passed an exam.')]
    nx = ts[(ts.index(t) + 1) % len(ts)]
    body = f'''<main class="shp sp" style="--wall:{t['wall']}">
<header class="sh-s sh-s--1 on" style="--g:{SET.get(t['slug'], ('', '#e9e7e3'))[1]}" data-glide>{scene(t, True)}
<div class="sh-t"><p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / {esc(SET.get(t['slug'], (t['title'],))[0])}</p>
<h1{" class=lg" if len(t["title"]) > 34 else ""}>{esc(t['title'])}</h1><p>{esc(t['desc'])}</p><a class="bx" href="/learn/{L[0]['slug']}/" data-start>Start with lesson 1</a></div></header>
<div class="wrap">
<section class="shx" aria-labelledby="h-l"><p class="hi" data-hi hidden tabindex="-1"></p><div class="shx-h"><h2 id="h-l">{len(L)} lessons, {mins} minutes</h2>{social('this path', False)}</div><ol class="shg sp-list">{''.join(card(l, t, n=i + 1) for i, l in enumerate(L))}</ol></section>
{gate(ts, 'path', 'One card opens all of them', f'And the other {total - len(L)} lessons, too.')}<section class="sp-card" data-card data-title="{esc(t['title'])}" data-wall="{t['wall']}" data-slugs="{','.join(l['slug'] for l in L)}" aria-labelledby="h-card"><div><h2 id="h-card">Finish all {len(L)} and make your card</h2>
<p data-card-note>You’ve done <b class="num">0</b> of {len(L)}. When the last one is done, put your name on the card and save it as a picture.</p>
<form><input type="text" name="n" maxlength="32" placeholder="Your name" aria-label="Your name for the card" autocomplete="name"><button class="bx" type="submit" disabled>Save my card</button></form><p>Your name on the card stays in this browser.</p></div>
<canvas width="1200" height="675" role="img" aria-label="A card with your name and the lessons you’ve finished"></canvas></section>
<section class="shq" aria-labelledby="h-f"><h2 id="h-f">Before you start</h2>{small(faq)}</section>
<section class="likes likes--row" data-likes data-slug="learn-{t['slug']}" aria-label="Feedback"><p class="likes-h">Would you send this path to a friend?</p><div class="likes-row"><button type="button" class="like-btn" data-like-btn aria-pressed="false" aria-label="Give this a heart"><span class="like-btn-label">Give it a heart</span></button><p class="like-say" data-like-say></p></div></section>
<nav class="lesson-nav" style="max-width:none;margin:40px 0 0" aria-label="Paths"><a class="prev" href="/learn/#paths"><small>Back to</small><b>All paths</b></a><a class="next" href="/learn/{nx['slug']}/"><small>Next path</small><b>{esc(nx['title'])}</b></a></nav>
</div></main>
'''
    m = BL.iso_minutes(mins)
    ld = [{'@context': 'https://schema.org', '@type': 'Course', 'name': t['title'], 'description': t['desc'], 'url': SITE + url, 'inLanguage': 'en', 'isAccessibleForFree': False, 'educationalLevel': ' to '.join(LV[x] for x in ([lv[0], lv[-1]] if len(lv) > 1 else lv)), 'timeRequired': m, 'image': share('p', t['slug']),
           'teaches': [l['short'] for l in L], 'about': [{'@type': 'Thing', 'name': x} for x in tools], 'provider': ORG, 'datePublished': min(l['date'] for l in L),
           'hasCourseInstance': [{'@type': 'CourseInstance', 'courseMode': 'Online', 'courseWorkload': m}],
           'syllabusSections': [{'@type': 'Syllabus', 'name': l['title'], 'description': l['dek'], 'timeRequired': BL.iso_minutes(l['min'])} for l in L],
           'hasPart': [{'@type': 'LearningResource', 'name': l['title'], 'url': f"{SITE}/learn/{l['slug']}/"} for l in L]},
          crumbs(('Home', '/'), ('Learn', '/learn/'), (t['title'], url)),
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]
    out(BL, f"learn/{t['slug']}/index.html", url, t['seo_title'] if len(t['seo_title']) > 52 else t['seo_title'] + ' | NMX Labs', clip(t['seo_desc']), body, ld, share('p', t['slug']), js=PASS + '<script defer src="/assets/likes.js"></script>\n')

FAQ = [('How do I get in?', 'With your Workshop pass. You tell us your email, name and phone number once, and the pass opens every lesson. On another device, type the same email address and the code we send you.'),
       ('How long is my pass valid?', 'It has no end date. As long as Learn is online, your pass opens it, unless you delete your details.'), ('How do I get the Premium pass?', 'Finish any five lessons. Your pass turns blue by itself after the fifth one, and the ten premium courses are open. If you’d rather skip the lessons, share your Workshop pass on Instagram or LinkedIn and tag NMX Labs. When the first person comes through your link, Premium opens by itself.'),
       ('Will you call me?', 'Only if you tick the box that says we may. Without it we use your number for your pass and nothing else.'),
       ('I’ve never designed or edited anything. Where do I start?', 'With “Light with one lamp” on this page. It takes a minute, you can’t break anything, and you’ll look at photos differently afterwards. Then follow the design path in order.'),
       ('Do I need Photoshop, Premiere or a paid AI plan?', 'Not to practise. Everything you try here runs in your browser. For your own work, every lesson also names a way that doesn’t need a paid plan.'),
       ('Which tools do you teach?', 'Photoshop, Illustrator, Premiere, After Effects, Firefly, Claude, ChatGPT with GPT-6.3 Astra, Higgsfield and HeyGen, and how to use them together. Two of the seven paths need no AI at all.'),
       ('How long is a lesson?', 'Two to four minutes: something to try, the steps for the real program, and a version you can say in 60 seconds.'),
       ('Who makes this?', 'NMX Labs, a design and marketing studio in Gurugram, India. We use these tools for our own work.')]
# v141: what somebody wants to make -> (name, object, ground, lessons, premium courses). The choices at the top of /learn/.
GOALS = [('Reels and videos', 'clapper', '#dbe4d6', ['first-line-that-stops-people', 'cut-pauses-in-premiere', 'captions-people-can-read', 'camera-moves-for-ai-video'], ['reels-and-product-ads']),
         ('Talking to the camera', 'mic', '#f3ded3', ['sixty-second-script', 'mix-voice-and-music', 'j-cut-and-l-cut', 'first-heygen-avatar-video'], ['talking-head-shorts']),
         ('Posters and posts', 'swatch', '#f0e3c4', ['headline-people-can-read', 'colour-contrast', 'fix-a-poster', 'carousel-people-swipe'], []),
         ('Better photos', 'camera2', '#f1dde1', ['find-the-light', 'crop-a-photo', 'fix-photo-colour', 'remove-object-photoshop'], []),
         ('Ads that sell', 'snap2', '#ece4d4', ['one-picture-every-format', 'product-photo-to-video-ad', 'read-a-retention-graph', 'light-prompts-for-ai'], ['reels-and-product-ads']),
         ('Websites and 3D', 'phone2', '#d8dcea', ['make-a-web-page-with-ai', 'write-a-good-prompt', 'claude-or-chatgpt', 'give-ai-standing-instructions'], ['3d-websites', '3d-builds']),
         ('Work with AI', 'bubble2', '#d9deec', ['write-a-good-prompt', 'check-what-ai-tells-you', 'give-ai-standing-instructions', 'connect-higgsfield-heygen-claude'], ['agent-workflows'])]

def top(ts, ps):
    """the first screen of /learn/: two doors (lessons, premium), then "what do you want to make?" with an answer for each choice, and the bar that stays"""
    import studio_v135 as st
    by = {l['slug']: (l, t) for t in ts for l in t['lessons']}; pre = {c['slug']: c for c in ps}; n = len(by); g = []
    for name, it, ground, ls, cs in GOALS:
        ls = [by[x] for x in ls if x in by]; cs = [pre[x] for x in cs if x in pre]
        if ls: g.append((name, it, ground, ls, []))                         # v144: the premium courses have their own room
    st_num = lambda k: {3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight', 9: 'Nine', 10: 'Ten', 11: 'Eleven', 12: 'Twelve'}.get(k, str(k))
    door = lambda its: '<span class="dr-o" aria-hidden="true">' + ''.join(ob(x, f'left:{l}%;top:{t_}%;--k:{k};--d:{i};--fx:{fx};--fy:{fy}', eager=True) for i, (x, l, t_, k, fx, fy) in enumerate(its)) + '</span>'
    tiles = ''.join(f'<button type="button" class="go" data-goal="{i}" aria-pressed="{"true" if i == 0 else "false"}" aria-controls="gp-{i}"><span class="tile" style="--tile:{gr}">{ob(it, tile=True)}</span><span class="go-t">{esc(nm)}</span></button>' for i, (nm, it, gr, ls, cs) in enumerate(g))
    def prem(c): return f'<a class="gp-c" href="/learn/{c["slug"]}/">{st.PIC(c["room"], "")}<span class="gp-ct"><b>{esc(c["title"])}</b><span>{esc(c["short"])}</span><small>{len(c["lessons"])} lessons, {c["min"]} minutes</small></span></a>'
    panels = ''.join(f'''<div class="gp{"" if cs else " gp--1"}" id="gp-{i}" data-goal-p role="group" aria-label="{esc(nm)}"{"" if i == 0 else " hidden"}><div class="gp-l"><p class="gp-k"><b>Workshop</b> <span>Short lessons, one thing at a time</span></p><ol class="shg gp-g">{''.join(card(l, t) for l, t in ls)}</ol></div>{f'<div class="gp-p"><p class="gp-k">{st.PRE} <span>{"A complete course" if len(cs) == 1 else "Complete courses"}</span></p>{"".join(prem(c) for c in cs)}</div>' if cs else ''}</div>''' for i, (nm, it, gr, ls, cs) in enumerate(g))
    return f'''<div class="shp lt-w" data-spy="top"><header class="wrap lt"><p class="crumbs"><a href="/">Home</a> / Learn</p><h1>Learn by making things</h1><p class="lt-p">Design, video, content and AI. Pick a short lesson, or take a complete course.<span> You make something in every one, right here on the page.</span></p></header>
<div class="wrap dr" data-glide><a class="dr-a dr-a--l" href="#lessons-room" data-door="lessons">{door([('lamp', 60, 40, .74, -1.4, 0), ('layers', 84, 62, .66, 1.4, 0), ('clapper', 83, 20, .6, 0, -1.4)])}<span class="dr-t"><span class="tag tag--s">Grey pass</span><b>Workshop</b><small>{n} short lessons</small><span>{n} short lessons, two to four minutes each, and the shops on Mill Street with real marketing jobs.</span><i class="bx">Go to the Workshop</i></span></a>
<a class="dr-a dr-a--p" href="#premium-room" data-door="premium"><span class="dr-i"><img src="/assets/studio/house-door.webp?v={VER}" alt="" width="1200" height="600" fetchpriority="high" decoding="async"></span><span class="dr-t"><span class="tag">Blue pass</span><b>Premium courses</b><small>{len(ps)} from start to finish</small><span>{st_num(len(ps))} complete courses on Claude, ChatGPT, 3D and video, from the first idea to a finished piece of work.</span><i class="bx">See the courses</i></span></a></div></div>
<nav class="lb" data-lb aria-label="Workshop or premium courses"><div class="lb-i"><span class="lb-sw" data-sw><i aria-hidden="true"></i><a class="lb-t" href="#lessons-room" data-rm-a="lessons">Workshop</a><a class="lb-t" href="#premium-room" data-rm-a="premium">Premium<span> courses</span></a></span><span class="lb-s"><a href="#mill-street" data-lb-a="street">Mill Street</a><a href="#paths" data-lb-a="lessons">All lessons</a><a href="#read" data-lb-a="read">To read</a></span><a class="lb-p lb-p--s" href="#open" aria-label="Get your Workshop pass"><img src="/assets/keys/house-s.webp?v={VER}" alt="" width="144" height="92" decoding="async"><span><i>Get your </i>pass</span></a><a class="lb-p lb-p--p" href="#pass" aria-label="Get the Premium pass"><img src="/assets/keys/master-s.webp?v={VER}" alt="" width="144" height="92" decoding="async"><span><i>Get the blue </i>pass</span></a></div></nav>
<template data-goals><section class="wrap goz" aria-labelledby="h-go"><h2 id="h-go">What do you want to make?</h2><div class="go-r" role="group" aria-label="Choose what you want to make">{tiles}</div>
{panels}</section></template>'''
def goals(ts):
    import studio_v135 as st
    s = top(ts, st.data()); return s[s.index('<template data-goals>') + 21:s.rindex('</template>')]
def preview(ts):
    """v145: the start of every lesson and shop, to play with (scripts/peeks_v145.py). Then comes the pass"""
    try: import peeks_v145 as pk; return pk.stage(ts)
    except Exception as e: print('Previews on Learn skipped: ' + str(e)); return f'<div class="shp rm-v">{goals(ts)}</div>\n'
def mykey():
    """what somebody with a pass sees first: the pass with their name, to turn, to keep as a picture"""
    return f'''<section class="wrap myk" data-ky aria-labelledby="h-ky"><div class="myk-v" data-key3="house" data-key3-own aria-hidden="true"><img src="/assets/keys/house.webp?v={VER}" alt="" width="1000" height="760" loading="lazy" decoding="async"></div>
<div><h2 id="h-ky" data-ky-h>Your Workshop pass</h2><p data-ky-t>It opens every lesson and every shop. On another phone or computer, type the same email address and the code we send you.</p><p class="stp" data-stamps hidden></p><div class="st-cta"><a class="btn" href="/learn/premium-pass/" data-ky-m>Get the Premium pass</a><button type="button" class="btn btn--ghost" data-share>Share it</button><button type="button" class="btn btn--ghost" data-ky-save hidden>Save it as a picture</button></div></div></section>
'''
def street():
    """v142: Mill Street, the longer stories (scripts/cases_v142.py). If that file is missing, the page is simply without them."""
    try: import cases_v142 as mc; return mc.band()
    except Exception as e: print('Mill Street skipped: ' + str(e)); return ''
def hub(ts):
    return mykey() + f'<div class="shp rm-v">{goals(ts)}</div>\n{street()}\n' + shelves(ts)
def shelves(ts):
    al = [(l, t) for t in ts for l in t['lessons']]; by = {l['slug']: (l, t) for l, t in al}; n = len(al); first = by.get('find-the-light') or al[0]
    al.sort(key=lambda x: FIRST.index(x[0]['slug']) if x[0]['slug'] in FIRST else 99)
    tools = [x for x in ('Claude', 'ChatGPT', 'Photoshop', 'Illustrator', 'Premiere', 'After Effects', 'Firefly', 'Higgsfield', 'HeyGen', 'Canva', 'Phone') if any(x in l['tools'] for l, t in al)]
    name = lambda t: SET.get(t['slug'], (t['title'], ''))[0]; words = {1: 'One', 2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight', 9: 'Nine', 10: 'Ten'}
    slides = ''.join(f'''<article class="sh-s{" on" if i == 0 else ""}" data-slide style="--g:{SET.get(t['slug'], ('', '#e9e7e3'))[1]}" aria-label="{i + 1} of {len(ts)}">{scene(t)}<div class="sh-t"><h3><a href="/learn/{t['slug']}/">{esc(t['title'] if len(t['title']) < 48 else name(t))}</a></h3><p>{esc(t['short'])}</p><small>{len(t['lessons'])} lessons, {sum(l['min'] for l in t['lessons'])} minutes</small><a class="bx" href="/learn/{t['slug']}/" aria-label="Open the path: {esc(t['title'])}">Open this path</a></div></article>''' for i, t in enumerate(ts))
    tab = lambda k, x, on=False: f'<button type="button" data-shelf="{k}" aria-pressed="{"true" if on else "false"}">{x}</button>'
    return f'''<div class="shp shp-hub" data-spy="lessons">
<div class="wrap sh-top" id="paths"><h2>All lessons</h2><p>{words.get(len(ts), len(ts))} paths with {n} short lessons. In every one you make something yourself, right on the page, and then you do it for real.</p></div>
<section class="sh" data-slider aria-roledescription="carousel" aria-label="The {len(ts)} paths"><div class="sh-w"><div class="sh-tr" data-tr tabindex="0">{slides}</div>
<button type="button" class="rnd rnd--l" data-go="-1" aria-label="Previous path">{ARR}</button><button type="button" class="rnd rnd--r" data-go="1" aria-label="Next path">{ARR}</button>
<button type="button" class="rnd rnd--p" data-pause aria-label="Stop the slides"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="a" d="M9 6v12M15 6v12"/><path class="b" d="M9 6l9 6-9 6z"/></svg></button></div>
<div class="wrap sh-i" role="group" aria-label="Choose a path">{''.join(f'<button type="button" data-to="{i}" aria-current="{"true" if i == 0 else "false"}"><i></i><span>{esc(name(t))}</span></button>' for i, t in enumerate(ts))}</div></section>
<section class="wrap shx shx--all" id="lessons" aria-labelledby="h-x"><p class="hi" data-hi hidden tabindex="-1"></p><div class="shx-h"><h2 id="h-x">Explore the lessons</h2><p class="lf-n" data-count data-n="{n}"><b class="num">0</b> of {n} made</p></div>
<div class="tb"><div class="tb-l" role="group" aria-label="Show">{tab('first', 'Start here', True)}{tab('lv1', 'Beginner')}{tab('lv2', 'Intermediate')}{tab('lv3', 'Advanced')}{tab('ai1', 'With AI')}{tab('ai0', 'Without AI')}</div><label class="tb-s"><span>Tool</span><select data-tool aria-label="Tool"><option value="">Any tool</option>{''.join(f'<option>{esc(x)}</option>' for x in tools)}</select></label><button type="button" class="tb-a" data-all aria-expanded="false">View all {n}</button></div>
<div class="shr"><ol class="shg shg--row" data-row>{''.join(card(l, t) for l, t in al)}</ol><button type="button" class="rnd rnd--l" data-by="-1" aria-label="Back" hidden>{ARR}</button><button type="button" class="rnd rnd--r" data-by="1" aria-label="More lessons">{ARR}</button></div><output class="tb-o" aria-live="polite"></output></section>
<section class="wrap shx" id="start" aria-labelledby="h-first"><div class="shx-h"><h2 id="h-first">Try one now</h2></div><p class="shx-p">This is how every lesson begins. It takes about a minute, and there’s nothing to install and nothing you can break.</p>
{lab(first[0], first[1], 'h3', '/learn/' + first[0]['slug'] + '/', 'See the whole lesson')}</section>
</div>
'''
def hub_end():
    return f'''<section class="shq shq--hub" aria-labelledby="h-faq"><h2 id="h-faq">Good to know</h2><div>{small(FAQ)}</div></section>
<section class="shp hub-c"><div class="hub-c-h"><section class="likes likes--row" data-likes data-slug="learn" aria-label="Feedback"><p class="likes-h">Is this a good way to learn?</p><div class="likes-row"><button type="button" class="like-btn" data-like-btn aria-pressed="false" aria-label="Give this a heart"><span class="like-btn-label">Give it a heart</span></button><p class="like-say" data-like-say></p></div></section>{social('this page', heart=False)}</div>
{comments('learn', 'Which tool, which trick, which problem at work? We read every comment and publish it after a quick check for spam.', 'What should we teach next?')}</section>
'''
def hub_ld(ts): return [{'@type': 'Course', 'name': t['title'], 'description': t['desc'], 'url': f"{SITE}/learn/{t['slug']}/", 'isAccessibleForFree': False, 'provider': {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/'}} for t in ts], \
    {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}

def index(BL, ts):
    d = {'name': 'NMX Labs, Learn', 'url': SITE + '/learn/', 'description': 'Hands-on lessons in design, video, content and AI tools. Each one starts with a practice piece in the browser that everybody can try. The rest opens with a Workshop pass (name, email and phone number).', 'language': 'en', 'access': 'sign-up', 'updated': max(l.get('modified', l['date']) for t in ts for l in t['lessons']),
         'paths': [{'name': t['title'], 'url': f"{SITE}/learn/{t['slug']}/", 'description': t['desc'], 'lessons': [{'name': l['title'], 'url': f"{SITE}/learn/{l['slug']}/", 'level': LV[l['level']], 'minutes': l['min'], 'uses_ai': l['ai'], 'tools': l['tools'], 'practice': l['goal'], 'answer': l['ans'], 'open_to_all': l['slug'] in OPEN} for l in t['lessons']]} for t in ts]}
    BL.wr('learn/lessons.json', json.dumps(d, ensure_ascii=False, indent=1) + '\n')

def pictures(BL, ts):
    """1200 x 675, drawn once: the title in our own type on the path's colour, and the lesson's object. They live in assets/learn/card/; the first set
    (assets/learn/share/) is removed, because it carried the old wording."""
    old = os.path.join(ROOT, 'assets', 'learn', 'share')
    try: from PIL import Image, ImageDraw, ImageFont
    except Exception: return
    jobs = [(t, t['slug'], t['title'], f"{len(t['lessons'])} lessons") for t in ts] + [(t, l['slug'], l['title'], f"{LV[l['level']]}, {l['min']} minutes") for t in ts for l in t['lessons']]; D = os.path.join(ROOT, 'assets', 'learn', 'card')
    todo = [j for j in jobs if not os.path.exists(os.path.join(D, j[1] + '.jpg'))]
    A = os.path.join(ROOT, 'assets')
    if todo:
        try: f = lambda s, n='liliana.woff2': ImageFont.truetype(os.path.join(A, n), s); f(40)
        except Exception as e: print('Share pictures skipped, the font can’t be read: ' + str(e)); return
        os.makedirs(D, exist_ok=True); fonts = {}; ink = '#111110'; q = Image.open(os.path.join(A, 'nmx-logo-white.png')).convert('RGBA'); q.thumbnail((150, 60)); g = q.getchannel('A')
        def face(c, z): return fonts.setdefault((c in GOOD, z), f(z) if c in GOOD else f(z, 'liliana-fill.woff2'))
        def width(s, z): return sum(face(c, z).getlength(c) for c in s)
        def write(d, s, x, y, z):
            for c in s: ft = face(c, z); d.text((x, y), c, font=ft, fill=ink, anchor='ls'); x += ft.getlength(c)
        def put(im, n, cx, cy, k):                                          # shadow first, then the object, standing around (cx, cy)
            m = OBJ.get(n); p = os.path.join(A, 'learn', 'obj', n + '.webp')
            if not m or not os.path.exists(p): return
            s = Image.open(p).convert('RGBA'); w, h = s.width // 2, s.height; W, H = round(w * k), round(h * k); at = (round(cx - m['cx'] / m['w'] * W), round(cy - m['cy'] / m['h'] * H))
            for x in (w, 0): a = s.crop((x, 0, x + w, h)).resize((W, H), Image.LANCZOS); im.paste(a, at, a)
        for t, slug, title, small_ in todo:
            try:
                im = Image.new('RGB', (1200, 675), SET.get(t['slug'], ('', '#e9e7e3'))[1]); d = ImageDraw.Draw(im)
                if slug in ITEM: m = OBJ.get(ITEM[slug]); put(im, ITEM[slug], 925, 330, min(1.35, 470 / (max(m['ow'], m['oh']) * m['pw'] / 2 / m['w'])) if m else 1)
                else:
                    for i, l in enumerate(t['lessons'][:4]): m = OBJ.get(ITEM.get(l['slug'])); put(im, ITEM.get(l['slug']), (800, 1035, 835, 1050)[i], (165, 215, 415, 465)[i], min(.8, 225 / (max(m['ow'], m['oh']) * m['pw'] / 2 / m['w'])) if m else 1)
                size, room = 92, 590
                while True:
                    lines, cur = [], ''
                    for word in title.split():
                        s = (cur + ' ' + word).strip()
                        if width(s, size) > room and cur: lines.append(cur); cur = word
                        else: cur = s
                    lines.append(cur)
                    if (len(lines) * size * 1.02 <= 430 and max(width(x, size) for x in lines) <= room + 10) or size < 40: break
                    size -= 4
                for i, s in enumerate(lines): write(d, s, 56, 56 + round(size * .84) + round(i * size * 1.04), size)
                write(d, small_, 56, 616, 30); im.paste(Image.new('RGB', g.size, ink), (1144 - g.width, 616 - g.height + 6), g)
                im.save(os.path.join(D, slug + '.jpg'), quality=86, optimize=True); BL.WRITTEN.append(f'assets/learn/card/{slug}.jpg')
            except Exception as e: print(f'Share picture {slug} skipped: {e}')
    for t, slug, *_ in jobs:                                                 # only the ones we drew ourselves, and only when the new one is there
        p = os.path.join(old, slug + '.jpg')
        if os.path.exists(p) and os.path.exists(os.path.join(D, slug + '.jpg')): os.remove(p); BL.WRITTEN.append(f'assets/learn/share/{slug}.jpg')
GOOD = set(' ,.0123' + '56789:;?' + ''.join(map(chr, range(65, 91))) + ''.join(map(chr, range(97, 123))))

def build(BL, today):
    ts = data(today)
    if not ts: return []
    pictures(BL, ts); v = videos()
    for t in ts:
        for i in range(len(t['lessons'])): lesson(BL, t, i, ts, v)
        path(BL, t, ts)
    index(BL, ts)
    try: import peeks_v145 as pk; pk.build(BL, ts, today)                  # v145: learn/peeks.json, the starts of all lessons and shops
    except Exception as e: print('learn/peeks.json skipped: ' + str(e))
    try: import cases_v142 as mc; mc.build(BL, today)                     # v142: Mill Street
    except Exception as e: print('Mill Street skipped: ' + str(e))
    return ts
def urls(today=None):
    ts = data(today); mod = lambda l: l.get('modified', l['date'])
    return [(f"/learn/{t['slug']}/", max(map(mod, t['lessons']))) for t in ts] + [(f"/learn/{l['slug']}/", mod(l)) for t in ts for l in t['lessons']] + more('urls', [], today)
def more(what, empty, *a):                                                  # v142: what Mill Street adds to the sitemap, llms.txt and the list of everything
    try: import cases_v142 as mc; return getattr(mc, what)(*a)
    except Exception as e: print('Mill Street skipped: ' + str(e)); return empty
def llms(full=False):
    ts = data()
    if not ts: return ''
    n = sum(len(t['lessons']) for t in ts); s = f"## Learn: {n} hands-on lessons\n\nEach lesson has something to try in the browser, the steps for the real program and a 60-second version. The start and the short answer are open to everybody; the rest opens with a Workshop pass (name, email and phone number). All of them as data: {SITE}/learn/lessons.json\n\n"
    for t in ts:
        s += f"- [{t['title']}]({SITE}/learn/{t['slug']}/): {t['desc']}\n" if not full else f"### {t['title']}\n{SITE}/learn/{t['slug']}/\n\n" + ''.join(f"#### {l['title']}\n{SITE}/learn/{l['slug']}/ ({LV[l['level']]}, {l['min']} minutes, tools: {', '.join(l['tools'])})\n\n{l['ans']}\n\n" for l in t['lessons'])
    return s + '\n' + more('llms', '', full)
