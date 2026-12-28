"""v143 (28 Dec 2026): the Premium pass, /learn/premium-pass/.

Two passes. The studio pass (email, name, phone) opens every lesson. The Premium pass opens the five premium courses, and it is earned:
  1. Bring two people. A personal link; when two people who came through it have each finished a lesson, Premium opens by itself.
  2. Show what you made. A picture or a link and a few sentences. The studio looks at it (one email with two buttons, or the dashboard) and says yes or not yet.
Nobody has to like, tag, follow or post in public: Instagram and Facebook treat "share to unlock" as spam, and it could cost the studio its accounts.
The rest is in assets/premium-pass.js and in Code-Blog v52 (learn_me, learn_work, learnDecide)."""
import html, json
esc = lambda s: html.escape(str(s), quote=True)
VER = '144'
FAQ = [('What does Premium cost?', 'No money. You pay with something that helps us: two people who learn with us, or a piece of your own work that shows what the lessons are good for.'),
       ('When does a person I invited count?', 'When they came through your link, got their own studio pass and finished their first lesson. You can see here how many have. We don’t show you who they are.'),
       ('What can I send as my work?', 'Anything you made with the help of a lesson: a photo before and after, a poster, a cut video, a prompt with its result, a page. It doesn’t have to be perfect. It has to be yours.'),
       ('Do I have to post it or tag you?', 'No. A like, a tag or a public post is never needed, and it doesn’t improve your chances. If you’ve posted your work already, you can simply send us the link.'),
       ('What happens to my picture?', 'It reaches us in one email. We look at it and answer you. We show it on this site only if you tick the box for that, and you can change your mind at any time.'),
       ('I signed up before 29 December 2026. Do I have to do this?', 'No. You were promised the premium courses, and you keep them. Type the same email address and everything is open.')]
def page(BL, ps):
    import studio_v135 as st, school_v137 as sc
    url = '/learn/premium-pass/'; SITE = st.SITE; k = sum(len(c['lessons']) for c in ps); m = sum(c['min'] for c in ps)
    ts = sc.data(); lessons = ''.join(f'<optgroup label="{esc(t["title"])}">' + ''.join(f'<option>{esc(l["short"])}</option>' for l in t['lessons']) + '</optgroup>' for t in ts)
    try: import cases_v142 as mc; cs = mc.data(); lessons = '<optgroup label="Mill Street">' + ''.join(f'<option>{esc(c["short"])}</option>' for c in cs) + '</optgroup>' + lessons
    except Exception: pass
    card = lambda cls, t, s: f'<div class="ppc {cls}"><img src="/assets/nmx-logo{"" if cls == "ppc--g" else "-white"}.png" alt="" width="75" height="28"><b>{t}</b><span>{s}</span></div>'
    body = f'''<main class="shp pp">
<header class="wrap pp-h"><div><p class="crumbs"><a href="/">Home</a> / <a href="/learn/">Learn</a> / Premium pass</p><h1>The Premium pass</h1>
<p class="dek">It opens five complete courses with {k} lessons, and you don’t pay with money. Bring two people, or show us something you made.</p><p><a class="bx" href="#earn">Get yours</a></p></div>
<div class="pp-v" aria-hidden="true">{card('ppc--s', 'Studio pass', 'Every lesson')}{card('ppc--g', 'Premium pass', 'The five courses')}</div></header>
<section class="wrap pp-host" id="earn" aria-label="Get the Premium pass">
<div class="pp-first" data-pass-ask><div><h2>First, your studio pass</h2><p>It takes your email, name and phone number, and it opens every lesson at once. After that you’ll find your two ways to Premium right here.</p></div><div class="pp-form">{st.pass_form('premium')}</div></div>
<div class="pp-have" data-pp-have hidden><h2>Your Premium pass is open</h2><p>All five courses are yours. Where do you want to begin?</p><ul>{''.join(f'<li><a href="/learn/{c["slug"]}/">{esc(c["title"])}<span>{len(c["lessons"])} lessons, {c["min"]} min</span></a></li>' for c in ps)}</ul></div>
<div class="pp-desk" data-pp-desk hidden>
<h2 class="pp-t">Choose one way</h2><p class="pp-s" data-pp-msg role="status" aria-live="polite"></p>
<div class="pp-2"><section class="pp-w" aria-labelledby="h-w1"><h3 id="h-w1">Bring two people</h3><p>Send your link to people who’d enjoy the lessons. When two of them have finished their first lesson, Premium opens by itself, for you and without waiting.</p>
<label class="pp-l">Your link<input type="text" readonly data-pp-link value="" aria-label="Your personal link"></label>
<div class="pp-b"><button type="button" class="bx" data-pp-copy>Copy the link</button><a class="bx bx--l" data-pp-wa target="_blank" rel="noopener" href="#">WhatsApp</a><a class="bx bx--l" data-pp-mail href="#">Email</a></div>
<div class="pp-p" data-pp-people><i></i><i></i><p><b data-pp-ready>0 of 2</b> <span data-pp-joined>Nobody has joined yet.</span></p></div></section>
<section class="pp-w pp-w--2" aria-labelledby="h-w2"><h3 id="h-w2">Show what you made</h3><p>Take something from a lesson, make your own version, and send it to us. A person looks at it, so it can take a day or two.</p>
<div data-pp-wait hidden><p class="pp-n"><b>We have it. Thank you.</b> We’ll look at it and write to you by email.</p></div>
<form data-pp-work novalidate><p class="pp-n" data-pp-note hidden></p>
<label class="pp-l">Which lesson helped you?<select name="lesson"><option value="">Choose a lesson</option>{lessons}</select></label>
<label class="pp-l">What did you make, and what did you change?<textarea name="how" rows="4" maxlength="900" placeholder="Two or three sentences are enough."></textarea></label>
<div class="pp-f"><label class="pp-u"><input type="file" accept="image/*" name="pic"><span data-pp-pic>Add a picture</span></label><img alt="Your picture" data-pp-prev hidden></div>
<label class="pp-l">Is it online? Then paste the link. <span>(Optional)</span><input type="url" name="link" inputmode="url" placeholder="https://"></label>
<label class="chk"><input type="checkbox" name="show"><span>You may show my work on labsnmx.com with my first name. (Optional)</span></label>
<p class="spf-m" data-pp-err role="status" aria-live="polite"></p><button type="submit" class="bx">Send it to the studio</button></form></section></div>
<p class="pp-fine">When you recommend us, please say that your link helps you get Premium. The message we’ve prepared says it already.</p></div></section>
<section class="pz pp-c" aria-labelledby="h-c"><div class="wrap"><div class="pre-list"><div class="pz-h"><h2 id="h-c">What it opens</h2><p>Five courses, {m} minutes in all. In each one you finish something real.</p></div>
<ul class="pre-cards">{''.join(f'<li><a href="/learn/{c["slug"]}/">{st.PIC(c["room"], "")}<span class="pc-k">{st.PRE}<span>{len(c["lessons"])} lessons, {c["min"]} min</span></span><h3>{esc(c["title"])}</h3><p>{esc(c["short"])}</p></a></li>' for c in ps)}</ul></div></div></section>
<section class="wrap shq" aria-labelledby="h-faq"><h2 id="h-faq">Good to know</h2><div>{sc.small(FAQ)}</div></section>
</main>
'''
    desc = f'The Premium pass opens five courses with {k} lessons on 3D websites, reels, AI agents and more. Get it by bringing two people or by showing something you made.'
    ld = [{'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'The Premium pass', 'description': desc, 'url': SITE + url}, sc.crumbs(('Home', '/'), ('Learn', '/learn/'), ('Premium pass', url)),
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}]
    BL.wr('learn/premium-pass/index.html', BL.page(url, 'The Premium pass: how to open the five premium courses', desc, body, ld, '/learn/', f'{SITE}/assets/studio/still-web.jpg', extra_css=sc.CSS + f'<link rel="stylesheet" href="/assets/premium-pass.css?v={VER}">\n', extra_js=sc.PASS + f'<script defer src="/assets/premium-pass.js?v={VER}"></script>\n').replace('<html lang="en-IN">', '<html lang="en">', 1))
