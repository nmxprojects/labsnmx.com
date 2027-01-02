"""NMX Labs, v142 (28 Dec 2026): Mill Street, the longer lessons in Learn.

A street of eight invented shops. Behind every door is one real marketing job, and the reader solves it scene by scene: decisions that lead somewhere,
small things to do on the page, prompts to copy, and at the end a message from the client that depends on what was decided.

content/cases/<slug>.json   one file per shop. Keys: shop (name of its pictures), name, owner, role, order, open (true: everything can be read without the pass),
                            title, short, job, tool, dek, ans, level, min, date, modified, tools[[name, what for, good to know, link]], scenes[], end[good, all right, not yet],
                            prompt[title, text], steps[], fix[[problem, fix]], quiz[], src[[name, link]], note, partner{name, url} (only when a brand has paid; the page then says so at the top)
a scene                     t, chat[[who, text]], say[], notes[], table[[]], act{}, then
an activity (act.type)      lab (a practice piece from assets/labs.js), choose, compare, film, adcard, tally, hours (these live in assets/cases.js)
assets/cases/               the pictures: s-<shop>.webp (the front), <shop>.webp (inside), <shop>-share.jpg, and what the scenes use

Pages: /learn/mill-street/ and /learn/<slug>/. The first scene of every story is open; the rest opens with the Workshop pass, as in the other lessons."""
import os, json, html, datetime as dt
import school_v137 as sc
ROOT, SITE, VER = sc.ROOT, sc.SITE, '150'
esc, nb, LV, ARR, TICK, ORG = sc.esc, sc.nb, sc.LV, sc.ARR, sc.TICK, sc.ORG
URL = '/learn/mill-street/'
WALL = {'tea': '#f2b64a', 'bread': '#bfd8c8', 'flowers': '#f1c6cf', 'bikes': '#c3d0e8', 'soap': '#e4d8bf', 'mugs': '#ecb394', 'books': '#e6cfa2', 'moon': '#cfc2ea', 'photo': '#f4bccb', 'noodle': '#a9cfca', 'barber': '#bfe0c8', 'records': '#f3cb5c', 'tailor': '#ddd3bf', 'post': '#b9c6e8'}
NUM = {1: 'One', 2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight', 9: 'Nine', 10: 'Ten', 11: 'Eleven', 12: 'Twelve', 13: 'Thirteen', 14: 'Fourteen', 15: 'Fifteen', 16: 'Sixteen'}
CSS = f'<link rel="stylesheet" href="/assets/cases.css?v={VER}">\n'
JS = f'<script defer src="/assets/cases.js?v={VER}"></script>\n'
P = lambda n: f'/assets/cases/{n}.webp?v={VER}'

def data(today=None):
    d, out = os.path.join(ROOT, 'content', 'cases'), []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.endswith('.json'): continue
        try:
            c = json.load(open(os.path.join(d, f), encoding='utf-8')); c['slug'], c['shop'], c['scenes'][0], c['title']
        except Exception as e: print(f'content/cases/{f}: can’t be used ({e}); skipped'); continue
        if not today or c.get('date', '') <= today: out.append(c)
    return sorted(out, key=lambda c: c.get('order', 99))
def share(c): p = f"assets/cases/{c['shop']}-share.jpg"; return f'{SITE}/{p}' if os.path.exists(os.path.join(ROOT, p)) else f'{SITE}/assets/studio/still-home.jpg'
def js(x): return json.dumps(x, ensure_ascii=False).replace('</', '<\\/')
def inside(c, eager=False, sizes='(max-width:1180px) 100vw, 1180px'):
    return f'<img src="{P(c["shop"])}" srcset="{P(c["shop"] + "-720")} 720w, {P(c["shop"])} 1440w" sizes="{sizes}" width="1440" height="900" alt="Inside {esc(c["name"])}, {esc(c["owner"])}’s shop on Mill Street" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async">'

# ------------------------------------------------------------------ one story
def act(c, k, a, last):
    go, go_t = (f'#scene-{k + 1}', 'Next scene') if not last else ('#ending', f'What {c["owner"]} says')
    wall = {'wall': WALL.get(c['shop'], '#e9e7e3')}
    if a['type'] == 'lab':
        s = sc.lab({'lab': a['lab'], 'slug': '', 'short': c['scenes'][k - 1]['t'], 'goal': a['goal'], 'win': a['win']}, wall, 'h3', go, go_t)
        return s.replace('The steps below work without it.', 'You can read on without it.')
    goal = a.get('q') or a.get('goal') or {'compare': 'Pull the line', 'film': 'Watch the sketch', 'adcard': 'Write Arjun’s ad', 'hours': 'Plan the afternoon'}[a['type']]
    extra = ''
    if a['type'] == 'choose': extra = '<noscript><ul>' + ''.join(f'<li><b>{esc(o["t"])}</b> {esc(o["say"])}</li>' for o in a['o']) + '</ul></noscript>'
    if a['type'] == 'tally': extra = '<noscript><p>These phrases need JavaScript to be tapped.</p></noscript>'
    return f'''<section class="lab cw cw-{a['type']}" data-case="{a['type']}" style="--ac:{wall['wall']};--wall:{wall['wall']}" aria-label="{esc(goal)}">
<div class="lab-top"><h3 class="lab-goal">{nb(goal)}</h3></div>
<div class="cw-s" data-stage>{extra}</div>
<p class="lab-say" role="status" aria-live="polite"></p>
<div class="lab-win" hidden>{TICK}<p class="lab-win-t"></p><a class="btn" href="{go}">{go_t}</a></div>
<script type="application/json">{js(a)}</script>
</section>'''
def scene(c, k, s, n):
    b = ''
    if s.get('chat'): b += '<ol class="msgs">' + ''.join(f'<li class="{"yo" if w == "You" else "th"}{"" if i and s["chat"][i - 1][0] == w else " nw"}"><b>{esc(w)}</b><span>{esc(t)}</span></li>' for i, (w, t) in enumerate(s['chat'])) + '</ol>'
    b += ''.join(f'<p>{sc.link(p)}</p>' for p in s.get('say', []))
    if s.get('notes'): b += '<ul class="nts">' + ''.join(f'<li>{esc(x)}</li>' for x in s['notes']) + '</ul>'
    if s.get('table'):
        h, *r = s['table']; b += '<div class="cs-tb"><table><thead><tr>' + ''.join(f'<th scope="col">{esc(x)}</th>' for x in h) + '</tr></thead><tbody>' + ''.join('<tr>' + f'<th scope="row">{esc(x[0])}</th>' + ''.join(f'<td>{esc(y)}</td>' for y in x[1:]) + '</tr>' for x in r) + '</tbody></table></div>'
    return f'''<section class="scx" id="scene-{k}" aria-labelledby="sc-{k}"><div class="scx-h"><p>Scene {k} of {n}</p><h2 id="sc-{k}">{nb(s['t'])}</h2></div><div class="scx-b">{b}</div>
{act(c, k, s['act'], k == n) if s.get('act') else ''}{f'<p class="scx-t">{sc.link(s["then"])}</p>' if s.get('then') else ''}</section>
'''
def tool(t): return f'<li><h3>{f"<a href={chr(34)}{esc(t[3])}{chr(34)} target=_blank rel=noopener>{esc(t[0])}</a>" if t[3] else esc(t[0])}</h3><p>{esc(t[1])}</p><small>{esc(t[2])}</small></li>'
def story(BL, c, cs, ts):
    url = f"/learn/{c['slug']}/"; S = c['scenes']; n = len(S); i = cs.index(c); nxt = cs[(i + 1) % len(cs)]; free = bool(c.get('open')); total = sum(len(t['lessons']) for t in ts)
    pt = c.get('partner'); pick = sum(1 for s in S if (s.get('act') or {}).get('type') == 'choose')
    paid = f'<p class="cs-paid">Made with <a href="{esc(pt["url"])}" rel="sponsored noopener" target="_blank">{esc(pt["name"])}</a>, who paid for this lesson. We tried the product ourselves, and we decide what we write.</p>' if pt else ''
    g = sc.gate(ts, 'case', 'Keep learning' if free else f'Go on with {c["owner"]}', f'Your Workshop pass opens every shop on Mill Street and the {total} lessons.')
    body1 = ''.join(scene(c, k + 1, s, n) for k, s in enumerate(S[:1])); body2 = ''.join(scene(c, k + 2, s, n) for k, s in enumerate(S[1:]))
    end = f'''<section class="scx cs-end" id="ending" data-end data-shop="{c['shop']}" data-who="{esc(c['owner'])}" data-name="{esc(c['name'])}" data-title="{esc(c['title'])}" aria-labelledby="h-end"><div class="scx-h"><p>A week later</p><h2 id="h-end">What {esc(c['owner'])} says</h2></div>
<div class="scx-b"><ol class="msgs"><li class="th nw"><b>{esc(c['owner'])}</b><span data-end-t>Make the {NUM.get(pick, pick).lower()} decisions in this story, and I’ll tell you how it went.</span></li></ol><p class="cs-score" data-score hidden></p></div>
<script type="application/json">{js(c['end'])}</script></section>
'''
    real = f'''<div class="scx cs-real" id="for-real"><div class="scx-h"><p>Now with your own product</p><h2>Do it for real</h2></div><div class="scx-b sl-prose">
<ol class="sl-steps">{''.join(f'<li>{sc.link(x)}</li>' for x in c['steps'])}</ol></div></div>
<section class="cs-pr" aria-labelledby="h-pr"><div class="cs-pr-h"><h2 id="h-pr">{esc(c['prompt'][0])}</h2><button type="button" class="bx" data-copy>Copy the prompt</button></div><pre tabindex="0">{esc(c['prompt'][1])}</pre><p>Replace everything in square brackets with your own words.</p></section>
<div class="scx"><div class="scx-h"><h2>If it goes wrong</h2></div><div class="scx-b"><dl class="sl-fix">{''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a, b in c['fix'])}</dl></div></div>
<section class="scx" aria-labelledby="h-q"><div class="scx-h"><h2 id="h-q">Three quick questions</h2></div><div class="scx-b qcheck"><div data-quiz><noscript>The quiz needs JavaScript.</noscript></div>
<script type="application/json" id="lessonQuiz">{js(c['quiz'])}</script></div></section>
'''
    meta = f'''<div class="cs-meta">{f'<p><b>{esc(c["note"])}</b></p>' if c.get('note') else ''}<h2>Sources</h2><ul>{''.join(f'<li><a href="{esc(u)}" rel="noopener" target="_blank">{esc(a)}</a></li>' for a, u in c['src'])}</ul>
<p>Mill Street, its shops and their numbers are invented. The tools are real, and so are the rules. {'' if pt else 'Nobody paid for this lesson. '}Written by NMX Labs, <time datetime="{c['date']}">{BL.human(c['date'])}</time>. {sc.AI} Tools change quickly, so a menu or a limit may have moved since. Spotted an error? Email <a href="mailto:nmxprojects@gmail.com">nmxprojects@gmail.com</a>.</p></div>
'''
    nav = f'<nav class="lesson-nav" aria-label="More shops"><a class="prev" href="{URL}"><small>Back to the street</small><b>Mill Street</b></a><a class="next" href="/learn/{nxt["slug"]}/"><small>Next door, {esc(nxt["name"])}</small><b>{esc(nxt["short"])}</b></a></nav>'
    dots = ''.join(f'<a href="#scene-{k + 1}" title="{esc(s["t"])}"><i></i><span class="sr">Scene {k + 1}: {esc(s["t"])}</span></a>' for k, s in enumerate(S))
    body = f'''<main class="shp wrap cs" style="--wall:{WALL.get(c['shop'], '#e9e7e3')};--g:{WALL.get(c['shop'], '#e9e7e3')}">
<article id="article" data-lesson="{c['slug']}" data-story="{pick}">
<header class="cs-h"><p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / <a href="{URL}">Mill Street</a> / {esc(c['name'])}</p>
<h1>{nb(c['title'])}</h1><div class="cs-hd"><p class="dek">{esc(c['dek'])}</p><div><a class="bx" href="#scene-1">Start with scene 1</a>{sc.social('this lesson')}</div></div>{paid}
<figure class="cs-pic">{inside(c, True)}</figure>
<dl class="pd-f cs-f"><div><dt>The client</dt><dd>{esc(c['owner'])}, {esc(c['role'])}</dd></div><div><dt>The tool</dt><dd>{esc(c['tool'])}</dd></div><div><dt>Time</dt><dd>{c['min']} minutes, {n} scenes</dd></div><div><dt>Level</dt><dd>{LV[c['level']]}</dd></div></dl></header>
<section class="pd-a"><h2 id="short">In short</h2><p class="sl-ans">{esc(c['ans'])}</p></section>
<nav class="csb" data-csb aria-label="Scenes"><p><b data-csb-n>Scene 1 of {n}</b> <span data-csb-t>{esc(S[0]['t'])}</span></p><div>{dots}</div></nav>
{body1}{'' if free else g}<div class="{'cs-all' if free else 'sl-in'}" id="practice"><p class="hi" data-hi hidden tabindex="-1"></p>
{body2}{end}<section class="cs-tl" aria-labelledby="h-tl"><h2 id="h-tl">What you need</h2><ul>{''.join(tool(t) for t in c['tools'])}</ul></section>
{real}{meta}{nav}
</div>{g if free else ''}</article>
{sc.comments('learn-' + c['slug'], 'Tried it with your own product? Tell us what happened. We read every comment and publish it after a quick check for spam.')}
</main>
'''
    ld = [{'@context': 'https://schema.org', '@type': ['Article', 'LearningResource'], 'headline': c['title'], 'name': c['title'], 'description': c['seo_desc'], 'abstract': c['ans'], 'url': SITE + url, 'mainEntityOfPage': SITE + url, 'image': share(c),
           'datePublished': c['date'], 'dateModified': c.get('modified', c['date']), 'inLanguage': 'en', 'isAccessibleForFree': free, 'educationalLevel': LV[c['level']], 'learningResourceType': ['Case study', 'Interactive exercise'], 'interactivityType': 'active', 'educationalUse': 'practice',
           'timeRequired': BL.iso_minutes(c['min']), 'teaches': c['short'], 'keywords': [t[0] for t in c['tools'] if t[3]] + ['AI marketing'], 'author': ORG, 'publisher': ORG, 'isPartOf': {'@type': 'Course', 'name': 'Mill Street', 'description': DESC, 'url': SITE + URL, 'provider': ORG}, 'citation': [u for a, u in c['src']]},
          sc.crumbs(('Home', '/'), ('Learn', '/learn/'), ('Mill Street', URL), (c['short'], url))]
    if not free: ld[0]['hasPart'] = {'@type': 'WebPageElement', 'isAccessibleForFree': False, 'cssSelector': ['.sl-in', '.pd-a', '.scx']}
    if pt: ld[0]['sponsor'] = {'@type': 'Organization', 'name': pt['name'], 'url': pt['url']}
    out(BL, f"learn/{c['slug']}/index.html", url, c['seo_title'], c['seo_desc'], body, ld, share(c), 'article')

def out(BL, p, url, title, desc, body, ld, img, og='website'):
    s = BL.page(url, title, desc, body, ld, '/learn/', img, extra_css=sc.CSS + CSS, extra_js='<script defer src="/assets/school.js"></script>\n' + sc.PASS + sc.JS + JS, og_type=og)
    BL.wr(p, s.replace('<html lang="en-IN">', '<html lang="en">', 1))

# ------------------------------------------------------------------ the street
DESC = 'A street of shops, and a real marketing job behind every door. Learn Muse, ChatGPT for Marketing, Pomelli, AI agents and more by helping somebody today.'
def row(cs, eager=False):
    return ''.join(f'''<li data-done="{c['slug']}"><a href="/learn/{c['slug']}/"><img src="{P('s-' + c['shop'])}" width="720" height="1200" alt="{esc(c['name'])}, a shop front in the evening" {'fetchpriority=high' if eager and i < 2 else 'loading=lazy' if not eager or i > 4 else ''} decoding="async"><span class="st-c"><b>{esc(c['short'])}</b><span>{esc(c['job'])}</span><small>{esc(c['tool'])}, {c['min']} min<i class="dn" aria-hidden="true">{TICK}</i></small></span></a></li>''' for i, c in enumerate(cs))
def street(cs, eager=False): return f'<div class="strt" data-street><ol data-tr tabindex="0" aria-label="The shops on Mill Street">{row(cs, eager)}</ol><button type="button" class="rnd rnd--l" data-by="-1" aria-label="Walk back" hidden>{ARR}</button><button type="button" class="rnd rnd--r" data-by="1" aria-label="Walk on">{ARR}</button></div>'
FAQ = [('How does a story work?', 'A shop owner has a problem. You read a short message, decide something, try something out on the page and see what follows. At the end the owner writes to you, and what you read depends on your decisions. After that come the real steps, a prompt to copy and three questions.'),
       ('Do I need the tools?', 'Not for the story. Everything you try out happens on the page. When you do it for real, you’ll need access to the tool, and each lesson says what to do if you don’t have it.'),
       ('Do I need to know anything about marketing?', 'No. The stories explain every term they use. If you’re new, start with Meera and her tea.'),
       ('How do I open the shops?', 'The first scene of every story is open to everybody. The rest opens with your Workshop pass. You get it with your email, name and phone number, and we don’t ask for payment details.'),
       ('Are the shops real?', 'No. The shops, the people and their numbers are invented so that we can make mistakes with them. The tools, the rules and the sources are real.'),
       ('Do brands pay for these lessons?', 'Nobody has paid for the stories you see here. If a brand ever pays for one, it will say so at the top of that lesson.')]
def hub(BL, cs, ts):
    tools = list(dict.fromkeys(c['tool'] for c in cs)); mins = sum(c['min'] for c in cs); half = (len(cs) + 1) // 2
    body = f'''<main class="shp ms">
<header class="wrap ms-h"><p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / Mill Street</p><h1>Mill Street</h1><div><p class="dek">{NUM.get(len(cs), len(cs))} shops, and behind every door is somebody with a marketing problem. Choose one, help out, and learn a current AI tool while you’re at it.</p><p class="lf-n" data-count-c data-n="{len(cs)}"><b class="num">0</b> of {len(cs)} helped</p></div></header>
{street(cs[:half], True)}
<div class="wrap"><h2 class="ms-s">The other side of the street</h2></div>
{street(cs[half:])}
<div class="wrap">
<section class="shx" aria-labelledby="h-w"><div class="shx-h"><h2 id="h-w">What do you want to learn?</h2>{sc.social('this street')}</div>
<ul class="ms-l">{''.join(f'<li><a href="/learn/{c["slug"]}/"><b>{esc(c["title"])}</b><span>{esc(c["dek"])}</span><small>{LV[c["level"]]}, {c["min"]} min</small></a></li>' for c in cs)}</ul></section>
{sc.gate(ts, 'mill-street', 'One pass opens every door', 'It takes your email, name and phone number. We don’t ask for payment details.')}
<section class="ms-b" aria-labelledby="h-b"><h2 id="h-b">Do you make a tool that belongs here?</h2><div><p>If a shop on Mill Street could use your product, write to us. We’ll try it first, and if it helps, we’ll work out a job that teaches people something. A paid lesson is always marked as one, and we decide what we write.</p><p><a class="bx" href="mailto:nmxprojects@gmail.com?subject=A%20shop%20on%20Mill%20Street">Write to us</a></p></div></section>
<section class="shq" aria-labelledby="h-faq"><h2 id="h-faq">Good to know</h2><div>{sc.small(FAQ)}</div></section>
</div>
{sc.comments('learn-mill-street', 'Which job should open next on Mill Street? We read every comment and publish it after a quick check for spam.', 'Who should move in next?').replace('class="comments', 'class="wrap comments', 1)}
</main>
'''
    mod = max(c.get('modified', c['date']) for c in cs)
    ld = [{'@context': 'https://schema.org', '@type': 'Course', 'name': 'Mill Street', 'description': DESC, 'url': SITE + URL, 'image': f'{SITE}/assets/cases/street-share.jpg', 'inLanguage': 'en', 'isAccessibleForFree': False, 'provider': ORG, 'dateModified': mod, 'teaches': tools,
           'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'Online', 'courseWorkload': BL.iso_minutes(mins)}, 'hasPart': [{'@type': 'LearningResource', 'name': c['title'], 'url': f"{SITE}/learn/{c['slug']}/"} for c in cs]},
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]},
          sc.crumbs(('Home', '/'), ('Learn', '/learn/'), ('Mill Street', URL))]
    out(BL, 'learn/mill-street/index.html', URL, 'Mill Street: learn AI marketing with real client jobs', DESC, body, ld, f'{SITE}/assets/cases/street-share.jpg')

# ------------------------------------------------------------------ its place on /learn/, in the sitemap, in llms.txt and on the page that lists everything
def band():
    cs = data(dt.datetime.now(sc.IST).date().isoformat()) if hasattr(sc, 'IST') else data(dt.date.today().isoformat())
    if not cs: return ''
    return CSS + f'''<section class="msb" id="mill-street" data-spy="street" aria-labelledby="h-ms"><div class="wrap msb-h"><h2 id="h-ms"><a href="{URL}">Mill Street</a></h2><div><p>Longer stories for marketing and creative work. {NUM.get(len(cs), len(cs))} shop owners need help today: with a viral trend, with a first AI agent, or because AI recommends the place next door. Choose a door.</p><a class="bx" href="{URL}">Walk down the street</a></div></div>
{street(cs)}</section>
''' + JS
def urls(today=None):
    cs = data(today); mod = lambda c: c.get('modified', c['date'])
    return ([(URL, max(map(mod, cs)))] + [(f"/learn/{c['slug']}/", mod(c)) for c in cs]) if cs else []
def llms(full=False):
    cs = data()
    if not cs: return ''
    s = f"## Mill Street: {len(cs)} longer lessons on AI in marketing\n\nEach one is a client story with decisions, practice pieces, prompts to copy and official sources. The shops are invented, the tools and rules are real. {SITE}{URL}\n\n"
    return s + (''.join(f"### {c['title']}\n{SITE}/learn/{c['slug']}/ ({LV[c['level']]}, {c['min']} minutes, tool: {c['tool']})\n\n{c['ans']}\n\n" for c in cs) if full else ''.join(f"- [{c['title']}]({SITE}/learn/{c['slug']}/): {c['seo_desc']}\n" for c in cs)) + '\n'
def listed(today):
    cs = data(today); return f'<h2>Mill Street</h2><ul><li><a href="{URL}">The whole street</a></li>' + ''.join(f'<li><a href="/learn/{c["slug"]}/">{esc(c["title"])}</a></li>' for c in cs) + '</ul>' if cs else ''
def build(BL, today):
    cs, ts = data(today), sc.data(today)
    if not cs or not ts: return
    for c in cs:
        try: story(BL, c, cs, ts)
        except Exception as e: print(f"::warning::Mill Street, {c['slug']}: {e}; skipped")
    hub(BL, cs, ts)
