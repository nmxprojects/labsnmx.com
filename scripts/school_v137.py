#!/usr/bin/env python3
"""v137 (25 Dec 2026): the free paths in Learn. Seven paths with six lessons each, open to everybody and to every search engine.

content/school/<path>.json   one file per path: title, wall colour, and its lessons with text, practice piece, quiz, sources and the
                             60-second version. Edit those, never the pages in learn/. A lesson with a date in the future waits for it.
content/school/videos.json   optional: {"lesson-slug": "YouTube id"}. The video then stands above the 60-second version.

lessons()/paths()  build learn/<slug>/index.html and learn/<path>/index.html
hub()              the part of /learn/ between the 3D studio and the premium courses
index()            learn/lessons.json, a list for machines: what each lesson teaches, for whom, how long, with which tools
urls(), llms()     for the sitemap and for llms.txt and llms-full.txt
pictures()         one picture per lesson and path for sharing, drawn once (needs Pillow; without it the studio picture is used)"""
import os, json, html, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE, VER = 'https://labsnmx.com', '137'
esc = lambda s: html.escape(str(s), quote=True)
nb = lambda t: re.sub(r'(\w+-\w+)', r'<span style="white-space:nowrap">\1</span>', esc(t))   # a hyphenated word stays on one line
LV = {1: 'Beginner', 2: 'Intermediate', 3: 'Advanced'}
TICK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
NAVY = '#000F52'
PIC = {'start-with-ai': 'studio/still-web.webp', 'design-basics': 'learn/lab/light.webp', 'photoshop-and-illustrator': 'learn/lab/rm-b.webp', 'premiere-and-after-effects': 'studio/still-talk.webp',
       'higgsfield-and-heygen': 'studio/still-reel.webp', 'content-creation': 'studio/still-library.webp', 'mix-and-match': 'studio/still-agent.webp'}
ROUTES = [('It’s my first day', ['find-the-light', 'write-a-good-prompt', 'first-line-that-stops-people']),
          ('I’ve made a few things', ['photoshop-layer-mask', 'cut-pauses-in-premiere', 'camera-moves-for-ai-video']),
          ('I do this for work', ['which-ai-tool-for-what', 'one-picture-every-format', 'connect-higgsfield-heygen-claude'])]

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
navy = lambda t: ' navy' if t['wall'].upper() == NAVY else ''
def link(s):   # an address to copy inside a step: one tap selects it
    return re.sub(r'(https://[^\s<“”]+?)(?=[.,;:]?(?:\s|$))', r'<code class="sl-code">\1</code>', esc(s))
def clip(s, n=156):
    if len(s) <= n: return s
    c = s[:n]; k = max(c.rfind('. '), c.rfind('? '))
    return c[:k + 1] if k > 70 else c[:c.rfind(' ')].rstrip(',;:') + '…'
def share(kind, slug): p = f'assets/learn/share/{slug}.jpg'; return f'{SITE}/{p}' if os.path.exists(os.path.join(ROOT, p)) else f'{SITE}/assets/studio/still-home.jpg'
ORG = {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': f'{SITE}/favicon-512.png'}}
crumbs = lambda *L: {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(L)]}
CSS = f'<link rel="stylesheet" href="/assets/labs.css?v={VER}">\n'
JS = f'<script type="module" src="/assets/labs.js?v={VER}"></script>\n<script defer src="/assets/paths.js?v={VER}"></script>\n'
AI = 'AI tools help us with research and first drafts. We check the facts against their sources before anything goes live.'

def lab(l, t, h='h2', go='#now', go_t='Do it for real'):
    cfg = json.dumps(l['lab']['cfg'], ensure_ascii=False).replace('</', '<\\/')
    return f'''<section class="lab{navy(t)}" data-lab="{l['lab']['type']}" data-slug="{l['slug']}" style="--wall:{t['wall']}" aria-label="Practice: {esc(l['short'])}">
<div class="lab-top"><{h} class="lab-goal">{nb(l['goal'])}</{h}><button type="button" data-reset>Start over</button></div>
<div class="lab-stage" data-stage><noscript><p class="wait">The practice piece needs JavaScript. The steps below work without it.</p></noscript></div>
<p class="lab-say" role="status" aria-live="polite"></p>
<div class="lab-win" hidden>{TICK}<p class="lab-win-t">{esc(l['win'])}</p><a class="btn" href="{go}">{go_t}</a></div>
<script type="application/json">{cfg}</script>
</section>
'''
def rows(t, here='', cls='pl6', small=False):
    return f'<ol class="{cls}">' + ''.join(f'<li data-done="{l["slug"]}" data-lv="{l["level"]}" data-ai="{int(l["ai"])}" data-tools="{esc("|".join(l["tools"]))}"><a href="/learn/{l["slug"]}/"{" aria-current=page" if l["slug"] == here else ""}><i class="tk6" aria-hidden="true"></i><span>{esc(l["short"])}</span>{f"<small>{LV[l["level"]]}</small>" if small else ""}</a></li>' for l in t['lessons']) + '</ol>'

def lesson(BL, t, i, ts, vids):
    l = t['lessons'][i]; L = t['lessons']; url = f"/learn/{l['slug']}/"; k = ts.index(t)
    prev = L[i - 1] if i else None; nxt = L[i + 1] if i + 1 < len(L) else None; after = ts[(k + 1) % len(ts)]
    at, beats = 0, ''
    for s, say, show in l['sixty']:
        beats += f'<li data-d="{s}"><button type="button"><span class="s6-t">0:{at:02d}</span><b>{esc(say)}</b><small>On screen: {esc(show[0].lower() + show[1:] if show[:2] not in ("AI", "F9") and not show.startswith("“") else show)}</small></button></li>'; at += s
    v = vids.get(l['slug']); vid = f'<iframe class="s6-v" src="https://www.youtube-nocookie.com/embed/{v}" title="{esc(l["short"])}, the 60-second video" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen"></iframe>' if v else ''
    see = '<ul class="sl-see">' + ''.join(f'<li><a href="{u}">{esc(n)}</a>{", a premium course" if pre else ""}</li>' for n, u, pre in l.get('see', [])) + '</ul>\n' if l.get('see') else ''
    src = f'<section class="sl-src"><h2>Sources</h2><ul>{"".join(f"<li><a href={chr(34)}{esc(u)}{chr(34)} rel=noopener target=_blank>{esc(n)}</a></li>" for n, u in l["src"])}</ul></section>' if l.get('src') else ''
    navl = '<nav class="lesson-nav" aria-label="Lessons">' + (f'<a class="prev" href="/learn/{prev["slug"]}/"><small>Before this</small><b>{esc(prev["short"])}</b></a>' if prev else '<span></span>') + \
        (f'<a class="next" href="/learn/{nxt["slug"]}/"><small>Next lesson</small><b>{esc(nxt["short"])}</b></a>' if nxt else f'<a class="next" href="/learn/{after["slug"]}/"><small>Next path</small><b>{esc(after["title"])}</b></a>') + '</nav>'
    body = f'''<main class="wrap sl{' navy-p' if navy(t) else ''}" style="--wall:{t['wall']}">
<article id="article" data-lesson="{l['slug']}">
<header class="sl-head">
<p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / <a href="/learn/{t['slug']}/">{esc(t['title'])}</a></p>
<h1>{nb(l['title'])}</h1>
<p class="dek">{esc(l['dek'])}</p>
<ul class="sl-chips" aria-label="About this lesson"><li class="lv{navy(t)}">{LV[l['level']]}</li><li>{l['min']} minutes</li><li>{'With AI' if l['ai'] else 'No AI needed'}</li>{''.join(f'<li>{esc(x)}</li>' for x in l['tools'])}</ul>
</header>
{lab(l, t)}<div class="sl-grid"><div class="sl-main"><div class="prose sl-prose">
<h2 id="short">In short</h2>
<p class="sl-ans">{esc(l['ans'])}</p>
<h2 id="now">{esc(l['do'])}</h2>
<ol class="sl-steps">{''.join(f'<li>{link(s)}</li>' for s in l['steps'])}</ol>
<p class="sl-free"><b>Without paying:</b> {esc(l['free'])}</p>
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
</article>
</main>
'''
    mins = BL.iso_minutes(l['min'])
    ld = [{'@context': 'https://schema.org', '@type': ['Article', 'LearningResource'], 'headline': l['title'], 'name': l['title'], 'description': clip(l['ans']), 'abstract': l['ans'], 'url': SITE + url, 'mainEntityOfPage': SITE + url, 'image': share('l', l['slug']),
           'datePublished': l['date'], 'dateModified': l.get('modified', l['date']), 'inLanguage': 'en', 'isAccessibleForFree': True, 'educationalLevel': LV[l['level']], 'learningResourceType': ['Tutorial', 'Interactive exercise'], 'interactivityType': 'active', 'educationalUse': 'practice', 'timeRequired': mins,
           'teaches': l['short'], 'keywords': l['tools'] + (['AI'] if l['ai'] else []), 'author': ORG, 'publisher': ORG,
           'isPartOf': {'@type': 'Course', 'name': t['title'], 'description': t['desc'], 'url': f"{SITE}/learn/{t['slug']}/", 'provider': ORG}, 'citation': [u for n, u in l.get('src', [])]},
          {'@context': 'https://schema.org', '@type': 'Quiz', 'name': 'Two questions: ' + l['short'], 'educationalLevel': LV[l['level']], 'about': {'@type': 'Thing', 'name': l['short']}, 'isPartOf': SITE + url,
           'hasPart': [{'@type': 'Question', 'eduQuestionType': 'Multiple choice', 'text': q['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': q['o'][q['a']]}, 'suggestedAnswer': [{'@type': 'Answer', 'text': o} for j, o in enumerate(q['o']) if j != q['a']], 'comment': {'@type': 'Comment', 'text': q['why']}} for q in l['quiz']]},
          crumbs(('Home', '/'), ('Learn', '/learn/'), (t['title'], f"/learn/{t['slug']}/"), (l['short'], url))]
    if not l.get('src'): ld[0].pop('citation')
    ti = l['title'] if len(l['title']) > 50 else l['title'] + ' | NMX Labs'
    out(BL, f"learn/{l['slug']}/index.html", url, ti, clip(l['ans']), body, ld, share('l', l['slug']), 'article', '<script defer src="/assets/school.js"></script>\n')

def out(BL, p, url, title, desc, body, ld, img, og='website', js=''):
    s = BL.page(url, title, desc, body, ld, '/learn/', img, extra_css=CSS, extra_js=js + JS, og_type=og)
    BL.wr(p, s.replace('<html lang="en-IN">', '<html lang="en">', 1))

def path(BL, t, ts):
    L = t['lessons']; url = f"/learn/{t['slug']}/"; mins = sum(l['min'] for l in L); lv = sorted({l['level'] for l in L}); tools = list(dict.fromkeys(x for l in L for x in l['tools']))
    li = ''.join(f'<li data-done="{l["slug"]}"><a href="/learn/{l["slug"]}/"><i class="tk6" aria-hidden="true">{i + 1}</i><h2>{esc(l["short"])}</h2><p>{esc(l["dek"])}</p><small>{LV[l["level"]]}, {l["min"]} minutes, {"with AI" if l["ai"] else "no AI"}</small></a></li>' for i, l in enumerate(L))
    faq = [('What do I need?', t['who']), ('What does it cost?', 'Nothing, and there’s no sign-up. The lessons are open to everybody, everywhere. Some of the programs we show cost money; each lesson names a free way as well.'),
           ('Does it work on a phone?', 'Yes. Every practice piece works with a finger, a mouse or the keyboard.'), ('Is this an official certificate?', 'No. The card at the end is there to keep or to share. It says what you’ve practised, not that you’ve passed an exam.')]
    body = f'''<main class="wrap sp{' navy-p' if navy(t) else ''}" style="--wall:{t['wall']}">
<header class="sp-head"><p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / {esc(t['title'])}</p>
<h1{" class=lg" if len(t["title"]) > 45 else ""}>{esc(t['title'])}</h1><div><p>{esc(t['desc'])}</p><a class="btn" href="/learn/{L[0]['slug']}/" data-start>Start with lesson 1</a></div></header>
<ol class="sp-list">{li}</ol>
<section class="sp-card" data-card data-title="{esc(t['title'])}" data-wall="{t['wall']}" data-slugs="{','.join(l['slug'] for l in L)}" aria-labelledby="h-card"><div><h2 id="h-card">Finish all {len(L)} and make your card</h2>
<p data-card-note>You’ve done <b class="num">0</b> of {len(L)}. When the last one is done, put your name on the card and save it as a picture.</p>
<form><input type="text" name="n" maxlength="32" placeholder="Your name" aria-label="Your name for the card" autocomplete="name"><button class="btn" type="submit" disabled>Save my card</button></form><p>Your name stays in this browser. We don’t see it.</p></div>
<canvas width="1200" height="675" role="img" aria-label="A card with your name and the lessons you’ve finished"></canvas></section>
<section class="sp-facts" aria-labelledby="h-f"><h2 id="h-f">Before you start</h2>{''.join(f'<div><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in faq)}</section>
<nav class="lesson-nav" style="max-width:none;margin:40px 0 0" aria-label="Paths"><a class="prev" href="/learn/#paths"><small>Back to</small><b>All paths</b></a><a class="next" href="/learn/{ts[(ts.index(t) + 1) % len(ts)]['slug']}/"><small>Next path</small><b>{esc(ts[(ts.index(t) + 1) % len(ts)]['title'])}</b></a></nav>
</main>
'''
    m = BL.iso_minutes(mins)
    ld = [{'@context': 'https://schema.org', '@type': 'Course', 'name': t['title'], 'description': t['desc'], 'url': SITE + url, 'inLanguage': 'en', 'isAccessibleForFree': True, 'educationalLevel': ' to '.join(LV[x] for x in ([lv[0], lv[-1]] if len(lv) > 1 else lv)), 'timeRequired': m, 'image': share('p', t['slug']),
           'teaches': [l['short'] for l in L], 'about': [{'@type': 'Thing', 'name': x} for x in tools], 'provider': ORG, 'datePublished': min(l['date'] for l in L), 'offers': [{'@type': 'Offer', 'category': 'Free', 'price': 0, 'priceCurrency': 'USD'}],
           'hasCourseInstance': [{'@type': 'CourseInstance', 'courseMode': 'Online', 'courseWorkload': m}],
           'syllabusSections': [{'@type': 'Syllabus', 'name': l['title'], 'description': l['dek'], 'timeRequired': BL.iso_minutes(l['min'])} for l in L],
           'hasPart': [{'@type': 'LearningResource', 'name': l['title'], 'url': f"{SITE}/learn/{l['slug']}/"} for l in L]},
          crumbs(('Home', '/'), ('Learn', '/learn/'), (t['title'], url)),
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]
    out(BL, f"learn/{t['slug']}/index.html", url, t['seo_title'] if len(t['seo_title']) > 52 else t['seo_title'] + ' | NMX Labs', clip(t['seo_desc']), body, ld, share('p', t['slug']))

FAQ = [('What does it cost?', 'The paths are free, and there’s no sign-up. The five premium courses open with a studio pass, which is free too: you sign up with your name, email and phone number.'),
       ('I’ve never designed or edited anything. Where do I start?', 'With “Light with one lamp” above. It takes a minute, you can’t break anything, and you’ll look at photos differently afterwards. Then follow the design path in order.'),
       ('Do I need Photoshop, Premiere or a paid AI plan?', 'Not to practise. Everything you try here runs in your browser. For your own work, every lesson names a free way next to the paid program.'),
       ('Which tools do you teach?', 'Photoshop, Illustrator, Premiere, After Effects, Firefly, Claude, ChatGPT with GPT-6.3 Astra, Higgsfield and HeyGen, and how to use them together. Two of the seven paths need no AI at all.'),
       ('How long is a lesson?', 'Two to four minutes: something to try, the steps for the real program, and a version you can say in 60 seconds.'),
       ('Who makes this?', 'NMX Labs, a design and marketing studio in Gurugram, India. We use these tools for our own work.')]
def hub(ts):
    al = [l for t in ts for l in t['lessons']]; by = {l['slug']: (l, t) for t in ts for l in t['lessons']}; n = len(al); tools = [x for x in ('Claude', 'ChatGPT', 'Photoshop', 'Illustrator', 'Premiere', 'After Effects', 'Firefly', 'Higgsfield', 'HeyGen', 'Canva', 'Phone') if any(x in l['tools'] for l in al)]
    b = lambda k, v, x, on=False: f'<button type="button" data-f="{k}" data-v="{v}" aria-pressed="{"true" if on else "false"}">{x}</button>'
    first = by.get('find-the-light') or (al[0], ts[0])
    rt = ''.join(f'<button type="button" data-route="{i}" aria-pressed="{"true" if i == 0 else "false"}">{a}</button>' for i, (a, _) in enumerate(ROUTES))
    rl = ''.join(f'<ol data-route-list="{i}"{"" if i == 0 else " hidden"} aria-label="{a}">' + ''.join(f'<li class="{navy(by[s][1]).strip()}" style="--wall:{by[s][1]["wall"]}"><a href="/learn/{s}/"><b>{esc(by[s][0]["title"])}</b><small>{by[s][0]["min"]} minutes, {"with AI" if by[s][0]["ai"] else "no AI"}</small></a></li>' for s in S if s in by) + '</ol>' for i, (a, S) in enumerate(ROUTES))
    size = lambda i: ' pw--w' if i == len(ts) - 1 and len(ts) % 2 else ''
    walls = ''.join(f'''<article class="pw{size(i)}{navy(t)}" style="--wall:{t['wall']}" data-pw><h3><a href="/learn/{t['slug']}/">{esc(t['title'])}</a></h3><p>{esc(t['short'])}</p>{rows(t, small=True)}</article>''' for i, t in enumerate(ts))
    return f'''<section class="lf" id="start" aria-labelledby="h-first"><h2 id="h-first">Your first lesson is right here</h2><p>It takes about a minute. Nothing to install, nothing to pay, and nothing you can break.</p>
{lab(first[0], first[1], 'h3', '/learn/' + first[0]['slug'] + '/', 'See the whole lesson')}</section>
<section class="lf" aria-labelledby="h-route"><h2 id="h-route">Where are you today?</h2><div class="lf-r" data-routes><div class="seg" role="group" aria-label="How much have you done?">{rt}</div>{rl}</div></section>
<section class="lf" id="paths" aria-labelledby="h-paths"><h2 id="h-paths">Seven free paths, {n} lessons</h2><p>From your first photo to running a whole video studio from one chat. In every lesson you make something before you read about it.</p>
<div class="lf-n" data-count data-n="{n}"><p><b class="num">0</b> of {n} made</p><span class="bar" aria-hidden="true"><i></i></span></div>
<div class="lf-f" data-filter><div role="group" aria-label="Level">{b('lv', '', 'All levels', True)}{''.join(b('lv', k, v) for k, v in LV.items())}</div><div role="group" aria-label="AI">{b('ai', '', 'With and without AI', True)}{b('ai', 1, 'With AI')}{b('ai', 0, 'Without AI')}</div><div role="group" aria-label="Tool">{b('tool', '', 'Any tool', True)}{''.join(b('tool', esc(x), esc(x)) for x in tools)}</div><output aria-live="polite"></output></div>
<div class="lf-w">{walls}</div></section>
<section class="lf" aria-labelledby="h-faq"><h2 id="h-faq">Good to know</h2><div class="faq2">{''.join(f'<div><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in FAQ)}</div></section>
'''
def hub_ld(ts): return [{'@type': 'Course', 'name': t['title'], 'description': t['desc'], 'url': f"{SITE}/learn/{t['slug']}/", 'isAccessibleForFree': True, 'provider': {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/'}} for t in ts], \
    {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}

def index(BL, ts):
    d = {'name': 'NMX Labs, Learn', 'url': SITE + '/learn/', 'description': 'Free, hands-on lessons in design, video, content and AI tools. Each one starts with a practice piece in the browser. No sign-up.', 'language': 'en', 'cost': 'free', 'updated': max(l.get('modified', l['date']) for t in ts for l in t['lessons']),
         'paths': [{'name': t['title'], 'url': f"{SITE}/learn/{t['slug']}/", 'description': t['desc'], 'lessons': [{'name': l['title'], 'url': f"{SITE}/learn/{l['slug']}/", 'level': LV[l['level']], 'minutes': l['min'], 'uses_ai': l['ai'], 'tools': l['tools'], 'practice': l['goal'], 'answer': l['ans'],
                    'sixty_seconds': [{'seconds': s, 'say': a, 'show': b} for s, a, b in l['sixty']]} for l in t['lessons']]} for t in ts]}
    BL.wr('learn/lessons.json', json.dumps(d, ensure_ascii=False, indent=1) + '\n')

def pictures(BL, ts):
    """1200 x 675, drawn once: the wall, the title in our own type, and the room or the thing the path is about"""
    try: from PIL import Image, ImageDraw, ImageFont
    except Exception: return
    jobs = [(t, t['slug'], t['title'], f"{len(t['lessons'])} free lessons") for t in ts] + [(t, l['slug'], l['title'], f"Free lesson, {l['min']} minutes") for t in ts for l in t['lessons']]
    jobs = [j for j in jobs if not os.path.exists(os.path.join(ROOT, 'assets', 'learn', 'share', j[1] + '.jpg'))]
    if not jobs: return
    A = os.path.join(ROOT, 'assets')
    try: f = lambda s, n='liliana.woff2': ImageFont.truetype(os.path.join(A, n), s); f(40)
    except Exception as e: print('Share pictures skipped, the font can’t be read: ' + str(e)); return
    os.makedirs(os.path.join(A, 'learn', 'share'), exist_ok=True); logo = {}
    for t, slug, title, small in jobs:
        try:
            dark = bool(navy(t)); ink = '#ffffff' if dark else '#111110'; im = Image.new('RGB', (1200, 675), t['wall']); d = ImageDraw.Draw(im)
            p = Image.open(os.path.join(A, PIC.get(t['slug'], 'studio/still-home.webp'))).convert('RGB')
            if t['slug'] == 'design-basics': p = p.crop((1440, 0, 2160, 720))
            w, h = 430, 675; k = max(w / p.width, h / p.height); p = p.resize((round(p.width * k), round(p.height * k))); x = (p.width - w) // 2; im.paste(p.crop((x, 0, x + w, h)), (770, 0))
            fill = {}
            def width(s, z): return sum((fill.setdefault(('l', z), f(z)) if c in GOOD else fill.setdefault(('f', z), f(z, 'liliana-fill.woff2'))).getlength(c) for c in s)
            size = 92
            while True:
                lines, cur = [], ''
                for word in title.split():
                    q = (cur + ' ' + word).strip()
                    if width(q, size) > 650 and cur: lines.append(cur); cur = word
                    else: cur = q
                lines.append(cur)
                if (len(lines) * size * 1.02 <= 430 and max(width(x, size) for x in lines) <= 660) or size < 40: break
                size -= 4
            y = 56
            for s in lines:
                x = 56
                for c in s:
                    ft = fill.setdefault(('l', size), f(size)) if c in GOOD else fill.setdefault(('f', size), f(size, 'liliana-fill.woff2')); d.text((x, y + size), c, font=ft, fill=ink, anchor='ls'); x += ft.getlength(c)
                y += round(size * 1.04)
            z = f(30); x = 56
            for c in small:
                ft = z if c in GOOD else f(30, 'liliana-fill.woff2'); d.text((x, 616), c, font=ft, fill=ink, anchor='ls'); x += ft.getlength(c)
            if dark not in logo:
                q = Image.open(os.path.join(A, 'nmx-logo-white.png')).convert('RGBA'); q.thumbnail((150, 60)); logo[dark] = q.getchannel('A')
            g = logo[dark]; im.paste(Image.new('RGB', g.size, ink), (700 - g.width, 616 - g.height + 6), g)
            im.save(os.path.join(A, 'learn', 'share', slug + '.jpg'), quality=86, optimize=True); BL.WRITTEN.append(f'assets/learn/share/{slug}.jpg')
        except Exception as e: print(f'Share picture {slug} skipped: {e}')
GOOD = set(' ,.0123' + '56789:;?' + ''.join(map(chr, range(65, 91))) + ''.join(map(chr, range(97, 123))))

def build(BL, today):
    ts = data(today)
    if not ts: return []
    pictures(BL, ts); v = videos()
    for t in ts:
        for i in range(len(t['lessons'])): lesson(BL, t, i, ts, v)
        path(BL, t, ts)
    index(BL, ts); return ts
def urls(today=None):
    ts = data(today); mod = lambda l: l.get('modified', l['date'])
    return [(f"/learn/{t['slug']}/", max(map(mod, t['lessons']))) for t in ts] + [(f"/learn/{l['slug']}/", mod(l)) for t in ts for l in t['lessons']]
def llms(full=False):
    ts = data()
    if not ts: return ''
    n = sum(len(t['lessons']) for t in ts); s = f"## Learn: {n} free hands-on lessons\n\nEach lesson opens with something to try in the browser, then gives the steps for the real program, a free alternative and a 60-second version. No sign-up. All of them as data: {SITE}/learn/lessons.json\n\n"
    for t in ts:
        s += f"- [{t['title']}]({SITE}/learn/{t['slug']}/): {t['desc']}\n" if not full else f"### {t['title']}\n{SITE}/learn/{t['slug']}/\n\n" + ''.join(f"#### {l['title']}\n{SITE}/learn/{l['slug']}/ ({LV[l['level']]}, {l['min']} minutes, tools: {', '.join(l['tools'])})\n\n{l['ans']}\n\n" + ''.join(f'{i + 1}. {x}\n' for i, x in enumerate(l['steps'])) + f"\nFree way: {l['free']}\n\n" for l in t['lessons'])
    return s + '\n'
