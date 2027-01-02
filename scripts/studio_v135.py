#!/usr/bin/env python3
"""v135 (25 Dec 2026), v148: Learn as a 3D studio, and the premium courses.

hub()      /learn/: the Workshop, and the premium courses as a 3D house with twelve rooms (assets/studio.js, assets/house.js): ten courses, the library, the front desk.
course()   one page per premium course: what is in it, and the lessons once the visitor has a studio pass.
privacy()  adds the section on the studio pass to privacy-policy.html, once.

The lessons themselves are NOT here and must never be: this repository is public. They live in the Apps Script (Code-Blog-v50.gs),
which hands them out against a pass. scripts/premium_v135.json holds only names, summaries and minutes."""
import os, json, html, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
VER = '150'
esc = lambda s: html.escape(str(s), quote=True)

def data():
    p = os.path.join(ROOT, 'scripts', 'premium_v135.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []

KEY = '<svg class="i-key" viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="5" width="19" height="14" rx="2.6"/><path d="M6.5 9.4h4.2M6.5 15h7"/></svg>'
PRE = f'<span class="tag tag--pre">{KEY}Premium</span>'
FREE = '<span class="tag">Written</span>'
nb = lambda t: re.sub(r'(\w+-\w+)', r'<span style="white-space:nowrap">\1</span>', esc(t))   # a hyphenated word stays on one line
PIC = lambda room, alt, cls='', eager=False: (f'<img class="{cls}" src="/assets/studio/still-{room}.webp?v={VER}" srcset="/assets/studio/still-{room}-800.webp?v={VER} 800w, /assets/studio/still-{room}.webp?v={VER} 1600w" sizes="(max-width:900px) 100vw, 620px" '
                                              f'alt="{esc(alt)}" width="1600" height="900" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async">')
ALT = {'web': 'A blue studio room with a desk and a large screen; an orange chair stands half out of the web page on it', 'reel': 'A pink photo studio with a softbox, a paper backdrop and a phone filming a bottle on a white plinth',
       'talk': 'A yellow room with an interview chair, a microphone and a ring light; coloured blocks on a wall rail show a video timeline', 'agent': 'A green sorting room; a letter moves along a table towards a closed barrier',
       'build': 'An apricot workshop with a 3D printer, coloured filament and small printed objects on a shelf', 'brand': 'A lilac room; ten written pages hang on the wall, some with a green dot and some with a red one, and the word hi stands on a desk', 'cockpit': 'A light blue room with five large round gauges on the wall above a white desk; the middle needle stands in the red',
       'helper': 'A green shop with a teal counter, a bell, a laptop and rows of coloured tags on hooks', 'shoot': 'A red photo room; a bottle stands on a table in front of a paper backdrop, and twelve small product pictures hang on the wall', 'desk': 'A dark blue study with notes pinned to a cork board and joined by red thread, and a ladder with four numbered rungs',
       'front': 'A dark entrance hall with a light door, a wooden counter with a bell, and two large cards on the wall, one grey and one blue',
       'library': 'A reading room with a full bookcase, a red armchair and four large course books on a round table'}

def seg(items, attr, first=0):
    return ''.join(f'<button type="button" {attr}="{v}" aria-pressed="{"true" if i == first else "false"}">{t}</button>' for i, (v, t) in enumerate(items))

TOYS = {
 'web': '''<p class="toy-t">Pull the slider: the chair comes out of the page.</p>
<label class="rng"><span>Flat page</span><input type="range" min="0" max="100" value="0" data-toy="web" aria-label="Bring the chair out of the page"><span>3D page</span></label>
<div class="sw" role="group" aria-label="Chair colour"><button type="button" data-colour="#ff5a2c" aria-pressed="true" aria-label="Orange" style="--c:#ff5a2c"></button><button type="button" data-colour="#2b46b8" aria-pressed="false" aria-label="Blue" style="--c:#2b46b8"></button><button type="button" data-colour="#ffc530" aria-pressed="false" aria-label="Yellow" style="--c:#ffc530"></button><button type="button" data-colour="#7f9571" aria-pressed="false" aria-label="Sage green" style="--c:#7f9571"></button></div>''',
 'reel': '''<p class="toy-t" data-shot-note aria-live="polite">Take your four shots. You can also drag the phone around the bottle.</p>
<div class="shots">''' + ''.join(f'<button type="button" data-shot="{k}"><canvas width="108" height="160" aria-hidden="true"></canvas><span>{t}</span></button>' for k, t in (('wide', 'Wide'), ('close', 'Close'), ('low', 'Low'), ('top', 'Top'))) + '''</div>''',
 'talk': '''<p class="toy-t">Cut the pauses, then cover the cuts. Your video is now <b class="num" data-out="talk" aria-live="polite">0:52</b> long.</p>
<label class="rng"><span>Raw take</span><input type="range" min="0" max="100" value="0" data-toy="talk" aria-label="Cut the pauses"><span>Tight cut</span></label>
<div class="seg"><button type="button" data-cover aria-pressed="false">Cover the cuts with B-roll</button></div>''',
 'agent': '''<p class="toy-t" data-agent-note aria-live="polite">The agent is on its way with your first letter.</p>
<div class="seg"><button type="button" data-agent="yes" disabled>Yes, send it</button><button type="button" data-agent="no" disabled>No, send it back</button></div>
<label class="chk"><input type="checkbox" data-agent-ask checked><span>Ask me before anything goes out</span></label>''',
 'build': '''<p class="toy-t">Choose an object, or pull the slider to print it. <b class="num" data-out="build">55%</b></p>
<label class="rng"><span>Empty bed</span><input type="range" min="0" max="100" value="55" data-toy="build" aria-label="Print the object"><span>Finished</span></label>
<div class="seg" role="group" aria-label="Object">''' + seg((('vase', 'Vase'), ('stand', 'Headphone stand'), ('gear', 'Gear')), 'data-shape') + '</div>',
}

def pass_form(where, first='What’s your email address?'):
    """v143: the email first. Somebody we know is in at once; somebody new answers two more questions (name, phone), and the pass fills in on the way"""
    codes = ''.join(f'<option value="{c}">{t}</option>' for c, t in (('+91', 'India +91'), ('+971', 'UAE +971'), ('+1', 'USA, Canada +1'), ('+44', 'UK +44'), ('+61', 'Australia +61'), ('+65', 'Singapore +65'), ('+977', 'Nepal +977'), ('+880', 'Bangladesh +880'), ('+94', 'Sri Lanka +94'), ('+', 'Other')))
    return f'''<form class="spf" data-pass-form="{where}" novalidate>
<ol class="spf-dots" aria-hidden="true"><li class="on"></li><li></li><li></li><li></li></ol>
<div class="spf-s" data-s="0"><label for="spf-e-{where}">{first}</label><input id="spf-e-{where}" name="email" type="email" inputmode="email" autocomplete="email" maxlength="120" required aria-describedby="spf-m-{where}"><p class="spf-h">Been here before? The same address opens everything again.</p></div>
<div class="spf-s" data-s="1" hidden><label for="spf-c-{where}">Type the code from your inbox</label><input id="spf-c-{where}" class="spf-code" name="otp" type="text" inputmode="numeric" autocomplete="one-time-code" maxlength="8" placeholder="000000" aria-describedby="spf-m-{where}"><p class="spf-h">We’ve sent six digits to <b data-mail></b>. It can take a minute. <button type="button" data-resend disabled>Send a new code</button></p></div>
<div class="spf-s" data-s="2" hidden><label for="spf-n-{where}">What’s your name?</label><input id="spf-n-{where}" name="name" type="text" autocomplete="name" maxlength="60" required aria-describedby="spf-m-{where}"><p class="spf-h">We’ll print it on your pass.</p></div>
<div class="spf-s" data-s="3" hidden><label for="spf-p-{where}">And your phone number?</label><div class="spf-tel"><select name="code" aria-label="Country code">{codes}</select><input id="spf-p-{where}" name="phone" type="tel" inputmode="tel" autocomplete="tel-national" maxlength="18" required aria-describedby="spf-m-{where}"></div>
<label class="chk"><input type="checkbox" name="ok"><span>I’m 18 or older. NMX Labs may use my name, email and phone number to give me access to the lessons and courses. <a href="/privacy-policy.html#studio-pass" target="_blank" rel="noopener">What we do with them</a></span></label>
<label class="chk"><input type="checkbox" name="more"><span>You can also tell me about new courses and offers by email, call or WhatsApp. (Optional)</span></label></div>
<p class="spf-m" id="spf-m-{where}" role="status" aria-live="polite"></p>
<div class="spf-b"><button type="button" class="btn btn--ghost" data-back hidden>Back</button><button type="submit" class="btn" data-next>Next</button></div>
<noscript><p>Signing up needs JavaScript. You can also write to <a href="mailto:nmxprojects@gmail.com">nmxprojects@gmail.com</a>.</p></noscript>
</form>'''

def done_box(ps, here=''):
    rows = ''.join(f'<li><a href="/learn/{c["slug"]}/"{" aria-current=page" if c["slug"] == here else ""}>{esc(c["title"])}</a></li>' for c in ps)
    return f'<div class="spf-done" data-pass-done hidden tabindex="-1"><h3 data-pass-hello>Your pass is ready</h3><p data-pass-text>Every lesson is open.</p><ul>{rows}</ul>{prem_ask()}</div>'

def prem_ask():
    """v143: for somebody with a Workshop pass and no Premium pass yet"""
    return '<div class="prem-ask" data-prem-ask hidden><p>The premium courses open with the <b>Premium pass</b>. Share your Workshop pass, or finish five lessons.</p><p class="stp" data-stamps hidden></p><button type="button" class="btn" data-share>Share my pass</button></div>'

def card(kind, cls=''):
    """v146: the pass itself, matte with a velvet nap, in real time (assets/keys.js). The picture stands there until it's ready, and where 3D doesn't run. The name is engraved while somebody types it"""
    k = 'master' if kind == 'premium' else 'house'
    return f'<div class="psc-b{cls}" data-key3="{k}" aria-hidden="true"><img src="/assets/keys/{k}.webp?v={VER}" alt="" width="1000" height="760" decoding="async"></div>'

def studio_gate(where, h, p, first='What’s your email address?', id_='open'):
    """v144: the preview ends here. The pass fills the screen, and the rest of the page is there when somebody has one"""
    return f'''<section class="psc psc--s" id="{id_}" data-gate aria-labelledby="h-{id_}"><div class="psc-i"><div class="psc-v"><h2 id="h-{id_}">{h}</h2><p>{p}</p>{card('studio')}</div>
<div class="psc-f"><div data-pass-ask>{pass_form(where, first)}</div></div></div></section>
'''

def premium_gate(where, h, p, id_='open'):
    """v144: the same for the premium courses. Somebody without any pass begins with the email here, too; somebody with a studio pass chooses a way"""
    return f'''<section class="psc psc--p" id="{id_}" data-gate aria-labelledby="h-{id_}"><div class="psc-i"><div class="psc-v"><h2 id="h-{id_}">{h}</h2><p>{p}</p>{card('premium')}</div>
<div class="psc-f"><ol class="psc-w"><li><b>Finish {NEED_W} lessons</b><span>Any {NEED_W} from the Workshop, two to four minutes each. After the last one your grey pass turns blue by itself.</span></li><li><b>Or share your pass and skip ahead</b><span>On Instagram or LinkedIn, with NMX Labs tagged. When the first person comes through your link, Premium opens by itself.</span></li></ol>
<div data-pass-ask><p class="psc-k">Both ways begin with your Workshop pass.</p>{pass_form(where)}</div>
<div class="psc-n" data-prem-ask hidden><p class="psc-k" data-pass-hello>Your Workshop pass is ready.</p><p class="stp" data-stamps hidden></p><div class="psc-g"><button type="button" class="btn" data-share>Share my pass</button><a class="btn btn--ghost" href="/learn/#paths" data-next-lesson>Take the next lesson</a></div></div></div></div></section>
'''

NEED, NEED_W = 5, 'five'                                                  # so many finished lessons turn the pass blue (LEARN_NEED in Code-Blog)
WORD = {5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight', 9: 'Nine', 10: 'Ten', 11: 'Eleven', 12: 'Twelve'}
TOOL = {'claude': 'Claude', 'chatgpt': 'ChatGPT', 'video': 'Video and pictures', 'make': '3D'}
def tools(c): return ' and '.join(TOOL[t] for t in c.get('tags', []) if t in ('claude', 'chatgpt')) or TOOL.get((c.get('tags') or ['video'])[0], '')
def tile(c): return f'<li data-tags="{" ".join(c.get("tags", []))}"><a href="/learn/{c["slug"]}/">{PIC(c["room"], "")}<span class="pc-k">{PRE}<span>{esc(tools(c))}</span></span><h3>{esc(c["title"])}</h3><p>{esc(c["short"])}</p><small>{len(c["lessons"])} lessons, {c["min"]} minutes</small></a></li>'
def filters(ps):
    n = lambda k: sum(1 for c in ps if k in c.get('tags', []))
    return '<div class="pre-f" role="group" aria-label="Show courses for" data-pre-f><button type="button" data-tag="" aria-pressed="true">All ' + str(len(ps)) + '</button>' + ''.join(f'<button type="button" data-tag="{k}" aria-pressed="false">{t}</button>' for k, t in TOOL.items() if n(k) > 1) + '</div>\n'

def hub(BL, lessons, courses):
    """BL: the build_learn module"""
    ps = data(); fr = [c for c in courses if any(x['course'] == c['slug'] for x in lessons)]; n_free = len(lessons); n_pre = sum(len(c['lessons']) for c in ps)
    where = {c['room']: c for c in ps}; order = [x for x in PLAN if x in where or x in ('front', 'library')]
    steps = []
    for x in order:
        if x not in where: continue
        c = where[x]; toy = TOYS.get(x); ls = '<ol class="hs-ls">' + ''.join(f'<li><b>{esc(l["t"])}</b><span>{l["m"]} min</span></li>' for l in c['lessons']) + '</ol>'
        tb = '<div class="hs-tb" role="group" aria-label="Show"><button type="button" data-hs-tab="list" aria-pressed="true">The lessons</button><button type="button" data-hs-tab="try" aria-pressed="false">Play in the room</button></div>' if toy else ''
        steps.append(f'''<section class="hs-p" data-view="{x}" id="room-{x}" aria-labelledby="h-{x}" hidden><div class="hs-c">
<figure class="hs-pic">{PIC(x, ALT[x])}</figure>
<p class="hs-k"><b>{esc(tools(c))}</b><span>{len(c['lessons'])} lessons, {c['min']} minutes</span></p>
<h3 id="h-{x}">{esc(c['title'])}</h3>
<p class="hs-d">{esc(c['dek'])}</p>
{tb}<div data-hs-part="list">{ls}</div>{('<div class="toy" data-hs-part="try" hidden>' + toy + '</div>') if toy else ""}
<a class="btn" href="/learn/{c['slug']}/">Go to the course</a>
</div></section>''')
    books = [{'title': c['title'], 'tone': c.get('tone', 'y'), 'n': sum(1 for x in lessons if x['course'] == c['slug'])} for c in fr][:4]
    tabs = ''.join(f'<button type="button" role="tab" id="bk-{i}" aria-controls="bp-{i}" aria-selected="{"true" if i == 0 else "false"}" data-book class="bk bk--{c.get("tone", "y")}">{esc(c["title"])}</button>' for i, c in enumerate(fr[:4]))
    panels = ''.join(f'<div role="tabpanel" id="bp-{i}" aria-labelledby="bk-{i}" data-book-panel{"" if i == 0 else " hidden"}><p>{esc(c.get("desc", ""))}</p><a class="btn" href="/learn/{next(x["slug"] for x in lessons if x["course"] == c["slug"])}/">Start lesson 1</a></div>' for i, c in enumerate(fr[:4]))
    steps.append(f'''<section class="hs-p" data-view="library" id="room-library" aria-labelledby="h-library" hidden><div class="hs-c">
<figure class="hs-pic">{PIC('library', ALT['library'])}</figure>
<p class="hs-k"><b>To read</b><span>{n_free} lessons</span></p>
<h3 id="h-library">The library: four written courses</h3>
<div class="bks" role="tablist" aria-label="Written courses">{tabs}</div>
{panels}
</div></section>''')
    steps.append(f'''<section class="hs-p" data-view="front" id="room-front" aria-labelledby="h-front" hidden><div class="hs-c">
<figure class="hs-pic">{PIC('front', ALT['front'])}</figure>
<div class="prem-out"><p class="hs-k"><b>Front desk</b><span>Two passes, no payment</span></p><h3 id="h-front">Your pass opens the doors</h3>
<p class="hs-d">The grey pass opens the Workshop. When you’ve finished {NEED_W} lessons there, it turns blue and opens every room in this house. Don’t want the lessons? Share your pass, and it opens them, too.</p><p class="stp" data-stamps hidden></p>
<a class="btn" href="#pass">Get the Premium pass</a></div>
{done_box(ps)}
</div></section>''')
    short = {'web': '3D websites', 'reel': 'Reels and ads', 'talk': 'Talking heads', 'agent': 'Weekly agents', 'build': '3D objects', 'brand': 'Your brand voice', 'cockpit': 'Business cockpit', 'helper': 'ChatGPT plugin', 'shoot': 'Product shoot', 'desk': 'Research desk', 'library': 'The library', 'front': 'Front desk'}
    spot = lambda x: ';'.join(f'--{k}x:{v[x][0]}%;--{k}y:{v[x][1]}%' for k, v in SPOTS.items() if x in v)
    labels = ''.join(f'<a href="#room-{x}" data-label="{x}" data-tags="{" ".join(where[x].get("tags", [])) if x in where else ""}" style="{spot(x)}"{"" if x in where else " class=" + chr(34) + "hs-x" + chr(34)}>{short[x]}</a>' for x in order)
    ARR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{}"/></svg>'
    walk = f'''<div class="hs" data-studio data-inner data-v="{VER}" data-at="home">
<div class="hs-view"><div class="hs-box"><span class="hs-still"><img src="/assets/studio/house.webp?v={VER}" data-day="/assets/studio/house" alt="A cutaway model of a studio building with twelve furnished rooms, one for each course" loading="lazy" decoding="async"></span></div><canvas aria-hidden="true"></canvas><div class="hs-lb" role="group" aria-label="Rooms">{labels}</div>
<div class="hs-nv"><button type="button" data-hs-go="home">{ARR.format("M4 11.5L12 5l8 6.5M6.5 10v9h11v-9")}All rooms</button><span data-hs-now></span><button type="button" data-hs-go="-1" aria-label="Previous room">{ARR.format("M14.5 5.5L8 12l6.5 6.5")}</button><button type="button" data-hs-go="1" aria-label="Next room">{ARR.format("M9.5 5.5L16 12l-6.5 6.5")}</button></div></div>
<div class="hs-ps">{"".join(steps)}</div>{STILL}
<script type="application/json" data-courses>{json.dumps(books, ensure_ascii=False).replace('</', '<\\/')}</script>
</div>'''
    body = f'''<main class="learn3"><script>(function(m){{m.setAttribute('data-at',/^#(premium|premium-room|room-[a-z]+|pass)$/.test(location.hash)?'premium':'lessons')}})(document.currentScript.parentNode)</script>
%%TOP%%<div class="rm rm--l" data-rm="lessons" id="lessons-room">
%%PREVIEW%%{studio_gate('shop', 'This is your Workshop pass', f'It opens all %%N%% lessons, every shop on Mill Street and {n_free} lessons to read. We need your email, name and phone number for it, and no payment details.')}<div class="rm-more" data-more><p class="wrap hi hi--hub" data-hi hidden tabindex="-1"></p>
%%PATHS%%<div class="wrap all" id="all" data-spy="read">
<div class="learn-head learn-head--free" id="read"><div class="course-head"><h2>Lessons to read</h2><p>{n_free} written lessons on YouTube, brand identity, Meta ads and AI search, with a quiz each.</p></div>
<div class="progress-card" aria-live="polite"><p>Your progress</p><p class="big"><span class="num">0</span><span> of {n_free} lessons done</span></p><div class="bar" aria-hidden="true"><i></i></div><a class="btn" href="/learn/{lessons[0]['slug']}/">Start with lesson 1</a><p class="meta">{esc(lessons[0]['title'])}</p></div></div>
%%SECTIONS%%%%END%%</div></div></div>
<div class="rm rm--p" data-rm="premium" id="premium-room">
<section class="hz" id="premium" aria-labelledby="h-pre" data-spy="premium"><div class="hz-h"><h2 id="h-pre">{WORD.get(len(ps), len(ps))} courses under one roof</h2>{filters(ps)}<p>Every room is a complete course. Choose one and go in.</p></div>
{walk}</section>
{premium_gate('prem-hub', f'{WORD.get(len(ps), len(ps))} courses, one Premium pass', f'It opens all {len(ps)} courses with {n_pre} lessons. You don’t pay with money: you learn, or you share your pass.', 'pass')}</div>
</main>
'''
    desc = f'Learn by trying: {len(ps)} premium courses on Claude, ChatGPT, 3D websites, reels and AI agents, plus {n_free} written lessons.'
    crs = lambda c, u, open_, d: {'@type': 'Course', 'name': c['title'], 'description': d, 'url': SITE + u, 'isAccessibleForFree': open_, 'provider': {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/'}}
    items = [crs(c, f"/learn/{c['slug']}/", False, c['dek']) for c in ps] + [crs(c, f"/learn/{c['slug']}/", False, c.get('desc', '')) for c in fr]
    ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'NMX Labs courses', 'description': desc, 'url': SITE + '/learn/', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': x} for i, x in enumerate(items)]},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Learn', 'item': SITE + '/learn/'}]}]
    return body.replace('%%TOP%%', TOP0), desc, ld

TOP0 = '''<div class="wrap lt"><p class="crumbs"><a href="/">Home</a> / Learn</p><h1>Learn by making things</h1></div>
'''
def with_paths(sc, ts, body, ld):
    """v137: puts the free paths into the Learn page: the first line and buttons at the top, their section, and the structured data"""
    n = sum(len(t['lessons']) for t in ts); items, faq = sc.hub_ld(ts)
    body = body.replace(TOP0, sc.top(ts, data()).split('<template data-goals>')[0]).replace('%%PREVIEW%%', sc.preview(ts)).replace('%%N%%', str(n)).replace('%%PATHS%%', sc.hub(ts)).replace('%%END%%', sc.hub_end())
    desc = f"Learn design, video, content and AI tools by doing: {n} lessons on Photoshop, Premiere, Claude, ChatGPT, Higgsfield and HeyGen, practised on the page."
    L = items + [x['item'] for x in ld[0]['itemListElement']]; ld[0]['itemListElement'] = [{'@type': 'ListItem', 'position': i + 1, 'item': x} for i, x in enumerate(L)]; ld[0]['description'] = desc
    return body, desc, ld                                                   # v144: the questions stand behind the pass now, so they aren't in the structured data

# the still picture that stands there until the 3D is ready: tall or wide, day or evening, chosen before anything is drawn
# without 3D, and until it's there: a picture of the house. Four rooms next to each other, or three on a phone; by day or in the evening
STILL = ("<script>window.nmxStill=function(){var i=document.querySelector('.hs-still img'),t=document.documentElement.getAttribute('data-theme'),d=t?t==='dark':matchMedia('(prefers-color-scheme: dark)').matches;"
         "i.src=i.getAttribute('data-day')+(innerWidth<900?'-tall':'')+(d?'-eve':'')+'.webp?v=%s'};nmxStill()</script>" % VER)
PLAN = ['web', 'reel', 'talk', 'brand', 'agent', 'shoot', 'cockpit', 'build', 'front', 'helper', 'desk', 'library']      # the rooms, floor by floor (PLAN in the studio's source)
SPOTS = {"a": {"web": [14.95, 38.29], "reel": [39.68, 38.11], "talk": [62.6, 37.94], "brand": [83.91, 37.79], "agent": [15.25, 66.99], "shoot": [39.76, 65.73], "cockpit": [62.5, 64.57], "build": [83.65, 63.48], "helper": [39.85, 92.91], "front": [15.54, 95.21], "desk": [62.4, 90.78], "library": [83.4, 88.79]}, "b": {"web": [20.6, 30.12], "reel": [51.79, 30.21], "talk": [81.23, 30.31], "brand": [20.79, 51.78], "agent": [51.78, 51.26], "shoot": [81.04, 50.77], "cockpit": [20.97, 73.18], "build": [51.76, 72.05], "helper": [80.86, 70.99], "front": [21.16, 94.3], "desk": [51.75, 92.58], "library": [80.67, 90.96]}}# where the names stand in the picture: a = four in a row, b = three
HEAD = f'<link rel="stylesheet" href="/assets/studio.css?v={VER}">\n<link rel="stylesheet" href="/assets/house.css?v={VER}">\n'
PEEK = f'<link rel="stylesheet" href="/assets/peek.css?v={VER}">\n'
# v144: which pass is there, before anything is drawn (school_v137.GATE_JS does the same on its pages)
ROOM = f'<link rel="stylesheet" href="/assets/pass-room.css?v=168">\n'
SEEN = "<script>(function(d){var p=null;try{p=JSON.parse(localStorage.getItem('nmx-studio-pass')||'null')}catch(e){}if(!(p&&(p.t||p.l)))d.add('nopass');if(!(p&&p.t&&p.q!==0))d.add('noprem');if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)&&'IntersectionObserver'in window)d.add('mo')})(document.documentElement.classList)</script>\n"
def head_hub():
    return HEAD + '<noscript><style>.hs .toy,.hs-nv,.hs-tb{display:none!important}.learn3 .hs-p[hidden]{display:block!important}.hs-ps{position:static!important}</style></noscript>\n'
JS_PASS = f'<script defer src="/assets/pass-room.js?v=168"></script>\n<script defer src="/assets/learn-pass.js?v=168"></script>\n<script defer src="/assets/google-ask.js?v=169"></script>\n'
JS_HUB = f'<script defer src="/assets/house.js?v={VER}"></script>\n' + JS_PASS + f'<script defer src="/assets/peek.js?v={VER}"></script>\n' + '<script defer src="/assets/school.js"></script>\n<script defer src="/assets/likes.js"></script>\n'
JS_COURSE = '<script defer src="/assets/school.js"></script>\n' + JS_PASS + f'<link rel="stylesheet" href="/assets/labs.css?v={VER}">\n<script type="module" src="/assets/labs.js?v={VER}"></script>\n<script defer src="/assets/peek.js?v={VER}"></script>\n'

FAQ = [('How do I get in?', 'In two steps. Your Workshop pass takes your email, name and phone number and opens every lesson. The Premium pass opens the premium courses. You get it when you’ve finished five lessons, or when somebody comes through the Workshop pass you’ve shared on Instagram or LinkedIn. We don’t ask for payment details.'),
       ('Do I have to post about you?', 'No. Five finished lessons are enough. If you do share your pass, say what you really think. We look at whether somebody comes through your link, not at whether you like us.'),
       ('Will you call me?', 'Only if you tick the box that says we may. Without it, we use your number for your pass and nothing else.'),
       ('Can I open the courses on another device?', 'Yes. Type the same email address there. We send you a six-digit code, and everything you had is open again.'),
       ('How do I remove my details?', 'Use the link at the bottom of the email we sent you when you got your pass. It deletes your name, email and phone number from our list.'),
       ('How current are the lessons?', 'They were written in December 2026, with links to the official pages. AI tools change quickly, so check prices and plan limits on the makers’ own pages.')]

WALLS = {'web': '#c6cffa', 'reel': '#f6bccb', 'talk': '#ffd878', 'agent': '#c3d3bb', 'build': '#ffc4ab', 'brand': '#d9c9f3', 'cockpit': '#b9dcec', 'helper': '#bfe0cd', 'shoot': '#f3bfae', 'desk': '#bccde6'}
def course(BL, c, ps):
    url = f"/learn/{c['slug']}/"; k = len(c['lessons'])
    rows = ''.join(f'''<li data-l="{i}"><a href="#lesson-{i + 1}"><span class="n num" aria-hidden="true">{i + 1}</span><span class="pl-t"><b>{esc(l['t'])}</b><span>{esc(l['d'])}</span></span><span class="pl-m">{l['m']} min</span><span class="pl-i" aria-hidden="true">{KEY}</span></a></li>''' for i, l in enumerate(c['lessons']))
    others = ''.join(f'<li><a href="/learn/{o["slug"]}/">{PIC(o["room"], "")}<h3>{esc(o["title"])}</h3></a></li>' for o in sorted((o for o in ps if o['slug'] != c['slug']), key=lambda o: -len(set(o.get('tags', [])) & set(c.get('tags', []))))[:4])
    try: import peeks_v145 as pk; peek = pk.course(c, WALLS.get(c['room'], '#dfe3f4'))
    except Exception as e: peek = ''; print('preview skipped for ' + c['slug'] + ': ' + str(e))
    body = f'''<main class="wrap pcourse" data-course="{c['slug']}">
<header class="pc-head"><div>
<p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / {esc(c['title'])}</p>
<p class="st-k">{PRE}<span>{esc(tools(c))}, {k} lessons, {c['min']} minutes</span></p>
<h1>{nb(c['title'])}</h1><p class="dek">{esc(c['dek'])}</p>
<div class="st-cta"><a class="btn" href="#open" data-open-btn>Open this course</a>{f'<a class="btn btn--ghost" href="/learn/#room-{c["room"]}">Try it in 3D</a>' if c['room'] in TOYS else '<a class="btn btn--ghost" href="#h-less">See the lessons</a>'}</div></div>
<figure>{PIC(c['room'], ALT[c['room']], '', True)}</figure></header>
{peek}<div class="pc-grid"><div class="pc-main">
<section class="pc-facts"><h2>What it is</h2><dl><div><dt>What you’ll make</dt><dd>{esc(c['make'])}</dd></div><div><dt>What you need</dt><dd>{esc(c['need'])}</dd></div><div><dt>Who it’s for</dt><dd>{esc(c['who'])}</dd></div></dl></section>
<section aria-labelledby="h-less" data-list><h2 id="h-less">The lessons</h2><ol class="pl">{rows}</ol></section>
<article class="reader prose" data-reader hidden tabindex="-1" aria-live="polite"></article>
</div></div>
{premium_gate('course', 'The Premium pass opens this course', f'All {k} lessons with every prompt, and the {len(ps) - 1} other courses, too. You don’t pay with money: you learn, or you share your pass.')}<div class="pc-grid"><div class="pc-main">
<section class="course-faq"><h2>Questions</h2>{''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in FAQ)}</section>
<p class="notes-meta">Written by NMX Labs. AI tools help us with research and first drafts. We check the facts against their sources before anything goes live. Spotted an error? Email <a href="mailto:nmxprojects@gmail.com">nmxprojects@gmail.com</a>.</p>
</div></div>
<section class="pre-list pre-list--more" aria-labelledby="h-more"><h2 id="h-more">More premium courses</h2><ul class="pre-cards pre-cards--4">{others}</ul></section>
</main>
'''
    ld = [{'@context': 'https://schema.org', '@type': 'Course', 'name': c['title'], 'description': c['dek'], 'url': SITE + url, 'inLanguage': 'en', 'isAccessibleForFree': False, 'educationalLevel': 'Beginner', 'timeRequired': BL.iso_minutes(c['min']),
           'provider': {'@type': 'Organization', 'name': 'NMX Labs', 'sameAs': SITE + '/', 'url': SITE + '/'}, 'image': f'{SITE}/assets/studio/still-{c["room"]}.jpg', 'datePublished': '2026-12-25' if c['room'] in TOYS else '2026-12-28',
           'hasCourseInstance': [{'@type': 'CourseInstance', 'courseMode': 'Online', 'courseWorkload': BL.iso_minutes(c['min'])}],
           'syllabusSections': [{'@type': 'Syllabus', 'name': l['t'], 'description': l['d'], 'timeRequired': BL.iso_minutes(l['m'])} for l in c['lessons']]},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Learn', 'item': SITE + '/learn/'}, {'@type': 'ListItem', 'position': 3, 'name': c['title'], 'item': SITE + url}]},
          ][:2]
    BL.wr(f"learn/{c['slug']}/index.html", BL.page(url, f"{c['title']} | NMX Labs", c['dek'] if len(c['dek']) <= 158 else c['dek'][:c['dek'][:158].rfind('. ') + 1] or c['short'], body, ld, '/learn/', f'{SITE}/assets/studio/still-{c["room"]}.jpg', extra_css=HEAD + ROOM + PEEK + SEEN, extra_js=JS_COURSE))

def courses(BL, today):
    ps = data()
    for c in ps: course(BL, c, ps)
    try: import passes_v143 as pp; import school_v137 as sc; pp.page(BL, ps, sc.data(today))                         # v143: the Premium pass
    except Exception as e: print('Premium pass page skipped: ' + str(e))
    return ps

def urls(): return [(f"/learn/{c['slug']}/", '2026-12-28') for c in data()] + ([('/learn/premium-pass/', '2026-12-28')] if data() else [])

SECTION = '''<h2 id="studio-pass">Workshop pass and Premium pass for the lessons and courses</h2>
<p>To open the lessons and premium courses in <a href="/learn/">Learn</a> we ask for your name, email address and phone number. This is your Workshop pass (until 28 December 2026 we called it the studio pass). We store the details with the date, the page you signed up on and what you agreed to, in our private, access-controlled database (a Google Sheet in our own Google account). Before that we check your address with a six-digit code by email. The code works for ten minutes and is gone after that. We use your details to give you access and to send you one email with your personal link. The courses you open and the lessons you finish are counted against your pass, so we know which lessons are useful. If you type the same email address on another device, we send you a new code, and everything opens there. Without the code nobody gets in with your address.</p>
<p>For the Premium pass, which opens the premium courses, there are two ways. When you’ve finished five lessons, it comes by itself: we count the lessons you finish against your pass, and that’s all we need for it. The other way is to share your Workshop pass on Instagram or LinkedIn. Your pass has its own ID, which stands in the link you share. In our database the ID belongs to your entry; your name and your email address are never in the link. When somebody opens the link, we count that it was opened and whether they came from Instagram, LinkedIn or somewhere else. We keep nothing else about that visit, and their browser remembers the ID so that they’re counted once. If they sign up for a pass of their own, we note that they came through your link. Instagram shows us public posts that tag our account; we read their caption to find the ID in it. If you send us the link to your post, we store it with your entry and may open it once to see that it tags us. You can take the post down whenever you like.</p>
<p>We send you news about courses and offers, by email, call or WhatsApp, only if you ticked the second box. It’s never required. We don’t sell your details or pass them on to advertisers.</p>
<p>The passes are for people aged 18 and over. The email with your link also has a link that deletes your details at once; you can also write to <a href="mailto:nmxprojects@gmail.com">nmxprojects@gmail.com</a>. If you don’t open a course for 24 months, we delete your details ourselves. Your browser keeps your pass, your name and the last two digits of your number, so you don’t have to sign up again on the same device. If you save your pass as a picture, the picture is made on your own device. If our pass desk can’t be reached when you sign up, we file your details with our enquiries, and your browser keeps what you typed until the pass is made.</p>
'''
def privacy(wr=None):
    p = os.path.join(ROOT, 'privacy-policy.html')
    if not os.path.exists(p): return False
    s = open(p, encoding='utf-8').read(); mark = '<h2>6. AMP versions of blog posts</h2>'
    if mark not in s or SECTION in s: return False
    if 'id="studio-pass"' in s: s = re.sub(r'<h2 id="studio-pass">.*?(?=<h2>6\. AMP)', lambda m: SECTION, s, count=1, flags=re.S)          # v138: the pass opens the lessons too
    else: s = s.replace(mark, SECTION + mark, 1)
    s = re.sub(r'(Last updated:?\s*)(\d{1,2} \w+ \d{4})', r'\g<1>29 December 2026', s, count=1); open(p, 'w', encoding='utf-8').write(s); return True
