"""v143 (28 Dec 2026), v145: the Premium card, /learn/premium-pass/.

Two cards. The Workshop card (email, name, phone) opens every lesson. The Premium card opens the premium courses, and it is earned in one of two ways:
  1. Finish five lessons (v148). Every finished lesson is a mark on the grey card; after the fifth it turns blue by itself. Nobody has to check anything,
     and nobody has to talk a friend into it. It replaces "bring two people" from v143. The number is LEARN_NEED in Code-Blog and NEED in studio_v135.
  2. Tag the studio. A post on LinkedIn or Instagram that tags NMX Labs; the person pastes the link. The studio looks at it (one email with two buttons,
     or the dashboard) and says yes or not yet. Nobody checks what the post says about us, only that it's there. Meta's spam rules are strict about
     "do this to get that", so the offer stands here and not in our own Instagram posts, and the first way never needs a post.
The rest is in assets/premium-pass.js and in Code-Blog v56 (learn_me, learn_work, learnDecide)."""
import html, json
esc = lambda s: html.escape(str(s), quote=True)
VER = '148'
FAQ = [('What does the Premium card cost?', 'No money. You finish five lessons, or you tell others about Learn in a post.'),
       ('Which lessons count?', 'All of them: the short lessons, the shops on Mill Street and the lessons to read. Any five different ones. A lesson counts when you’ve reached its end.'),
       ('Where do I see how many I have?', 'Here, and after every lesson. The count belongs to your card, so it’s the same on your phone and on your computer.'),
       ('Why five lessons?', 'The premium courses build on what the short lessons teach. After five of them you know how we work, and we know that somebody will use the courses.'),
       ('What do I have to write in the post?', 'Whatever you really think. It has to be public and it has to tag us. We don’t judge what you say, and a like or a follow doesn’t count for anything.'),
       ('Why does the text say that the post opens courses?', 'Because it does, and the people who read you should know. In many countries it’s also a rule that you say what you get for a post.'),
       ('Which link do I paste?', 'The link to the post itself, not to your profile. On LinkedIn, open the three dots on your post and choose “Copy link to post”. On Instagram, tap the share symbol under your post or reel and choose “Copy link”. Stories don’t work, because they’re gone after a day.'),
       ('Can I delete the post later?', 'It’s your post, so yes. Please leave it until you’ve got our answer.'),
       ('I had a pass before 29 December 2026. Do I have to do this?', 'No. If the premium courses were open for you, they stay open. Type the same email address and everything is there.')]
def page(BL, ps, ts=None):
    import studio_v135 as st, school_v137 as sc
    url = '/learn/premium-pass/'; SITE = st.SITE; k = sum(len(c['lessons']) for c in ps); m = sum(c['min'] for c in ps)
    good = sc.FIRST + [x for x in ('light-with-one-lamp', 'write-a-good-prompt', 'crop-a-photo', 'headline-people-can-read', 'sixty-second-script', 'claude-or-chatgpt', 'colour-contrast', 'captions-people-can-read', 'check-what-ai-tells-you', 'fix-a-poster', 'cut-pauses-in-premiere', 'find-the-light') if x not in sc.FIRST]
    by = {l['slug']: l for t in (ts or []) for l in t['lessons']}; picks = ''.join(f'<li data-slug="{x}"{" hidden" if i > 3 else ""}><a href="/learn/{x}/"><b>{esc(by[x]["short"])}</b><span>{by[x]["min"]} min</span></a></li>' for i, x in enumerate([x for x in good if x in by][:12]))
    body = f'''<main class="shp pp">
<header class="pp-top"><div class="wrap pp-h"><div><p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / Premium card</p><h1>The Premium card</h1>
<p class="dek">It opens {st.WORD.get(len(ps), str(len(ps))).lower()} complete courses with {k} lessons, and you don’t pay with money. Finish five lessons and it’s yours, or tag us in a post.</p><p><a class="bx" href="#earn">Get yours</a></p></div>
<div class="pp-v" data-key3="master" data-key3-name aria-hidden="true"><img src="/assets/keys/master.webp?v={VER}" alt="" width="1000" height="760" decoding="async"></div></div></header>
<section class="wrap pp-host" id="earn" aria-label="Get the Premium card">
<div class="pp-first" data-pass-ask><div><h2>First, your Workshop card</h2><p>It takes your email, name and phone number, and it opens every lesson at once. Then finish five of them, and the card turns blue.</p></div><div class="pp-form">{st.pass_form('premium')}</div></div>
<div class="pp-have" data-pp-have hidden><h2>You have the Premium card</h2><p>All {len(ps)} courses are open. Where do you want to begin?</p><p class="pp-b"><button type="button" class="bx bx--l" data-pp-save="master" hidden>Save your card as a picture</button></p><ul>{''.join(f'<li><a href="/learn/{c["slug"]}/">{esc(c["title"])}<span>{len(c["lessons"])} lessons, {c["min"]} min</span></a></li>' for c in ps)}</ul></div>
<div class="pp-desk" data-pp-desk hidden>
<h2 class="pp-t">Five lessons turn it blue</h2><p class="pp-s" data-pp-msg role="status" aria-live="polite"></p>
<div class="pp-2"><section class="pp-w pp-w--1" aria-labelledby="h-w1"><div class="pp-m" data-pp-marks aria-hidden="true">{'<i></i>' * st.NEED}</div><h3 id="h-w1"><b data-pp-count>0 of {st.NEED}</b> lessons done</h3><p data-pp-left>Your first lesson takes about three minutes.</p>
<ol class="pp-nx" data-pp-next>{picks}</ol><p class="pp-b"><a class="bx bx--l" href="/learn/#paths">See all lessons</a></p></section>
<section class="pp-w pp-w--2" aria-labelledby="h-w2"><h3 id="h-w2">In a hurry? Tag us in a post</h3><p>Tell your people about Learn on LinkedIn or Instagram, and paste the link here. A person looks at it, so it can take a day.</p>
<div data-pp-wait hidden><p class="pp-n"><b>We have your link. Thank you.</b> We’ll take a look and write to you by email.</p></div>
<form data-pp-work novalidate><p class="pp-n" data-pp-note hidden></p>
<div class="pp-seg" role="group" aria-label="Where do you want to post?"><button type="button" data-pp-net="linkedin" aria-pressed="true">LinkedIn</button><button type="button" data-pp-net="instagram" aria-pressed="false">Instagram</button></div>
<ol class="pp-st"><li><b>Take your card with you</b><span>It’s a picture with your name on it. A photo or a reel of your own works just as well.</span><button type="button" class="bx bx--l" data-pp-save="house" hidden>Save your card as a picture</button></li>
<li><b>Write what you think, and tag us</b><span>Our tag is <a href="https://www.linkedin.com/company/nmxlabs" target="_blank" rel="noopener" data-pp-tag>NMX Labs</a>. Here’s a start, change it as you like:</span><textarea rows="5" data-pp-text aria-label="Text for your post"></textarea><div class="pp-b"><button type="button" class="bx bx--l" data-pp-ct>Copy the text</button><a class="bx bx--l" href="https://www.linkedin.com/feed/" target="_blank" rel="noopener" data-pp-go>Open LinkedIn</a></div></li>
<li><b>Paste the link to your post</b><input type="url" name="link" inputmode="url" autocomplete="off" placeholder="https://www.linkedin.com/posts/…" aria-label="Link to your post"></li></ol>
<p class="spf-m" data-pp-err role="status" aria-live="polite"></p><button type="submit" class="bx">Send the link</button></form></section></div>
<p class="pp-fine">If you post, please say that the post gets you the Premium card. The text we’ve prepared says it already.</p></div></section>
<section class="pp-c" aria-labelledby="h-c"><div class="wrap"><div class="pp-ch"><h2 id="h-c">What it opens</h2><p>{st.WORD.get(len(ps), len(ps))} courses, about {round(m / 60)} hours in all. Each one is a room in the house, and in each one you finish something real.</p></div>
<a class="pp-hs" href="/learn/#premium"><img src="/assets/studio/house-eve.webp?v={VER}" width="1600" height="1026" alt="The house in the evening, with a lit room for every course" loading="lazy" decoding="async"><span class="bx">Look into the rooms</span></a>
<ul class="pp-cl">{''.join(f'<li><a href="/learn/{c["slug"]}/"><b>{esc(c["title"])}</b><span>{esc(c["short"])}</span></a></li>' for c in ps)}</ul></div></section>
<section class="wrap shq" aria-labelledby="h-faq"><h2 id="h-faq">Good to know</h2><div>{sc.small(FAQ)}</div></section>
</main>
'''
    desc = f'The Premium card opens {len(ps)} courses with {k} lessons on Claude, ChatGPT, 3D websites, reels and AI agents. Finish five short lessons to get it, or tag us in a post.'
    ld = [{'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'The Premium card', 'description': desc, 'url': SITE + url}, sc.crumbs(('Home', '/'), ('Learn', '/learn/'), ('Premium card', url)),
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}]
    BL.wr('learn/premium-pass/index.html', BL.page(url, f'The Premium card: how to open the {len(ps)} premium courses', desc, body, ld, '/learn/', f'{SITE}/assets/studio/still-web.jpg', extra_css=sc.CSS + f'<link rel="stylesheet" href="/assets/premium-pass.css?v={VER}">\n', extra_js=sc.PASS + f'<script defer src="/assets/premium-pass.js?v={VER}"></script>\n').replace('<html lang="en-IN">', '<html lang="en">', 1))
