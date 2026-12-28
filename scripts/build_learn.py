#!/usr/bin/env python3
"""
NMX Labs: builds Learn (Creator school) and Play. Called by scripts/build.py on every run, or by hand:

    python scripts/build_learn.py                  # build for today (India time)
    python scripts/build_learn.py --today 2026-12-01

Sources (edit these, never the generated pages):
  content/lessons.json        one entry per lesson: slug, status, date, author, title, short, dek, read_min, takeaways, quiz
  content/learn/<slug>.html   the lesson body (plain HTML: <p>, <h2>, <h3>, <ul>, <ol>)
  content/learn/<slug>.json   v72: optional. A lesson's details in its own file, same fields as a lessons.json entry.
                              Used only when the slug isn't already in lessons.json.
  content/quiz-extra.json     extra question banks for /play/ (branding, metaads)
  assets/learn/learn-<slug>.jpg, .webp and -640.webp   the lesson picture (1200 x 675), like blog images

  content/courses.json        v6: the short courses (slug, title, short, desc, tone, quiz). A lesson's "course" field
                              picks one; lessons without it belong to "creator-school". Lessons are numbered per course.

Writes: learn/index.html, learn/<slug>/index.html, play/index.html, assets/quiz-bank.js.
A lesson dated in the future is not built or linked until its date, like scheduled blog posts. Max 2 lessons per date.
The menu, footer and tracking code are copied from about/index.html, so they always match the rest of the site.
"""
import argparse, datetime as dt, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
AUTHORS = {'neeraj': ('Neeraj', 'AI Design Expert'), 'aanya': ('Aanya', 'NMX Labs')}
WRITTEN = []

def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, s):
    full = os.path.join(ROOT, p); os.makedirs(os.path.dirname(full), exist_ok=True)
    old = open(full, encoding='utf-8').read() if os.path.exists(full) else None
    if old != s: open(full, 'w', encoding='utf-8').write(s); WRITTEN.append(p)
def esc(s): return html.escape(str(s), quote=True)
def human(d): y, m, dd = d.split('-'); return f'{int(dd)} {MONTHS[int(m) - 1]} {y}'

# ------------------------------------------------------------------ menu and footer links (also used by build.py)
SCHOOL = [('/learn/', 'Learn'), ('/play/', 'Play')]
def add_school_links(s, current=None):
    """Adds Learn and Play to the top menu, the mobile menu and the footer's Studio column, once. Idempotent."""
    def links(cls=''):
        return ''.join(f'<a href="{h}"' + (f' class="{cls}"' if cls else '') + (' aria-current="page"' if current == h else '') + f'>{t}</a>' for h, t in SCHOOL)
    def patch_block(s, start_pat, end_tag):
        m = re.search(start_pat, s)
        if not m: return s
        a = m.end(); b = s.find(end_tag, a)
        if b < 0: return s
        block = s[a:b]
        if 'href="/learn/"' in block or 'NAV v39' in block: return s   # v39: the header menu is stamped by sync_chrome.py
        v = re.search(r'<a href="/videos/"[^>]*>Videos</a>', block)
        if v: block = block[:v.end()] + links() + block[v.end():]
        else: block = block + links()
        return s[:a] + block + s[b:]
    s = patch_block(s, r'<div class="nav-links">', '</div>')
    s = patch_block(s, r'<div class="mobile-menu-links">', '</div>') if '<div class="mobile-menu-links">' in s else patch_block(s, r'<div class="mobile-menu" id="mobileMenu">', '</div>')
    if '<li><a href="/saved/">Saved posts</a></li>' in s and '<li><a href="/learn/">' not in s:
        s = s.replace('<li><a href="/saved/">Saved posts</a></li>', '<li><a href="/saved/">Saved posts</a></li><li><a href="/learn/">Creator school</a></li><li><a href="/play/">Games and quizzes</a></li>', 1)
    return s

def shell_parts():
    a = rd('about/index.html')
    head_tracking = a[a.index('<script async src="https://www.googletagmanager'):a.index('<script defer src="/assets/nmx.js"></script>')]
    noscript = re.search(r'<noscript>.*?</noscript>', a, re.S).group(0)
    nav = re.search(r'<nav class="site-nav".*?</nav>\n<div class="mobile-menu" id="mobileMenu">.*?</div>', a, re.S).group(0)
    nav = nav.replace(' aria-current="page"', '')
    footer = a[a.index('<footer class="site-footer'):a.rindex('</body>')]
    return head_tracking, noscript, nav, footer

def page(path, title, desc, body, jsonld, current, image=None, extra_css='', extra_js='', og_type='website', robots='index, follow, max-image-preview:large', preload=None):
    tracking, noscript, nav, footer = shell_parts()
    nav = add_school_links(nav, current); footer = add_school_links(footer)
    img = image or f'{SITE}/favicon-512.png'
    ld = ''.join('<script type="application/ld+json">\n' + json.dumps(x, ensure_ascii=False, indent=1) + '\n</script>\n' for x in jsonld)
    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png?v=2">
<link rel="apple-touch-icon" sizes="180x180" href="/favicon-180.png?v=2">
<meta name="theme-color" content="#faf9f6">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="NMX Labs">
<meta name="mobile-web-app-capable" content="yes">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
{f'<link rel="preload" as="image" href="{preload}" fetchpriority="high">' + chr(10) if preload else ''}<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/school.css">
{extra_css}<link rel="alternate" type="application/rss+xml" title="NMX Labs Blog" href="{SITE}/blog/feed.xml">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="NMX Labs">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{img}">
{ld}{tracking}<script>(function(){{try{{var t=localStorage.getItem('nmx-theme');if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}}})();</script>
{extra_js}<script defer src="/assets/nmx.js"></script>
</head>
<body>
{noscript}
{nav}
{body}
{footer}</body>
</html>
'''

# ------------------------------------------------------------------ data
def extra_lessons(known):
    """v72: a lesson can also live in its own file, content/learn/<slug>.json, next to its <slug>.html.
    Lets new lessons be added without touching content/lessons.json. lessons.json wins if a slug is in both."""
    d, out = os.path.join(ROOT, 'content', 'learn'), []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.endswith('.json'): continue
        try: x = json.load(open(os.path.join(d, f), encoding='utf-8'))
        except Exception as e: print(f'content/learn/{f}: not valid JSON ({e}); skipped'); continue
        if not isinstance(x, dict): continue
        x.setdefault('slug', f[:-5])
        if x['slug'] in known: continue
        known.add(x['slug']); out.append(x)
    return out

def load(today):
    lessons = json.load(open(os.path.join(ROOT, 'content', 'lessons.json'), encoding='utf-8'))
    lessons += extra_lessons({x.get('slug') for x in lessons})
    errors, per_day = [], {}
    for x in lessons:
        for k in ('slug', 'status', 'date', 'title', 'dek', 'author', 'read_min'):
            if not x.get(k): errors.append(f"{x.get('slug', '?')}: missing {k}")
        if x.get('author') not in AUTHORS: errors.append(f"{x['slug']}: unknown author {x.get('author')}")
        if not os.path.exists(os.path.join(ROOT, 'content', 'learn', x['slug'] + '.html')): errors.append(f"{x['slug']}: content/learn/{x['slug']}.html is missing")
        per_day[x['date']] = per_day.get(x['date'], 0) + 1
    errors += [f'{d} has {n} lessons; the limit is 2 a day' for d, n in per_day.items() if n > 2]
    if errors: print('content/lessons.json problems:\n  ' + '\n  '.join(errors)); sys.exit(1)
    live = [x for x in lessons if x['status'] != 'draft' and x['date'] <= today]
    order = {c['slug']: i for i, c in enumerate(courses())}
    for x in live: x['course'] = x.get('course') if x.get('course') in order else 'creator-school'
    live.sort(key=lambda x: (order[x['course']], x['date']))
    cinfo = {c['slug']: c for c in courses()}
    for c in order:
        mine = [x for x in live if x['course'] == c]
        for i, x in enumerate(mine):
            x['n'] = i + 1; x['total'] = len(mine); x['course_title'] = cinfo[c]['title']
            x.setdefault('image', 'learn-' + x['slug']); x.setdefault('modified', x['date']); x.setdefault('short', x['title'])
            x['has_img'] = os.path.exists(os.path.join(ROOT, 'assets', 'learn', x['image'] + '.webp'))
    return live

DEFAULT_COURSES = [{'slug': 'creator-school', 'title': 'Creator school', 'short': 'Make videos people finish', 'tone': 'y', 'quiz': 'quiz-youtube',
                    'desc': 'Lessons on making YouTube and short videos.'}]
# v72 (11 Dec 2026): the three short courses grew from three lessons to five. Their course text is updated here, at build
# time, so content/courses.json never has to be uploaded. Each change applies only while the field still holds the old
# wording, so anything edited in courses.json later wins.
COURSE_TEXT_V72 = {
 'brand-identity-weekend': {
  'desc': ('The one sentence your brand stands on, a logo that survives at 16 pixels, and a colour and type system people (and AI tools) can follow.',
           'The one sentence your brand stands on, a logo that survives at 16 pixels, a colour and type system, a voice in five rules and guidelines on one page.'),
  'seo_desc': ('A free short course on brand identity for small businesses and startups: write a positioning sentence, design a logo that works at 16 pixels, and build a colour and type system that people and AI tools can follow.',
               'A free brand identity course for small businesses: positioning, a logo that works small, colour and type, brand voice and one-page guidelines.')},
 'meta-ads-small-budgets': {
  'desc': ('How Meta decides who sees your ad, the five numbers worth watching, and a 30-minute weekly routine for small accounts.',
           'How Meta decides who sees your ad, the five numbers worth watching, a 30-minute weekly routine, creative variety and your first campaign.'),
  'seo_desc': ('A free Meta ads course for small businesses: how Facebook and Instagram decide who sees your ads, the five numbers worth watching, and a 30-minute weekly routine for accounts spending a little each day.',
               'A free Meta ads course for small budgets: how ads get shown, the numbers to watch, a weekly routine, creative variety and your first campaign.'),
  'faq': ('Yes. All three lessons and the quiz are free, with no sign-up.', 'Yes. Every lesson and the quiz are free, with no sign-up.')},
 'found-in-ai-answers': {
  'desc': ('How ChatGPT, Perplexity and Google’s AI pick what to quote, how to write answer-first pages, and the proof that earns trust.',
           'How ChatGPT, Perplexity and Google’s AI pick what to quote, answer-first pages, the proof that earns trust, a monthly AI check and useful structured data.'),
  'seo_desc': ('A free course on generative engine optimisation (GEO) for small brands: how AI search tools pick sources, how to write answer-first pages, and the proof, structure and freshness that get you quoted in ChatGPT, Perplexity and Google AI answers.',
               'A free GEO course: how AI search picks sources, answer-first pages, proof and freshness, a monthly AI visibility test and useful structured data.'),
  'faq': ('Yes, free and without sign-up. Three short lessons and a quiz.', 'Yes, free and without sign-up. Short lessons and a quiz.')},
}
PLAIN_V138 = {   # v138: our own courses no longer lead with "free"; each line changes only while it still has the old wording
 'creator-school': {'seo_title': 'YouTube course for beginners: shoot, edit and grow on a phone', 'seo_desc': 'A YouTube course for beginners: shoot on the phone you already have, fix light and sound for almost nothing, edit, write titles and thumbnails people click, and learn how creators get paid.',
                    'faq': {'Is the YouTube course really free?': ['How do I start?', 'Open lesson 1. The beginning of every lesson is open; the rest opens with your Workshop card, which takes your email, name and phone number. The quizzes and games in Play need no card.']}},
 'brand-identity-weekend': {'seo_title': 'Brand identity course for small businesses: positioning, logo, colour and type', 'seo_desc': 'A brand identity course for small businesses: positioning, a logo that works small, colour and type, brand voice and one-page guidelines.',
                    'faq': {'Is this brand identity course free?': ['How do I start?', 'Open lesson 1. Each lesson takes about five minutes and ends with a short quiz. The beginning is open; the rest opens with your Workshop card.'], 'Do I need design software?': ['Do I need design software?', 'No. You can do the exercises on paper, in Canva, in Figma or in the Affinity apps.']}},
 'meta-ads-small-budgets': {'seo_title': 'Meta ads course for small budgets: Facebook and Instagram ads for small businesses', 'seo_desc': 'A Meta ads course for small budgets: how ads get shown, the numbers to watch, a weekly routine, creative variety and your first campaign.',
                    'faq': {'Is this Meta ads course free?': ['How do I start?', 'Open lesson 1. The beginning of every lesson is open; the rest opens with your Workshop card, which takes your email, name and phone number.']}},
 'found-in-ai-answers': {'seo_title': 'GEO course: how to get your brand cited in ChatGPT, Perplexity and Google AI answers', 'seo_desc': 'A GEO course: how AI search picks sources, answer-first pages, proof and freshness, a monthly AI visibility test and useful structured data.',
                    'faq': {'Is this GEO course free?': ['How do I start?', 'Open lesson 1. The lessons are short, and each one ends with a quiz. The beginning is open; the rest opens with your Workshop card.']}}}
def _plain(cs):
    for c in cs:
        for k, v in PLAIN_V138.get(c.get('slug'), {}).items():
            if k == 'faq': c['faq'] = [v.get(x[0], x) for x in (c.get('faq') or [])]
            elif re.search(r'\bfree\b', str(c.get(k, '')), re.I): c[k] = v
    return cs
def _course_text(cs):
    for c in cs:
        for k, (old, new) in COURSE_TEXT_V72.get(c.get('slug'), {}).items():
            if k == 'faq': c['faq'] = [[q, new if a == old else a] for q, a in (c.get('faq') or [])]
            elif c.get(k) == old: c[k] = new
    return cs
def courses():
    p = os.path.join(ROOT, 'content', 'courses.json')
    try: return _plain(_course_text(json.load(open(p, encoding='utf-8')))) if os.path.exists(p) else DEFAULT_COURSES
    except Exception: return DEFAULT_COURSES
def course_of(slug): return next((c for c in courses() if c['slug'] == slug), DEFAULT_COURSES[0])

PLAYER = '''<div class="player" id="player" hidden role="region" aria-label="Audio player">
  <button class="player-btn" id="playerToggle" type="button" aria-label="Pause"><svg viewBox="0 0 24 24" aria-hidden="true" class="i-pause"><path d="M8 5v14M16 5v14"/></svg><svg viewBox="0 0 24 24" aria-hidden="true" class="i-play"><path d="M7 4.5v15l12-7.5z"/></svg></button>
  <div class="player-info"><span class="player-title">Listening</span><span class="player-bar"><span id="playerProgress"></span></span></div>
  <button class="player-speed" id="playerSpeed" type="button" aria-label="Playback speed">1×</button>
  <button class="player-btn" id="playerStop" type="button" aria-label="Stop listening"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
</div>
'''

def build_lesson(x, lessons):
    mine = [y for y in lessons if y['course'] == x['course']]; total = len(mine); cs = course_of(x['course'])
    prev = mine[x['n'] - 2] if x['n'] > 1 else None; nxt = mine[x['n']] if x['n'] < total else None
    name, role = AUTHORS[x['author']]
    url = f"/learn/{x['slug']}/"
    img = f"{SITE}/assets/learn/{x['image']}.jpg" if x['has_img'] else None
    hero = (f'<figure class="post-hero"><img src="/assets/learn/{x["image"]}.webp" alt="Lesson {x["n"]}: {esc(x["short"])}" width="1200" height="675" fetchpriority="high" decoding="async"></figure>\n') if x['has_img'] else ''
    summary = ''.join(f'<li>{esc(t)}</li>' for t in x.get('takeaways', []))
    quiz = x.get('quiz') or []
    quiz_html = ('<section class="lesson-check" aria-labelledby="checkH">\n<h2 id="checkH">Check yourself</h2>\n<p>' + str(len(quiz)) + ' quick questions on this lesson. Your answers stay in this browser.</p>\n'
                 '<div data-quiz><noscript>The quiz needs JavaScript.</noscript></div>\n<script type="application/json" id="lessonQuiz">' + json.dumps(quiz, ensure_ascii=False).replace('</', '<\\/') + '</script>\n</section>\n') if quiz else ''
    navl = '<nav class="lesson-nav" aria-label="Lessons">' + \
        (f'<a class="prev" href="/learn/{prev["slug"]}/"><small>Lesson {prev["n"]}</small><b>{esc(prev["short"])}</b></a>' if prev else '<span></span>') + \
        (f'<a class="next" href="/learn/{nxt["slug"]}/"><small>Next: lesson {nxt["n"]}</small><b>{esc(nxt["short"])}</b></a>' if nxt else f'<a class="next" href="/play/#{cs.get("quiz", "daily")}"><small>You’ve finished {esc(cs["title"])}</small><b>Test yourself on Play</b></a>') + '</nav>\n'
    prose = rd(os.path.join('content', 'learn', x['slug'] + '.html')); srcs, ai = '', ''
    try:                                                                # v134: where the facts come from, and how AI was used
        import content_v134 as c4; srcs, ai = c4.lesson_sources(x, prose), ' ' + c4.AI_HTML
    except Exception as e: print('lesson sources skipped for ' + x['slug'] + ': ' + str(e))
    WRITTEN_PASS = True                                                 # v143: the written lessons open with the Workshop card, too. False = open to everybody, as before
    cut = [m.start() for m in re.finditer('<h2', prose)]; gated = WRITTEN_PASS and len(cut) > 1; pcss = pjs = ''
    if gated:
        try:
            import school_v137 as sc; g_ts = sc.data(dt.datetime.now(IST).date().isoformat())
            wall = '</div>\n<div class="shp wl">' + sc.gate(g_ts, 'read', 'Read on', f'The rest of this lesson opens with your Workshop card, and so do the {sum(len(t["lessons"]) for t in g_ts)} hands-on lessons.') + '</div>\n<div class="sl-in wl-in" id="practice"><p class="hi" data-hi hidden tabindex="-1"></p><div class="prose">\n'
            prose = prose[:cut[1]] + wall + prose[cut[1]:]; pcss = sc.CSS + '<style>.wl .gt{margin-top:44px}.wl-in{padding-top:0!important}.wl-in>.prose{margin-top:0}</style>\n'; pjs = sc.PASS + f'<script defer src="/assets/learn-shop.js?v={sc.VER}"></script>\n'
        except Exception as e: gated = False; print('written lesson stays open: ' + str(e))
    body = f'''<main class="wrap">
<article id="article" data-lesson="{x['slug']}">
<header class="article-head">
  <p class="crumbs"><a href="/learn/">Learn</a> / <a href="/learn/{x['course']}/">{esc(cs['title'])}</a></p>
  <p class="lesson-step"><span>Lesson {x['n']} of {total}</span><span class="bar" aria-hidden="true"><i></i></span></p>
  <h1>{esc(x['title'])}</h1>
  <p class="dek">{esc(x['dek'])}</p>
  <div class="byline"><span>By <a href="/blog/author/{x['author']}/" rel="author" data-author="{name}">{name}</a>, NMX Labs</span><time datetime="{x['date']}">{human(x['date'])}</time><span>{x['read_min']} min read</span></div>
  <div class="tools" role="group" aria-label="Article tools">
    <button class="tool" id="listenBtn" type="button" aria-pressed="false" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="14" width="4" height="7" rx="1.5"/><rect x="17" y="14" width="4" height="7" rx="1.5"/></svg><span>Listen</span></button>
    <button class="tool" id="summaryBtn" type="button" aria-expanded="false" aria-controls="quickSummary"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 6h14M5 12h14M5 18h9"/></svg><span>Quick summary</span></button>
  </div>
  <div class="quick-summary" id="quickSummary" hidden>
    <h2>Quick summary</h2>
    <ul>{summary}</ul>
  </div>
</header>
{hero}<div class="prose">
{prose}
{quiz_html}{srcs}<p class="notes-meta">Spotted an error, or want a lesson on something else? Email <a href="mailto:nmxprojects@gmail.com">nmxprojects@gmail.com</a>. How we research and correct: <a href="/editorial-standards/">editorial standards</a>.{ai}</p>
</div>
{navl}{'</div>' if gated else ''}</article>
</main>
{PLAYER}'''
    ld = [{'@context': 'https://schema.org', '@type': ['Article', 'LearningResource'], 'headline': x['title'], 'description': x['dek'],
           'datePublished': x['date'], 'dateModified': x['modified'], 'url': SITE + url, 'mainEntityOfPage': SITE + url,
           'image': img or f'{SITE}/favicon-512.png', 'learningResourceType': 'Lesson', 'educationalLevel': 'Beginner', 'inLanguage': 'en-IN',
           'isPartOf': {'@type': 'Course', 'name': 'NMX Labs ' + cs['title'], 'url': SITE + '/learn/' + x['course'] + '/', 'description': cs.get('desc', ''), 'provider': {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/'}},
           'author': {'@type': 'Person', 'name': name, 'url': f"{SITE}/blog/author/{x['author']}/"},
           'publisher': {'@type': 'Organization', 'name': 'NMX Labs', 'logo': {'@type': 'ImageObject', 'url': f'{SITE}/favicon-512.png'}}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
              {'@type': 'ListItem', 'position': 2, 'name': 'Learn', 'item': SITE + '/learn/'},
              {'@type': 'ListItem', 'position': 3, 'name': cs['title'], 'item': SITE + '/learn/' + x['course'] + '/'},
              {'@type': 'ListItem', 'position': 4, 'name': x['short'], 'item': SITE + url}]}]
    if gated: ld[0]['isAccessibleForFree'] = False; ld[0]['hasPart'] = {'@type': 'WebPageElement', 'isAccessibleForFree': False, 'cssSelector': '.sl-in'}
    if quiz:                                                            # v6: the lesson quiz as schema.org Quiz
        ld.append({'@context': 'https://schema.org', '@type': 'Quiz', 'name': 'Check yourself: ' + x['short'], 'educationalLevel': 'Beginner',
                   'about': {'@type': 'Thing', 'name': cs['title']}, 'isPartOf': SITE + url,
                   'hasPart': [{'@type': 'Question', 'eduQuestionType': 'Multiple choice', 'text': q['q'],
                                'acceptedAnswer': {'@type': 'Answer', 'text': q['o'][q['a']]},
                                'suggestedAnswer': [{'@type': 'Answer', 'text': o} for i, o in enumerate(q['o']) if i != q['a']],
                                'comment': {'@type': 'Comment', 'text': q.get('why', '')}} for q in quiz]})
    wr(f"learn/{x['slug']}/index.html", page(url, f"{x['title']} | NMX Labs {cs['title']}", x['dek'], body, ld, '/learn/', img,
       extra_css=pcss, extra_js='<script defer src="/assets/blog.js"></script>\n<script defer src="/assets/school.js"></script>\n' + pjs, og_type='article',
       preload=f"/assets/learn/{x['image']}.webp" if x['has_img'] else None))

TICK = '<span class="tick" aria-hidden="true"></span>'
def build_hub(lessons):
    """v6: course cards on top, then one section per course with its lessons in order."""
    cs = [c for c in courses() if any(x['course'] == c['slug'] for x in lessons)]
    cards = ''.join(f'<a class="course-card course-card--{c.get("tone", "y")}" href="/learn/{c["slug"]}/"><span class="cc-n">{sum(1 for x in lessons if x["course"] == c["slug"])} lessons · '
                    f'{sum(x["read_min"] for x in lessons if x["course"] == c["slug"])} min</span><h2>{esc(c["title"])}</h2><p>{esc(c.get("short", ""))}</p><span class="cc-go">Start</span></a>' for c in cs)
    secs = []
    for k, c in enumerate(cs):
        mine = [x for x in lessons if x['course'] == c['slug']]
        rows = ''.join(f'''<li data-slug="{x['slug']}" data-n="{x['n']}" data-label="{esc(c['title'])}, lesson {x['n']}"><a href="/learn/{x['slug']}/">
  <span class="n" aria-hidden="true">{x['n']:02d}</span>{f'<img src="/assets/learn/{x["image"]}-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async">' if x['has_img'] else '<span></span>'}
  <div><h3>{esc(x['title'])}</h3><p>{esc(x['dek'])}</p><span class="m">Lesson {x['n']} · {AUTHORS[x['author']][0]} · <time datetime="{x['date']}">{human(x['date'])}</time> · {x['read_min']} min read</span></div>{TICK}
</a></li>
''' for x in mine)
        side = ('<div class="side-card side-card--ink"><h2>Test yourself</h2><p>Quizzes on every lesson, a Daily five, a spin-the-wheel quiz and quick mind games.</p><a class="btn" href="/play/">Go to Play</a></div>'
                '<div class="side-card"><h2>New lessons most weeks</h2><p>Get a notification when the next one is out. One tap to turn off.</p><button class="btn" type="button" data-follow="learn_hub">Notify me</button></div>'
                '<div class="side-card"><h2>Need it done for your brand?</h2><p>We design brands, make the content and run the ads around it.</p><a class="btn btn--ghost" href="/services/">See our services</a></div>') if k == 0 else \
               (f'<div class="side-card side-card--{c.get("tone", "y")}"><h2>Quiz yourself</h2><p>Questions from this course and our blog, with the answers explained.</p><a class="btn" href="/play/#{c.get("quiz", "daily")}">Take the quiz</a></div>')
        secs.append(f'''<section class="course" id="{c['slug']}" aria-labelledby="h-{c['slug']}">
  <div>
    <div class="course-head"><p class="course-kick">Short course · {len(mine)} lessons</p><h2 id="h-{c['slug']}"><a href="/learn/{c['slug']}/" style="color:inherit;text-decoration:none">{esc(c['title'])}</a></h2><p>{esc(c.get('desc', ''))} <a href="/learn/{c['slug']}/">About this course</a></p></div>
    <ol class="lesson-list">
{rows}    </ol>
  </div>
  <aside class="course-side">{side}</aside>
</section>
''')
    total = len(lessons)
    desc = (f'Short courses for people who make and market things: {", ".join(c["title"] for c in cs)}. '
            'Bite-size lessons, a quick quiz on each, written by a working studio.')
    body = f'''<main class="wrap">
<div class="learn-head">
<header class="page-head">
  <p class="crumbs"><a href="/">Home</a> / Learn</p>
  <h1>Learn</h1>
  <p>{esc(desc)} New lessons most weeks; your progress stays in this browser.</p>
</header>
<div class="progress-card" aria-live="polite">
  <p>Your progress</p>
  <p class="big"><span class="num">0</span><span> of {total} lessons done</span></p>
  <div class="bar" aria-hidden="true"><i></i></div>
  <a class="btn" href="/learn/{lessons[0]['slug'] if lessons else ''}/">Start with lesson 1</a>
  <p class="meta">{esc(lessons[0]['title']) if lessons else ''}</p>
</div>
</div>
<nav class="course-cards" aria-label="Short courses">{cards}</nav>
{''.join(secs)}</main>
'''
    try:                                                                # v135: the 3D studio with the premium courses; if anything is missing, the page above stays
        import studio_v135 as st
        if st.data() and os.path.exists(os.path.join(ROOT, 'assets', 'studio.js')):
            body3, desc3, ld3 = st.hub(sys.modules[__name__], lessons, cs)
            ts, extra_css, extra_js, title3 = [], '', '', 'Learn design, video and AI by making things | NMX Labs'
            try:                                                        # v137: the paths stand between the studio and the premium courses
                import school_v137 as sc; ts = sc.data(dt.datetime.now(IST).date().isoformat())
                if ts: body3, desc3, ld3 = st.with_paths(sc, ts, body3, ld3); extra_css, extra_js, title3 = sc.CSS, sc.JS, 'Design, video and AI lessons you practise on the page | NMX Labs'
            except Exception as e: ts = []; print('Paths on Learn skipped: ' + str(e))
            wr('learn/index.html', page('/learn/', title3, desc3, body3.replace('%%PATHS%%', '').replace('%%END%%', '').replace('%%GATE%%', '').replace('%%SECTIONS%%', ''.join(secs)), ld3, '/learn/', f'{SITE}/assets/studio/still-home.jpg',
               extra_css=st.head_hub() + extra_css, extra_js=st.JS_HUB + extra_js)); return
    except Exception as e: print('Learn studio skipped: ' + str(e))
    ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'NMX Labs short courses', 'description': desc, 'url': SITE + '/learn/',
           'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'Course', 'name': c['title'], 'description': c.get('desc', ''), 'url': f"{SITE}/learn/{c['slug']}/",
                                'provider': {'@type': 'Organization', 'name': 'NMX Labs', 'url': SITE + '/'}}} for i, c in enumerate(cs)]}]
    first_img = f"{SITE}/assets/learn/{lessons[0]['image']}.jpg" if lessons and lessons[0]['has_img'] else None
    wr('learn/index.html', page('/learn/', 'Learn: short courses on video, branding, Meta ads and AI search | NMX Labs', desc, body, ld, '/learn/', first_img,
       extra_js='<script defer src="/assets/school.js"></script>\n'))

GAME_CARDS = [('wheel', 'g-o', 'wheel', 'Spin the wheel', 'Spin, land on a topic, answer the question. Double points if you’re lucky.'),
              ('hex', 'g-p', 'swatch', 'Hex hunch', 'Which code is that colour? Ten rounds, and they get sneakier.'),
              ('brief', 'g-s', 'dice', 'Brief roulette', 'A random client, product and twist. Your design practice for the day.'),
              ('quiz-youtube', 'g-y', 'brain', 'YouTube basics', 'Eight questions from the Creator school lessons.'),
              ('quiz-geo', 'g-i', 'spark', 'AI search', 'How to get found and quoted in AI answers.'),
              ('quiz-branding', 'g-p', 'frame', 'Branding', 'Logos, colours, trademarks and tone of voice.'),
              ('quiz-metaads', 'g-o', 'phone', 'Meta ads', 'Sizes, safe zones, testing and the learning phase.'),
              ('odd', 'g-i', 'odd', 'Odd one out', 'Three belong together. Spot the one that doesn’t.'),
              ('memory', 'g-s', 'camera', 'Memory match', 'Flip cards and pair up the creator kit.'),
              ('pattern', 'g-y', 'pads', 'Pattern recall', 'Repeat the lights. It grows every round.'),
              ('scramble', 'g-p', 'letters', 'Word scramble', 'Unscramble creator words against the clock.')]
def build_play(lessons, extra):
    qs = lambda c: [q for x in lessons if x.get('course', 'creator-school') == c for q in (x.get('quiz') or [])]
    bank = {'youtube': qs('creator-school'), 'branding': extra.get('branding', []) + qs('brand-identity-weekend'),
            'metaads': extra.get('metaads', []) + qs('meta-ads-small-budgets'), 'geo': qs('found-in-ai-answers')}
    wr('assets/quiz-bank.js', '/* Generated by scripts/build_learn.py from content/lessons.json and content/quiz-extra.json. Edit those, not this file. */\n'
       'window.NMX_QUIZ_BANK = ' + json.dumps(bank, ensure_ascii=False) + ';\n')
    cards = ''.join(f'<button type="button" class="game-card" data-game="{g}"><span class="gi {c}" data-icon="{i}"></span><h3>{t}</h3><p>{d}</p><span class="best">Not played yet</span></button>' for g, c, i, t, d in GAME_CARDS)
    desc = 'Quick quizzes and games about design, branding, ads and AI search: spin the wheel, hex hunch, brief roulette, a Daily five, topic quizzes, memory match, pattern recall, word scramble and odd one out. Free, no sign-up.'
    body = f'''<main class="wrap">
<section class="play-head">
  <div><p class="crumbs"><a href="/">Home</a> / Play</p><h1>Play</h1><p>Two-minute games for people who make and market things. Spin the wheel, guess the hex, roll a client brief, keep a streak going.</p></div>
  <div class="daily">
    <div class="cal" aria-hidden="true"><div><small>Today</small><b class="num"></b></div></div>
    <h2>Daily five</h2>
    <p data-daily-status>Five questions, about two minutes. Same five for everyone today.</p>
    <div style="display:flex;gap:14px;align-items:center;flex-wrap:wrap"><button type="button" class="btn" data-game="daily" data-daily-go>Play today’s five</button><span class="streak"></span></div>
  </div>
</section>
<section class="play-sec" aria-labelledby="gamesH">
  <h2 id="gamesH">Quizzes and games</h2>
  <p>Every quiz explains its answers. Your best scores stay in this browser.</p>
  <div class="games">{cards}</div>
</section>
<section class="play-about" aria-label="About these games">
  <div><h3>Why games on a studio site?</h3><p>Because remembering beats reading. A quiz after a lesson is one of the most reliable ways to make what you learned stick, and the mind games are a short break that still keeps your head in the craft.</p></div>
  <div><h3>Where the questions come from</h3><p>From our <a href="/learn/">Creator school</a> lessons and our <a href="/blog/">blog</a>. Platform rules change, so each answer reflects what was true when we wrote it; tell us if something is out of date.</p></div>
  <div><h3>Your data</h3><p>Scores, streaks and progress are stored only in your browser. We count plays and finished quizzes, without names, to see which games people enjoy. Details in our <a href="/privacy-policy.html">privacy policy</a>.</p></div>
</section>
</main>
<div class="stage" id="stage" role="dialog" aria-modal="true" aria-labelledby="stageTitle" hidden>
  <div class="stage-bar"><h2 id="stageTitle">Play</h2><div class="hud" id="stageHud"></div><button type="button" class="stage-x" id="stageClose">Close</button></div>
  <div class="stage-body" id="stageBody"></div>
</div>
'''
    ld = [{'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Play: quizzes and mind games | NMX Labs', 'url': SITE + '/play/', 'description': desc,
           'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'Game', 'name': t, 'description': d, 'url': f'{SITE}/play/#{g}',
                          'isAccessibleForFree': True, 'publisher': {'@type': 'Organization', 'name': 'NMX Labs'}}} for i, (g, _, _, t, d) in enumerate(GAME_CARDS)]}}]
    wr('play/index.html', page('/play/', 'Play: quizzes and mind games for creators | NMX Labs', desc, body, ld, '/play/', None,
       extra_js='<script defer src="/assets/school.js"></script>\n<script defer src="/assets/quiz-bank.js"></script>\n<script defer src="/assets/play.js"></script>\n'))

def iso_minutes(m): return f'PT{int(m)}M' if m < 60 else f'PT{int(m) // 60}H{int(m) % 60}M'
def build_course(c, lessons):
    """v6: one landing page per short course, /learn/<course>/, with Course, FAQPage and BreadcrumbList schema."""
    mine = [x for x in lessons if x['course'] == c['slug']]
    if not mine: return
    url = f"/learn/{c['slug']}/"; mins = sum(x['read_min'] for x in mine); tone = c.get('tone', 'y')
    authors = sorted({AUTHORS[x['author']][0] for x in mine})
    rows = ''.join(f"""<li data-slug="{x['slug']}" data-n="{x['n']}" data-label="{esc(c['title'])}, lesson {x['n']}"><a href="/learn/{x['slug']}/">
  <span class="n" aria-hidden="true">{x['n']:02d}</span>{f'<img src="/assets/learn/{x["image"]}-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async">' if x['has_img'] else '<span></span>'}
  <div><h3>{esc(x['title'])}</h3><p>{esc(x['dek'])}</p><span class="m">Lesson {x['n']} · {x['read_min']} min read · quiz included</span></div>{TICK}
</a></li>
""" for x in mine)
    learn = ''.join(f'<li>{esc(x["takeaways"][0])}</li>' for x in mine if x.get('takeaways'))
    faq = c.get('faq') or []
    faq_html = ''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in faq)
    body = f"""<main class="wrap">
<header class="page-head course-hero course-hero--{tone}">
  <p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / {esc(c['title'])}</p>
  <p class="course-kick">Short course · {len(mine)} lessons · about {mins} minutes</p>
  <h1>{esc(c['title'])}</h1>
  <p>{esc(c.get('seo_desc') or c.get('desc', ''))}</p>
  <p class="course-facts"><span>Beginner friendly</span><span>Quiz after every lesson</span><span>By {' and '.join(authors)}, NMX Labs</span></p>
  <a class="btn" href="/learn/{mine[0]['slug']}/">Start lesson 1</a>
</header>
<section class="course" aria-labelledby="lessonsH">
  <div>
    <div class="course-head"><h2 id="lessonsH">The lessons</h2></div>
    <ol class="lesson-list">
{rows}    </ol>
    <div class="course-learn"><h2>What you’ll learn</h2><ul>{learn}</ul></div>
    <div class="course-faq"><h2>Questions</h2>{faq_html}</div>
  </div>
  <aside class="course-side">
    <div class="side-card side-card--{tone}"><h2>Quiz yourself</h2><p>Every question from this course, shuffled, with the answers explained.</p><a class="btn" href="/play/#{c.get('quiz', 'daily')}">Take the quiz</a></div>
    <div class="side-card"><h2>More courses</h2><p>{' · '.join(f'<a href="/learn/{o["slug"]}/">{esc(o["title"])}</a>' for o in courses() if o['slug'] != c['slug'] and any(x['course'] == o['slug'] for x in lessons))}</p></div>
    <div class="side-card"><h2>New lessons most weeks</h2><p>One notification when the next lesson is out.</p><button class="btn" type="button" data-follow="course_{c['slug']}">Notify me</button></div>
  </aside>
</section>
</main>
"""
    ld = [{'@context': 'https://schema.org', '@type': 'Course', 'name': c['title'], 'description': c.get('seo_desc') or c.get('desc', ''), 'url': SITE + url,
           'inLanguage': 'en', 'isAccessibleForFree': False, 'educationalLevel': 'Beginner', 'timeRequired': iso_minutes(mins),
           'teaches': [x['takeaways'][0] for x in mine if x.get('takeaways')],
           'provider': {'@type': 'Organization', 'name': 'NMX Labs', 'sameAs': SITE + '/', 'url': SITE + '/'},
           'image': f"{SITE}/assets/learn/{mine[0]['image']}.jpg" if mine[0]['has_img'] else f'{SITE}/favicon-512.png',
           'hasCourseInstance': [{'@type': 'CourseInstance', 'courseMode': 'Online', 'courseWorkload': iso_minutes(mins),
                                  'instructor': [{'@type': 'Person', 'name': a} for a in authors]}],
           'syllabusSections': [{'@type': 'Syllabus', 'name': x['title'], 'description': x['dek'], 'timeRequired': iso_minutes(x['read_min'])} for x in mine],
           'hasPart': [{'@type': 'LearningResource', 'name': x['title'], 'url': f"{SITE}/learn/{x['slug']}/"} for x in mine]},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
              {'@type': 'ListItem', 'position': 2, 'name': 'Learn', 'item': SITE + '/learn/'},
              {'@type': 'ListItem', 'position': 3, 'name': c['title'], 'item': SITE + url}]}]
    if faq: ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]})
    img = f"{SITE}/assets/learn/{mine[0]['image']}.jpg" if mine[0]['has_img'] else None
    wr(f"learn/{c['slug']}/index.html", page(url, (c.get('seo_title') or c['title']) + ' | NMX Labs', c.get('seo_desc') or c.get('desc', ''), body, ld, '/learn/', img,
       extra_js='<script defer src="/assets/school.js"></script>\n'))

def build(today=None):
    today = today or dt.datetime.now(IST).date().isoformat()
    lessons = load(today)
    extra = json.load(open(os.path.join(ROOT, 'content', 'quiz-extra.json'), encoding='utf-8')) if os.path.exists(os.path.join(ROOT, 'content', 'quiz-extra.json')) else {}
    for x in lessons: build_lesson(x, lessons)
    if lessons: build_hub(lessons)
    for c in courses(): build_course(c, lessons)                     # v6: a landing page per course
    try:                                                                # v135: a page per premium course, and the pass in the privacy policy
        import studio_v135 as st
        st.courses(sys.modules[__name__], today)
        if st.privacy(): WRITTEN.append('privacy-policy.html')
    except Exception as e: print('Premium courses skipped: ' + str(e))
    try:                                                                # v137: the paths, one page per lesson and path
        import school_v137 as sc; sc.build(sys.modules[__name__], today)
    except Exception as e: print('Paths skipped: ' + str(e))
    build_play(lessons, extra)
    return lessons

def urls(today=None):
    """(path, lastmod) for the sitemap, used by build.py."""
    today = today or dt.datetime.now(IST).date().isoformat()
    try: lessons = load(today)
    except SystemExit: return []
    out = [('/learn/', max([x['modified'] for x in lessons] or [today])), ('/play/', today)]
    out += [(f"/learn/{c['slug']}/", max(x['modified'] for x in lessons if x['course'] == c['slug'])) for c in courses() if any(x['course'] == c['slug'] for x in lessons)]
    try:
        import studio_v135 as st; out += st.urls()                      # v135
    except Exception as e: print('Premium course addresses skipped: ' + str(e))
    try:
        import school_v137 as sc; out += sc.urls(today)                 # v137
    except Exception as e: print('Path addresses skipped: ' + str(e))
    return out + [(f"/learn/{x['slug']}/", x['modified']) for x in lessons]

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--today'); a = ap.parse_args()
    ls = build(a.today)
    print(f"Learn: {len(ls)} lessons live. Files updated: {len(WRITTEN)}")
