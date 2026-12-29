"""v143 (28 Dec 2026), v145, v148, v149: the Premium pass, /learn/premium-pass/, and the page a shared pass leads to, /learn/pass/.

Two passes. The Workshop pass (email, name, phone) opens every lesson. The Premium pass opens the premium courses, and there are two ways to it:
  1. Finish five lessons (v148). Every finished lesson is a mark on the grey pass; after the fifth it turns blue by itself. The number is LEARN_NEED in
     Code-Blog and NEED in studio_v135.
  2. Share the Workshop pass on Instagram or LinkedIn and tag the studio (v149, assets/pass-share.js). The link carries the pass's referral ID; the first
     visitor from there opens Premium (Code-Blog v57, learnSeen_). On Instagram a tagged post with the ID in its caption does it, too (learnIgTags_).
     Somebody whose post isn't found can paste its link; then the studio says yes or not yet, by email or in the dashboard.
     Meta's spam rules are strict about "do this to get that", so the offer stands here and not in our own Instagram posts, and the first way never needs a post."""
import html, json
esc = lambda s: html.escape(str(s), quote=True)
VER = '149'
FAQ = [('What does the Premium pass cost?', 'No money. You finish five lessons, or you share your Workshop pass.'),
       ('Which lessons count?', 'All of them: the short lessons, the shops on Mill Street and the lessons to read. Any five different ones. A lesson counts when you’ve reached its end.'),
       ('Where do I see how many I have?', 'Here, and after every lesson. The count belongs to your pass, so it’s the same on your phone and on your computer.'),
       ('How do you know that I’ve shared my pass?', 'Your pass has its own ID, and it stands in the link you share. When the first person comes through that link from Instagram or LinkedIn, Premium opens by itself and you get an email.'),
       ('Can people see my email address?', 'No. The ID belongs to your address in our system, but the address itself is never in the link or in the text.'),
       ('Does a story count?', 'Yes. Mention @_nmxlabs and add your link with the link sticker. The first person who taps it opens Premium for you.'),
       ('What do I have to write?', 'Whatever you really think. It has to tag us, and it needs your link. We don’t judge what you say, and a like or a follow doesn’t count for anything.'),
       ('Why does the text say that sharing opens courses?', 'Because it does, and the people who read you should know. In many countries it’s also a rule that you say what you get for a post.'),
       ('I’ve posted it, and nothing happens.', 'Then nobody has come through your link yet, or their app didn’t tell us where they came from. Press “Share my pass” again and paste the link to your post. We’ll look at it ourselves.'),
       ('Can I delete the post later?', 'It’s your post, so yes. Please leave it until Premium is open.'),
       ('I had a pass before 29 December 2026. Do I have to do this?', 'No. If the premium courses were open for you, they stay open. Type the same email address and everything is there.')]
def page(BL, ps, ts=None):
    import studio_v135 as st, school_v137 as sc
    url = '/learn/premium-pass/'; SITE = st.SITE; k = sum(len(c['lessons']) for c in ps); m = sum(c['min'] for c in ps)
    good = sc.FIRST + [x for x in ('light-with-one-lamp', 'write-a-good-prompt', 'crop-a-photo', 'headline-people-can-read', 'sixty-second-script', 'claude-or-chatgpt', 'colour-contrast', 'captions-people-can-read', 'check-what-ai-tells-you', 'fix-a-poster', 'cut-pauses-in-premiere', 'find-the-light') if x not in sc.FIRST]
    by = {l['slug']: l for t in (ts or []) for l in t['lessons']}; picks = ''.join(f'<li data-slug="{x}"{" hidden" if i > 3 else ""}><a href="/learn/{x}/"><b>{esc(by[x]["short"])}</b><span>{by[x]["min"]} min</span></a></li>' for i, x in enumerate([x for x in good if x in by][:12]))
    body = f'''<main class="shp pp">
<header class="pp-top"><div class="wrap pp-h"><div><p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / Premium pass</p><h1>The Premium pass</h1>
<p class="dek">It opens {st.WORD.get(len(ps), str(len(ps))).lower()} complete courses with {k} lessons, and you don’t pay with money. Finish five lessons, or share your Workshop pass and go straight in.</p><p><a class="bx" href="#earn">Get yours</a></p></div>
<div class="pp-v" data-key3="master" data-key3-name aria-hidden="true"><img src="/assets/keys/master.webp?v={VER}" alt="" width="1000" height="760" decoding="async"></div></div></header>
<section class="wrap pp-host" id="earn" aria-label="Get the Premium pass">
<div class="pp-first" data-pass-ask><div><h2>First, your Workshop pass</h2><p>It takes your email, name and phone number, and it opens every lesson at once. Then share it, or finish five lessons, and it turns blue.</p></div><div class="pp-form">{st.pass_form('premium')}</div></div>
<div class="pp-have" data-pp-have hidden><h2>You have the Premium pass</h2><p>All {len(ps)} courses are open. Where do you want to begin?</p><p class="pp-b"><button type="button" class="bx bx--l" data-pp-save="master" hidden>Save your pass as a picture</button></p><ul>{''.join(f'<li><a href="/learn/{c["slug"]}/">{esc(c["title"])}<span>{len(c["lessons"])} lessons, {c["min"]} min</span></a></li>' for c in ps)}</ul></div>
<div class="pp-desk" data-pp-desk hidden>
<h2 class="pp-t">Two ways to turn it blue</h2><p class="pp-s" data-pp-msg role="status" aria-live="polite"></p>
<div class="pp-2"><section class="pp-w pp-w--2" aria-labelledby="h-w2"><h3 id="h-w2">Share your pass and go straight in</h3><p>For everybody who’d rather begin with the premium courses. Show your Workshop pass to your network on Instagram or LinkedIn, and tag NMX Labs.</p>
<button type="button" class="pp-bk" data-share><img src="/assets/keys/house-back.webp?v={VER}" alt="" width="1000" height="760" loading="lazy" decoding="async"><span class="bx">Share my pass</span></button>
<p class="pp-n" data-pp-sh hidden></p><p class="pp-n" data-pp-note hidden></p>
<p class="pp-hw">Your link has an ID that belongs to your pass. When the first person comes through it from there, Premium opens by itself, and you get an email.</p></section>
<section class="pp-w pp-w--1" aria-labelledby="h-w1"><div class="pp-m" data-pp-marks aria-hidden="true">{'<i></i>' * st.NEED}</div><h3 id="h-w1"><b data-pp-count>0 of {st.NEED}</b> lessons done</h3><p data-pp-left>Your first lesson takes about three minutes.</p>
<ol class="pp-nx" data-pp-next>{picks}</ol><p class="pp-b"><a class="bx bx--l" href="/learn/#paths">See all lessons</a></p></section></div>
<p class="pp-fine">If you share it, please say that sharing opens the courses for you. The text we’ve prepared says it already.</p></div></section>
<section class="pp-c" aria-labelledby="h-c"><div class="wrap"><div class="pp-ch"><h2 id="h-c">What it opens</h2><p>{st.WORD.get(len(ps), len(ps))} courses, about {round(m / 60)} hours in all. Each one is a room in the house, and in each one you finish something real.</p></div>
<a class="pp-hs" href="/learn/#premium"><img src="/assets/studio/house-eve.webp?v={VER}" width="1600" height="1026" alt="The house in the evening, with a lit room for every course" loading="lazy" decoding="async"><span class="bx">Look into the rooms</span></a>
<ul class="pp-cl">{''.join(f'<li><a href="/learn/{c["slug"]}/"><b>{esc(c["title"])}</b><span>{esc(c["short"])}</span></a></li>' for c in ps)}</ul></div></section>
<section class="wrap shq" aria-labelledby="h-faq"><h2 id="h-faq">Good to know</h2><div>{sc.small(FAQ)}</div></section>
</main>
'''
    desc = f'The Premium pass opens {len(ps)} courses with {k} lessons on Claude, ChatGPT, 3D websites, reels and AI agents. Finish five short lessons to get it, or share your Workshop pass.'
    ld = [{'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'The Premium pass', 'description': desc, 'url': SITE + url}, sc.crumbs(('Home', '/'), ('Learn', '/learn/'), ('Premium pass', url)),
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}]
    BL.wr('learn/premium-pass/index.html', BL.page(url, f'The Premium pass: how to open the {len(ps)} premium courses', desc, body, ld, '/learn/', f'{SITE}/assets/studio/still-web.jpg', extra_css=sc.CSS + f'<link rel="stylesheet" href="/assets/premium-pass.css?v={VER}">\n', extra_js=sc.PASS + f'<script defer src="/assets/premium-pass.js?v={VER}"></script>\n').replace('<html lang="en-IN">', '<html lang="en">', 1))
    land(BL, ps, ts)

def land(BL, ps, ts=None):
    """v149: where a shared pass leads. Not for search engines: it's an invitation, and /learn/ is the page to find"""
    import studio_v135 as st, school_v137 as sc
    n = sum(len(t['lessons']) for t in (ts or [])) or 42; url = '/learn/pass/'
    desc = f'The Workshop pass opens {n} short lessons on AI, design and video. You practise every one right on the page.'
    body = f'''<main class="shp lp">
<section class="lp-h" aria-labelledby="h-lp"><div class="myk-v" data-key3="house" data-key3-own><img src="/assets/keys/house.webp?v={VER}" alt="" width="1000" height="760" decoding="async"></div>
<div><h1 id="h-lp" data-pass-hello>You have a pass already</h1><p>It opens every lesson and every shop on Mill Street. Tap the pass to turn it over; the sign on the back shares it.</p><div class="st-cta"><a class="btn" href="/learn/#lessons-room">Go to the lessons</a><button type="button" class="btn btn--ghost" data-share>Share my pass</button></div></div></section>
{st.studio_gate('shared', 'A friend shared this pass', f'Make your own in a minute. It opens {n} short lessons on AI, design and video, with lifetime access. You practise every one right on the page.</p><p><a href="/learn/" style="color:inherit">Look around first</a>')}</main>
'''
    BL.wr('learn/pass/index.html', BL.page(url, 'The Workshop pass by NMX Labs', desc, body, [], '/learn/', f'{st.SITE}/assets/keys/share.jpg', extra_css=sc.CSS, extra_js=sc.PASS, robots='noindex, follow').replace('<html lang="en-IN">', '<html lang="en">', 1))
