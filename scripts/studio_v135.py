#!/usr/bin/env python3
"""v135 (25 Dec 2026): Learn as a 3D studio, and the premium courses.

hub()      the new /learn/: a 3D building with six rooms (assets/studio.js). Five rooms are premium courses, the sixth holds the written ones.
course()   one page per premium course: what is in it, and the lessons once the visitor has a studio pass.
privacy()  adds the section on the studio pass to privacy-policy.html, once.

The lessons themselves are NOT here and must never be: this repository is public. They live in the Apps Script (Code-Blog-v50.gs),
which hands them out against a pass. scripts/premium_v135.json holds only names, summaries and minutes."""
import os, json, html, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
VER = '144'
esc = lambda s: html.escape(str(s), quote=True)

def data():
    p = os.path.join(ROOT, 'scripts', 'premium_v135.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []

KEY = '<svg class="i-key" viewBox="0 0 24 24" aria-hidden="true"><circle cx="8" cy="12" r="4.2"/><path d="M12.2 12H21v3.4M17 12v2.6"/></svg>'
PRE = f'<span class="tag tag--pre">{KEY}Premium</span>'
FREE = '<span class="tag">Written</span>'
nb = lambda t: re.sub(r'(\w+-\w+)', r'<span style="white-space:nowrap">\1</span>', esc(t))   # a hyphenated word stays on one line
PIC = lambda room, alt, cls='', eager=False: (f'<img class="{cls}" src="/assets/studio/still-{room}.webp?v={VER}" srcset="/assets/studio/still-{room}-800.webp?v={VER} 800w, /assets/studio/still-{room}.webp?v={VER} 1600w" sizes="(max-width:900px) 100vw, 620px" '
                                              f'alt="{esc(alt)}" width="1600" height="900" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async">')
ALT = {'web': 'A blue studio room with a desk and a large screen; an orange chair stands half out of the web page on it', 'reel': 'A pink photo studio with a softbox, a paper backdrop and a phone filming a bottle on a white plinth',
       'talk': 'A yellow room with an interview chair, a microphone and a ring light; coloured blocks on a wall rail show a video timeline', 'agent': 'A green sorting room; a letter moves along a table towards a closed barrier',
       'build': 'An apricot workshop with a 3D printer, coloured filament and small printed objects on a shelf', 'library': 'A reading room with a full bookcase, a red armchair and four large course books on a round table'}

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
<div class="spf-s" data-s="2" hidden><label for="spf-n-{where}">What’s your name?</label><input id="spf-n-{where}" name="name" type="text" autocomplete="name" maxlength="60" required aria-describedby="spf-m-{where}"><p class="spf-h">It goes on your pass.</p></div>
<div class="spf-s" data-s="3" hidden><label for="spf-p-{where}">And your phone number?</label><div class="spf-tel"><select name="code" aria-label="Country code">{codes}</select><input id="spf-p-{where}" name="phone" type="tel" inputmode="tel" autocomplete="tel-national" maxlength="18" required aria-describedby="spf-m-{where}"></div>
<label class="chk"><input type="checkbox" name="ok"><span>I’m 18 or older. NMX Labs may use my name, email and phone number to give me access to the lessons and courses. <a href="/privacy-policy.html#studio-pass" target="_blank" rel="noopener">What we do with them</a></span></label>
<label class="chk"><input type="checkbox" name="more"><span>You can also tell me about new courses and offers by email, call or WhatsApp. (Optional)</span></label></div>
<input class="spf-x" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<p class="spf-m" id="spf-m-{where}" role="status" aria-live="polite"></p>
<div class="spf-b"><button type="button" class="btn btn--ghost" data-back hidden>Back</button><button type="submit" class="btn" data-next>Next</button></div>
<noscript><p>Signing up needs JavaScript. You can also write to <a href="mailto:nmxprojects@gmail.com">nmxprojects@gmail.com</a>.</p></noscript>
</form>'''

def done_box(ps, here=''):
    rows = ''.join(f'<li><a href="/learn/{c["slug"]}/"{" aria-current=page" if c["slug"] == here else ""}>{esc(c["title"])}</a></li>' for c in ps)
    return f'<div class="spf-done" data-pass-done hidden tabindex="-1"><h3 data-pass-hello>Your pass is ready</h3><p data-pass-text>Every lesson is open.</p><ul>{rows}</ul>{prem_ask()}</div>'

def prem_ask():
    """v143: for somebody with a studio pass and no Premium pass yet"""
    return '<div class="prem-ask" data-prem-ask hidden><p>The premium courses open with a <b>Premium pass</b>. You get it by bringing two people to Learn, or by showing us something you made.</p><a class="btn" href="/learn/premium-pass/">Get the Premium pass</a></div>'

def card(kind, cls=''):
    """v144: the pass itself, blue for the lessons and yellow for the premium courses. The name fills in while somebody types it (assets/pass-room.js)"""
    y = kind == 'premium'
    return f'<div class="psc-b{cls}" aria-hidden="true"><div class="psc-c{" psc-c--y" if y else ""}" data-psc-card><img src="/assets/nmx-logo{"" if y else "-white"}.png" alt="" width="75" height="28"><b data-psc-name>Your name</b><span>{"Premium pass" if y else "Studio pass"}</span></div></div>'

def studio_gate(where, h, p, first='What’s your email address?', id_='open'):
    """v144: the preview ends here. The pass fills the screen, and the rest of the page is there when somebody has one"""
    return f'''<section class="psc psc--s" id="{id_}" data-gate aria-labelledby="h-{id_}"><div class="psc-i"><div class="psc-v"><h2 id="h-{id_}">{h}</h2><p>{p}</p>{card('studio')}</div>
<div class="psc-f"><div data-pass-ask>{pass_form(where, first)}</div></div></div></section>
'''

def premium_gate(where, h, p, id_='open'):
    """v144: the same for the premium courses. Somebody without any pass begins with the email here, too; somebody with a studio pass chooses a way"""
    return f'''<section class="psc psc--p" id="{id_}" data-gate aria-labelledby="h-{id_}"><div class="psc-i"><div class="psc-v"><h2 id="h-{id_}">{h}</h2><p>{p}</p>{card('premium')}</div>
<div class="psc-f"><ol class="psc-w"><li><b>Bring two people</b><span>Send them your link. When both have finished a lesson, Premium opens by itself.</span></li><li><b>Or show what you made</b><span>A picture or a link, and two or three sentences about it.</span></li></ol>
<div data-pass-ask><p class="psc-k">Both ways begin with your studio pass.</p>{pass_form(where)}</div>
<div class="psc-n" data-prem-ask hidden><p class="psc-k" data-pass-hello>Your studio pass is ready.</p><a class="btn" href="/learn/premium-pass/#earn">Choose your way</a></div></div></div></section>
'''

def hub(BL, lessons, courses):
    """BL: the build_learn module"""
    ps = data(); fr = [c for c in courses if any(x['course'] == c['slug'] for x in lessons)]; n_free = len(lessons); n_pre = sum(len(c['lessons']) for c in ps)
    steps = []
    for c in ps:
        steps.append(f'''<section class="st-step" data-view="{c['room']}" id="room-{c['room']}" aria-labelledby="h-{c['room']}"><div class="st-card">
<figure class="st-pic">{PIC(c['room'], ALT[c['room']])}</figure>
<p class="st-k">{PRE}<span>{len(c['lessons'])} lessons, {c['min']} minutes</span></p>
<h2 id="h-{c['room']}"><a href="/learn/{c['slug']}/">{esc(c['title'])}</a></h2>
<p class="st-d">{esc(c['dek'])}</p>
<div class="toy">{TOYS[c['room']]}</div>
<a class="btn" href="/learn/{c['slug']}/">See the lessons</a>
</div></section>''')
    books = [{'title': c['title'], 'tone': c.get('tone', 'y'), 'n': sum(1 for x in lessons if x['course'] == c['slug'])} for c in fr][:4]
    tabs = ''.join(f'<button type="button" role="tab" id="bk-{i}" aria-controls="bp-{i}" aria-selected="{"true" if i == 0 else "false"}" data-book class="bk bk--{c.get("tone", "y")}">{esc(c["title"])}</button>' for i, c in enumerate(fr[:4]))
    panels = ''.join(f'<div role="tabpanel" id="bp-{i}" aria-labelledby="bk-{i}" data-book-panel{"" if i == 0 else " hidden"}><p>{esc(c.get("desc", ""))}</p><a class="btn" href="/learn/{next(x["slug"] for x in lessons if x["course"] == c["slug"])}/">Start lesson 1</a></div>' for i, c in enumerate(fr[:4]))
    steps.append(f'''<section class="st-step" data-view="library" id="room-library" aria-labelledby="h-library"><div class="st-card">
<figure class="st-pic">{PIC('library', ALT['library'])}</figure>
<p class="st-k">{FREE}<span>{n_free} lessons to read</span></p>
<h2 id="h-library">The library: four written courses</h2>
<div class="bks" role="tablist" aria-label="Written courses">{tabs}</div>
{panels}
</div></section>''')
    names = [(c['room'], c['title'], True) for c in ps] + [('library', 'Four written courses', False)]
    shorts = {'web': '3D websites', 'reel': 'Reels and ads', 'talk': 'Talking-head shorts', 'agent': 'Agents', 'build': '3D Builds', 'library': 'The library'}
    labels = ''.join(f'<a href="#room-{r}" data-label="{r}">{KEY if p else ""}{shorts[r]}</a>' for r, t, p in names)
    rail = ''.join(f'<a href="#room-{r}" data-rail="{r}" class="rl rl--{r}"><span>{shorts[r]}</span></a>' for r, t, p in names)
    walk = f'''<div class="studio" data-studio data-inner data-v="{VER}" data-at="home">
<div class="st-view"><div class="st-still" role="img" aria-label="A cutaway model of a studio building with six furnished rooms"></div><canvas aria-hidden="true"></canvas><div class="st-labels">{labels}</div>
<nav class="st-rail" aria-label="Rooms">{rail}<a href="#room-gate" data-rail="gate" class="rl rl--gate"><span>Your courses</span></a></nav></div>
<div class="st-steps">
<section class="st-step st-step--home" data-view="home"><header class="st-hero">
<h2 class="st-h" id="walk">Walk through the studio</h2>
<p>Every premium course has a room. Scroll into the first one, drag to look around, and try what’s on the desk.</p>
<div class="st-cta prem-out"><a class="btn" href="#pass">Get the Premium pass</a></div>
</header></section>{STILL}
{''.join(steps)}
<section class="st-step st-step--gate" data-view="gate" id="room-gate" aria-label="Your courses"><div class="st-card">{done_box(ps)}
</div></section>
</div>
<script type="application/json" data-courses>{json.dumps(books, ensure_ascii=False).replace('</', '<\\/')}</script>
</div>'''
    body = f'''<main class="learn3"><script>(function(m){{m.setAttribute('data-at',/^#(premium|premium-room|walk|room-[a-z]+|pass)$/.test(location.hash)?'premium':'lessons')}})(document.currentScript.parentNode)</script>
%%TOP%%<div class="rm rm--l" data-rm="lessons" id="lessons-room">
%%PREVIEW%%{studio_gate('shop', 'The rest opens with your studio pass', f'That was the preview. The pass opens all %%N%% short lessons, every shop on Mill Street and {n_free} lessons to read. It takes your email, name and phone number, and no payment details.')}<div class="rm-more" data-more><p class="wrap hi hi--hub" data-hi hidden tabindex="-1"></p>
%%PATHS%%<div class="wrap all" id="all" data-spy="read">
<div class="learn-head learn-head--free" id="read"><div class="course-head"><h2>Lessons to read</h2><p>{n_free} written lessons on YouTube, brand identity, Meta ads and AI search, with a quiz each.</p></div>
<div class="progress-card" aria-live="polite"><p>Your progress</p><p class="big"><span class="num">0</span><span> of {n_free} lessons done</span></p><div class="bar" aria-hidden="true"><i></i></div><a class="btn" href="/learn/{lessons[0]['slug']}/">Start with lesson 1</a><p class="meta">{esc(lessons[0]['title'])}</p></div></div>
%%SECTIONS%%%%END%%</div></div></div>
<div class="rm rm--p" data-rm="premium" id="premium-room">
<section class="pz all" id="premium" aria-labelledby="h-pre" data-spy="premium"><div class="wrap"><div class="pre-list"><div class="pz-h"><h2 id="h-pre">Premium courses</h2><p>Five complete courses. In each one you finish something real, like a 3D page, a product ad or a week of work that prepares itself. Prompts to copy are included.</p></div>
<ul class="pre-cards">{''.join(f'<li><a href="/learn/{c["slug"]}/">{PIC(c["room"], "")}<span class="pc-k">{PRE}<span>{len(c["lessons"])} lessons, {c["min"]} min</span></span><h3>{esc(c["title"])}</h3><p>{esc(c["short"])}</p></a></li>' for c in ps)}</ul></div></div></section>
{walk}
{premium_gate('prem-hub', 'Four more rooms, one Premium pass', f'That was the first room. The pass opens all five courses with {n_pre} lessons. You don’t pay with money: there are two ways to earn it.', 'pass')}</div>
</main>
'''
    desc = f'Walk through a 3D studio and learn by trying: five premium courses on 3D websites, reels, talking-head shorts, AI agents and 3D Builds, plus {n_free} written lessons.'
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
STILL = ("<script>window.nmxStill=function(){var R=document.querySelector('[data-studio]'),v=R.querySelector('.st-view'),h=R.querySelector('.st-hero'),b=v.getBoundingClientRect(),t=document.documentElement.getAttribute('data-theme'),d=t?t==='dark':matchMedia('(prefers-color-scheme: dark)').matches;"
         "R.style.setProperty('--top','0px');R.style.setProperty('--hb',Math.round(h.getBoundingClientRect().bottom-R.getBoundingClientRect().top)+'px');"
         "R.querySelector('.st-still').style.backgroundImage='url(/assets/studio/still-home'+(innerWidth/innerHeight<.92?'-tall':'')+(d?'-eve':'')+'.webp?v=%s)'};nmxStill()</script>" % VER)
HEAD = f'<link rel="stylesheet" href="/assets/studio.css?v={VER}">\n'
# v144: which pass is there, before anything is drawn (school_v137.GATE_JS does the same on its pages)
ROOM = f'<link rel="stylesheet" href="/assets/pass-room.css?v={VER}">\n'
SEEN = "<script>(function(d){var p=null;try{p=JSON.parse(localStorage.getItem('nmx-studio-pass')||'null')}catch(e){}if(!(p&&(p.t||p.l)))d.add('nopass');if(!(p&&p.t&&p.q!==0))d.add('noprem');if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)&&'IntersectionObserver'in window)d.add('mo')})(document.documentElement.classList)</script>\n"
def head_hub():
    return HEAD + '<noscript><style>.st-view,.st-rail,.toy{display:none}.st-steps{margin-top:0!important}.st-step{min-height:0!important}.st-pic{display:block!important}</style></noscript>\n'
JS_PASS = f'<script defer src="/assets/pass-room.js?v={VER}"></script>\n<script defer src="/assets/learn-pass.js?v={VER}"></script>\n'
JS_HUB = JS_PASS + '<script defer src="/assets/school.js"></script>\n<script defer src="/assets/likes.js"></script>\n'
JS_COURSE = '<script defer src="/assets/school.js"></script>\n' + JS_PASS

FAQ = [('How do I get in?', 'In two steps. Your studio pass takes your email, name and phone number and opens every lesson. The Premium pass opens the five premium courses. You get it when two people you invited have finished a lesson, or when you show us something you made with one. We don’t ask for payment details.'),
       ('Do I have to post about you?', 'No. A public post, a like or a tag is never needed. If you’ve posted your work anyway, you can send us the link.'),
       ('Will you call me?', 'Only if you tick the box that says we may. Without it, we use your number for your pass and nothing else.'),
       ('Can I open the courses on another device?', 'Yes. Type the same email address there. We send you a six-digit code, and everything you had is open again.'),
       ('How do I remove my details?', 'Use the link at the bottom of the email we sent you when you got your pass. It deletes your name, email and phone number from our list.'),
       ('How current are the lessons?', 'They were written in December 2026, with links to the official pages. AI tools change quickly, so check prices and plan limits on the makers’ own pages.')]

def course(BL, c, ps):
    url = f"/learn/{c['slug']}/"; k = len(c['lessons'])
    rows = ''.join(f'''<li data-l="{i}"><a href="#lesson-{i + 1}"><span class="n num" aria-hidden="true">{i + 1}</span><span class="pl-t"><b>{esc(l['t'])}</b><span>{esc(l['d'])}</span></span><span class="pl-m">{l['m']} min</span><span class="pl-i" aria-hidden="true">{KEY}</span></a></li>''' for i, l in enumerate(c['lessons']))
    others = ''.join(f'<li><a href="/learn/{o["slug"]}/">{PIC(o["room"], "")}<h3>{esc(o["title"])}</h3></a></li>' for o in ps if o['slug'] != c['slug'])
    body = f'''<main class="wrap pcourse" data-course="{c['slug']}">
<header class="pc-head"><div>
<p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / {esc(c['title'])}</p>
<p class="st-k">{PRE}<span>{k} lessons, {c['min']} minutes</span></p>
<h1>{nb(c['title'])}</h1><p class="dek">{esc(c['dek'])}</p>
<div class="st-cta"><a class="btn" href="#open" data-open-btn>Open this course</a><a class="btn btn--ghost" href="/learn/#room-{c['room']}">Try it in 3D</a></div></div>
<figure>{PIC(c['room'], ALT[c['room']], '', True)}</figure></header>
<div class="pc-grid"><div class="pc-main">
<section class="pc-facts"><h2>What it is</h2><dl><div><dt>What you’ll make</dt><dd>{esc(c['make'])}</dd></div><div><dt>What you need</dt><dd>{esc(c['need'])}</dd></div><div><dt>Who it’s for</dt><dd>{esc(c['who'])}</dd></div></dl></section>
<section aria-labelledby="h-less" data-list><h2 id="h-less">The lessons</h2><ol class="pl">{rows}</ol></section>
<article class="reader prose" data-reader hidden tabindex="-1" aria-live="polite"></article>
</div></div>
{premium_gate('course', f'{["", "One more lesson", "Two more lessons", "Three more lessons", "Four more lessons"][k - 2]}, and all the texts', f'You’ve seen what the course is about. The Premium pass opens its {k} lessons with every prompt, and the four other courses, too. You don’t pay with money: there are two ways to earn it.')}<div class="pc-grid"><div class="pc-main">
<section class="course-faq"><h2>Questions</h2>{''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in FAQ)}</section>
<p class="notes-meta">Written by NMX Labs. AI tools help us with research and first drafts. We check the facts against their sources before anything goes live. Spotted an error? Email <a href="mailto:nmxprojects@gmail.com">nmxprojects@gmail.com</a>.</p>
</div></div>
<section class="pre-list pre-list--more" aria-labelledby="h-more"><h2 id="h-more">The other rooms</h2><ul class="pre-cards pre-cards--4">{others}</ul></section>
</main>
'''
    ld = [{'@context': 'https://schema.org', '@type': 'Course', 'name': c['title'], 'description': c['dek'], 'url': SITE + url, 'inLanguage': 'en', 'isAccessibleForFree': False, 'educationalLevel': 'Beginner', 'timeRequired': BL.iso_minutes(c['min']),
           'provider': {'@type': 'Organization', 'name': 'NMX Labs', 'sameAs': SITE + '/', 'url': SITE + '/'}, 'image': f'{SITE}/assets/studio/still-{c["room"]}.jpg', 'datePublished': '2026-12-25',
           'hasCourseInstance': [{'@type': 'CourseInstance', 'courseMode': 'Online', 'courseWorkload': BL.iso_minutes(c['min'])}],
           'syllabusSections': [{'@type': 'Syllabus', 'name': l['t'], 'description': l['d'], 'timeRequired': BL.iso_minutes(l['m'])} for l in c['lessons']]},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Learn', 'item': SITE + '/learn/'}, {'@type': 'ListItem', 'position': 3, 'name': c['title'], 'item': SITE + url}]},
          ][:2]
    BL.wr(f"learn/{c['slug']}/index.html", BL.page(url, f"{c['title']} | NMX Labs", c['dek'] if len(c['dek']) <= 158 else c['dek'][:c['dek'][:158].rfind('. ') + 1] or c['short'], body, ld, '/learn/', f'{SITE}/assets/studio/still-{c["room"]}.jpg', extra_css=HEAD + ROOM + SEEN, extra_js=JS_COURSE))

def courses(BL, today):
    ps = data()
    for c in ps: course(BL, c, ps)
    try: import passes_v143 as pp; pp.page(BL, ps)                         # v143: the Premium pass
    except Exception as e: print('Premium pass page skipped: ' + str(e))
    return ps

def urls(): return [(f"/learn/{c['slug']}/", '2026-12-28') for c in data()] + ([('/learn/premium-pass/', '2026-12-28')] if data() else [])

SECTION = '''<h2 id="studio-pass">Studio pass and Premium pass for the lessons and courses</h2>
<p>To open the lessons and premium courses in <a href="/learn/">Learn</a> we ask for your name, email address and phone number. We store them with the date, the page you signed up on and what you agreed to, in our private, access-controlled database (a Google Sheet in our own Google account). Before that we check your address with a six-digit code by email. The code works for ten minutes and is gone after that. We use your details to give you access and to send you one email with your personal link. The courses you open and the lessons you finish are counted against your pass, so we know which lessons are useful. If you type the same email address on another device, we send you a new code, and everything opens there. Without the code nobody gets into your pass.</p>
<p>For the Premium pass there are two ways. If you invite people, you get a personal link. We note who came through it, and we show you only how many people joined and how many finished a lesson, never who they are. If you show us something you made, your text, your link and your picture reach us in one email, and we look at them ourselves. We send you an email when your Premium pass opens, or when something is still missing. The picture isn’t stored anywhere else, and we show your work on this site only if you ticked the box for it.</p>
<p>We send you news about courses and offers, by email, call or WhatsApp, only if you ticked the second box. It’s never required. We don’t sell your details or pass them on to advertisers.</p>
<p>The pass is for people aged 18 and over. The email with your link also has a link that deletes your details at once; you can also write to <a href="mailto:nmxprojects@gmail.com">nmxprojects@gmail.com</a>. If you don’t open a course for 24 months, we delete your details ourselves. Your browser keeps your pass, your name and the last two digits of your number, so you don’t have to sign up again on the same device. If our pass desk can’t be reached when you sign up, we file your details with our enquiries, and your browser keeps what you typed until the pass is made.</p>
'''
def privacy(wr=None):
    p = os.path.join(ROOT, 'privacy-policy.html')
    if not os.path.exists(p): return False
    s = open(p, encoding='utf-8').read(); mark = '<h2>6. AMP versions of blog posts</h2>'
    if mark not in s or SECTION in s: return False
    if 'id="studio-pass"' in s: s = re.sub(r'<h2 id="studio-pass">.*?(?=<h2>6\. AMP)', lambda m: SECTION, s, count=1, flags=re.S)          # v138: the pass opens the lessons too
    else: s = s.replace(mark, SECTION + mark, 1)
    s = re.sub(r'(Last updated:?\s*)(\d{1,2} \w+ \d{4})', r'\g<1>28 December 2026', s, count=1); open(p, 'w', encoding='utf-8').write(s); return True
