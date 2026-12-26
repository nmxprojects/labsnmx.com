#!/usr/bin/env python3
"""v139 (26 Dec 2026): what the search audit of 26 December found, put right by the build.

Every correction holds only while the old wording is still there, so anything edited later in the Creator wins, and a second
run changes nothing. No content file has to be uploaded for it.
  fix_content()  before the build reads the posts: clearer titles and openings, and the facts of eight short news stories moved into the posts they belong to
  MERGED         those news stories: they leave the lists, and their old address leads to the post. Take a line out to bring a story back
  HIDDEN         short news stories Google is asked not to list. Readers still see them. Take a line out to undo it
  consent()      last of all, on the finished pages: nothing is measured before a reader has said yes, on every page
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITTEN, NOTES = [], []
DAY = '2026-12-26'


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f: return f.read()
def wr(p, s):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f: f.write(s)
    if p not in WRITTEN: WRITTEN.append(p)


ZOM, SKY, TEN = 'zomato-to-eternal-house-of-brands', 'openai-skydive-usage-limits-the-cost-of-idle-listening', 'ten-minute-food-zepto-cafe-swiggy-bolt-blinkit-bistro'
QC, CFA, REB = 'quick-commerce-brand-war-blinkit-zepto-instamart', 'canva-figma-adobe-ai-design-war', 'rebrand-for-ai-agents-docker-futurebrand'
CORE, JL = 'google-november-2026-core-update-calm-guide', 'john-lewis-christmas-ad-2026-backlash-vs-effectiveness'
A = lambda u, t: '<a href="%s" target="_blank" rel="noopener">%s</a>' % (u, t)
FN = lambda n, k: '<sup class="fn"><a href="#note-%d" id="ref-%d-%s" aria-label="Note %d">%d</a></sup>' % (n, n, k, n, n)

# ------------------------------------------------------------------ 1. titles: post -> old title, old headline, new title, new headline, new description
HEAD = {
 ZOM: ('Zomato to Eternal: Why It Renamed and What Brands Can Learn', 'Why Zomato renamed itself Eternal: the house-of-brands bet behind India’s best-known food app',
       'Zomato Limited is now Eternal: its brands and what they do', 'Zomato Limited is now Eternal Limited: the brands it owns and what they do',
       'Zomato Limited renamed itself Eternal Limited in 2025. It owns Zomato, Blinkit, District and Hyperpure. See what each does and why the app kept its name.'),
 SKY: ('OpenAI Skydive usage limits: background listening', 'OpenAI Skydive usage limits: the cost of idle listening',
       'OpenAI Skydive usage limits: idle listening still counts', 'OpenAI Skydive usage limits: idle listening still uses your allowance',
       'Skydive uses your ChatGPT Work and Codex allowance even when you’re silent. How to mute it, what the 50% pause means and what paid credits cost.'),
 TEN: ('Zepto Cafe vs Swiggy Bolt vs Blinkit Bistro: 10-Minute Food', '10-minute food: Zepto Cafe vs Swiggy Bolt vs Blinkit Bistro, and why only one model is still growing',
       'Zepto Cafe alternatives: Blinkit Bistro vs Swiggy Bolt', 'Zepto Cafe vs Blinkit Bistro vs Swiggy Bolt: the alternatives compared',
       'Looking for something like Zepto Cafe or Bistro? Compare Blinkit Bistro and Swiggy Bolt, how each works, and what happened to Snacc and Zomato Quick.'),
 CORE: ('Google November 2026 Core Update: What to Check, Calmly', 'Google’s November 2026 core update: the calm person’s guide (it’s also Black Friday)',
        'Google November 2026 core update: dates and what to check', 'Google’s November 2026 core update has finished: how to check what changed',
        'Google’s November 2026 core update ran from 10 to 24 November. Which weeks to compare in Search Console, and how to tell a ranking drop from a click drop.'),
}

# ------------------------------------------------------------------ 2. sentences (old, new)
TEXT = {
 ZOM: [
  ('<div class="prose">\n\n<p>On 6 February 2025, Deepinder Goyal sent',
   '<div class="prose">\n\n<p>Zomato Limited, the listed company, is now called Eternal Limited. It owns four businesses: Zomato for food delivery and dining out, Blinkit for quick commerce, District for events, movies and going out, and Hyperpure, which supplies restaurants. The Zomato app and brand kept their name.</p>\n'
   '<p>So why rename the company and leave the app alone? On 6 February 2025, Deepinder Goyal sent'),
  ('the result is a group run by the founder of its biggest business, under a name that belongs to none of them.</p>',
   'the result is a group run by the founder of its biggest business, under a name that belongs to none of them.</p>\n'
   '<p>The numbers explain it. In the June 2026 quarter, Eternal’s revenue reached ₹20,211 crore, nearly triple a year earlier, with a net profit of ₹92 crore. Blinkit made up roughly three quarters of that revenue, and had turned an adjusted EBITDA profit.</p>'),
 ],
 SKY: [
  ('<p>Skydive can use your allowance before it has clicked anything. The meter starts when you type or when Skydive begins listening. The longer it listens or takes action, the more of your included usage it consumes. Background listening counts even when nobody is speaking.',
   '<p>Yes, OpenAI Skydive uses your allowance while you are silent. Background listening counts, and it draws on the same pool as ChatGPT Work and Codex. Mute the microphone when you stop speaking (on a Mac, Command + D switches to typing), and use Stop to end a task. Once the included usage runs out, paid use costs 50 credits a minute at Default speed, or 500 at Fastest, which only Pro 500 has.</p>\n'
   '<p>The meter starts when you type or when Skydive begins listening. The longer it listens or takes action, the more of your included usage it consumes.'),
  ('This is not a guide for Windows users, or for someone expecting an unattended desktop worker to run all day. OpenAI says Windows support is still to come.',
   'The steps here are for a Mac. ' + A('https://letsdatascience.com/news/openai-brings-skydive-voice-control-to-chatgpt-on-windows-46d70c12', 'Skydive came to the Windows app on 18 December 2026') + ', and listening counts there in the same way. This is not a guide for someone expecting an unattended desktop worker to run all day.'),
 ],
 TEN: [
  ('<div class="prose">\n\n<p>In December 2024, India’s delivery apps briefly agreed',
   '<div class="prose">\n\n<p>The two main alternatives to Zepto Cafe are Blinkit Bistro and Swiggy Bolt. Bistro is a separate app that cooks in its own kitchens; in February 2026 it had 45 of them across Delhi NCR and Bengaluru. Bolt sits inside the Swiggy app and picks quick dishes from restaurants near you. Swiggy’s Snacc shut in February 2026, and Zomato dropped its Quick service.</p>\n'
   '<p>Bolt is the one that kept growing: Swiggy says over 12% of its food orders now go through it. The difference was who had to cook.</p>\n<p>In December 2024, India’s delivery apps briefly agreed'),
 ],
 QC: [
  ('Flipkart said its network crossed 1,000 micro-fulfilment centres in July 2026, and Amazon has been expanding Amazon Now city by city.',
   'Flipkart said on 24 June 2026 that its network had crossed 1,000 micro-fulfilment centres in more than 130 cities, against about 750 in March, and it aims for 1,500 by the end of 2026. Amazon has been expanding Amazon Now city by city.'),
  ('<h2>Why “fast” stopped being a brand</h2>',
   '<h2>What changed in 2026</h2>\n'
   '<p>In the April to June quarter, Blinkit handled 331 million orders, nearly three times Instamart’s 115 million. Its orders rose 87% in a year, its dark stores grew from 1,544 to 2,443, and it made an adjusted EBITDA profit of ₹102 crore. About 90% of its net order value now runs on its own inventory, across about 80,000 products (' + A('https://analysis-atlas.com/research/quick-commerce-instant-delivery-market/', 'Analysis Atlas, from Eternal’s shareholder letter') + ').</p>\n'
   '<p>Zepto filed an updated draft prospectus on 8 June, planning to raise ₹8,010 crore. It showed revenue of ₹22,624 crore for the year to March 2026, and an adjusted loss of ₹59.40 on every order in the March quarter, down from ₹95.84 in mid-2023 (' + A('https://brandchanakya.in/india-quick-commerce-and-e-commerce-statistics/', 'Brand Chanakya, from the filing') + '). The listing was then ' + A('https://iposcouter.com/zepto-ipo/', 'put on hold in August') + ', and no new date had been announced when we checked on 26 December 2026.</p>\n\n'
   '<h2>Why “fast” stopped being a brand</h2>'),
  ('where its catalogue and seller base give it an edge.</p>',
   'where its catalogue and seller base give it an edge.</p>\n\n<p>For brands, Blinkit is now less a delivery app than a retailer that owns the shelf. Listings, pricing and in-app ads there behave like modern trade, so plan for them that way.</p>'),
 ],
 CFA: [
  ('Its weakness is price and complexity for people who just need a poster.</p>',
   'Its weakness is price and complexity for people who just need a poster.</p>\n\n<p>Buzz was announced in May 2025 and has been in open beta since. Designers build approved templates, and marketers fill them in, even thousands at once from a spreadsheet. It comes with Figma’s content seat, from $8 a month, which also covers Slides, FigJam and the Sites CMS. If your team already works in Canva, switching costs time for little gain.</p>'),
 ],
 REB: [
  ('without throwing away fifteen years of recognition.</p>',
   'without throwing away more than a decade of recognition.</p>\n<p>The work was designed with the branding firm Motto, and it arrived with products behind it: new Sandboxes and AI Governance offerings, and Docker Desktop 4.100.0 in the new look. Developer reaction has been mixed. Plenty of comments say the new whale takes a second look to read.</p>'),
  ('But the core point is hard to argue with.</p>',
   'But the core point is hard to argue with.</p>\n<p>The relaunch, 27 years after FutureBrand was founded, came with its own new identity: the line “Always Unmistakable”, an angled F that works as a flexible system, a typeface called Future Display and a sonic identity. One figure the report leans on: 44% of a large brand’s paid advertising creative is now made by creators outside the company, according to CreatorIQ in May 2026.</p>'),
 ],
 JL: [
  ('strongest festive result since Excitable Edgar in 2019</mark><sup class="fn"><a href="#note-1" id="ref-1-2" aria-label="Note 1">1</a></sup>.</p>',
   'strongest festive result since Excitable Edgar in 2019</mark><sup class="fn"><a href="#note-1" id="ref-1-2" aria-label="Note 1">1</a></sup>.</p>\n<p>The detail behind the score: only 6% of viewers really disliked the ad, and only 15% of those tested recalled the children as rude. Excitable Edgar scored 5.9 in 2019. Not everyone was won over, though. Kantar said the ad lacked the emotional punch of past campaigns.</p>'),
 ],
 CORE: [
  ('right before the biggest shopping week of the year. Rankings wobble during a rollout, and most of the advice you’ll read this week will make it worse. Here’s what to check, when, and what to leave alone.',
   'and finished on 24 November, right before Black Friday. Here’s which weeks to compare, what to check, and what to leave alone.'),
  ('Google began rolling out its November 2026 core update on 10 November, for all sites and languages, and said it could take up to two weeks. It’s the third core update of 2026.',
   'Google’s November 2026 core update started on 10 November and finished on 24 November. It covered all sites and languages, and was the third core update of 2026.'),
  ('Don’t judge anything mid-rollout. Google’s advice is to wait until it finishes, then compare a full week afterwards with a week before it started.',
   'Google’s advice is to compare a full week after the update with a week before it: here, 25 November to 1 December with 3 to 9 November.'),
  ('ignore anyone selling a guaranteed “recovery” mid-rollout.', 'ignore anyone selling a guaranteed “recovery”.'),
  ('<p>Happy Black Friday. Google would like you to know that your rankings may move around a bit this week. It’s a regular update. Nothing to worry about. Totally normal timing.</p>\n<p>I’m being slightly unfair; Google doesn’t plan core updates around retail calendars. But if you run a brand site and your traffic is twitchy right now, here’s the calm version of what’s happening and what to do about it.</p>',
   '<p>Google’s November 2026 core update started on 10 November and finished on 24 November, after nearly 14 days (' + A('https://status.search.google.com/', 'Google Search Status Dashboard') + '). That was longer than March (12 days and four hours) and May (11 days and 21 hours). To see what it did to your site, compare 25 November to 1 December with 3 to 9 November, and remember that Black Friday falls in the later week.</p>\n'
   '<p>If you run a brand site and your traffic moved, here’s the calm version of what happened and what to do about it. A separate core update followed from 2 to 18 December, and took 16 days, so a change in those weeks may belong to that one.</p>'),
  ('<p>Treat those two weeks as the minimum wait before you judge anything, not as a deadline for a fix.</p>\n\n', ''),
  (' Check the Search Status Dashboard for the official completion date; Google adds it to the same incident page when the rollout ends.', ''),
  ('<li><a href="#dont">What not to do this week</a></li>', '<li><a href="#dont">What not to do</a></li>'),
  ('<h2 id="dont">What not to do this week</h2>\n<ul>\n<li><strong>Don’t rewrite your site mid-rollout.</strong> Rankings arrive in waves. Changing pages while things are moving makes it impossible to know what helped.</li>',
   '<h2 id="dont">What not to do</h2>\n<ul>\n<li><strong>Don’t rewrite your site during a rollout.</strong> Rankings arrive in waves. Changing pages while things are moving makes it impossible to know what helped.</li>'),
  ('It’s Black Friday week. Seasonality, ad spend and email campaigns all move traffic too.', 'The week after it was Black Friday week. Seasonality, ad spend and email campaigns all move traffic too.'),
  ('<li>Note the start date (10 November) and the official end date from the dashboard.</li>\n<li>Compare clicks and impressions for the week after the end date against 3 to 9 November.</li>',
   '<li>Note the dates: it ran from 10 to 24 November.</li>\n<li>Compare clicks and impressions for 25 November to 1 December against 3 to 9 November.</li>'),
  ('The rollout hadn’t been marked complete when we wrote this, so we haven’t quoted an end date.', 'The rollout ended after we first wrote this, and we added the end date on 26 December 2026.'),
  ('Breathe. Note the dates, wait for the rollout to end, then measure properly.', 'Breathe. Note the dates, compare the right weeks, then measure properly.'),
  ('And if someone emails you this week promising', 'And if someone emails you promising'),
  ('Google said the rollout applies to all sites and languages and may take up to two weeks to complete.', 'It finished on 24 November 2026, after nearly 14 days, and applied to all sites and languages.'),
 ],
}

# ------------------------------------------------------------------ 3. news stories
MERGED = {   # story -> (post, a sentence the post must carry before the old address gives way)
 'blinkit-s-founder-now-runs-eternal': (ZOM, '₹20,211 crore'),
 'blinkit-s-lead-keeps-widening': (QC, '331 million orders'),
 'zepto-s-ipo-paperwork-moves-ahead': (QC, '₹8,010 crore'),
 'flipkart-minutes-passes-1-000-fulfilment-centres': (QC, 'more than 130 cities'),
 'figma-pushes-into-marketing-assets': (CFA, 'from $8 a month'),
 'docker-drops-the-box-carrying-whale-for-run-on-trust': (REB, 'branding firm Motto'),
 'futurebrand-says-the-finished-brand-is-over': (REB, 'Always Unmistakable'),
 'google-starts-its-november-2026-core-update': (CORE, 'finished on 24 November'),
 'john-lewis-s-christmas-ad-hated-online-loved-by-the-testers': (JL, 'only 6% of viewers'),
}
HIDDEN = {
 'grok-bot-traces-celebrity-eye-movements-but-misses-the-harde', 'koto-gives-giffgaff-a-signpost-led-rebrand', 'samsung-and-intel-bring-ai-courses-to-indian-youth',
 'apple-gives-health-an-ai-makeover-in-ios-27-3', 'swiggy-recognises-sponsored-listing-ad-revenue-on-user-engag', 'google-s-september-spam-update-finishes-after-14-days',
 'gta-vi-lands-and-so-does-an-influencer-kit-with-bite', 'gemini-agent-goes-global-for-businesses-with-openai-models-d', 'how-how-becomes-how-how-with-a-website-built-for-ai-search',
 'maker-s-mark-gets-a-new-identity-dipped-in-red-wax',
}
_M = None


def merged():
    """{story id: '/blog/post/'}, only for posts that are there and carry the story's facts"""
    global _M
    if _M is None:
        _M = {}
        for i, (slug, sure) in MERGED.items():
            try:
                if sure in rd('blog/%s/index.html' % slug): _M[i] = '/blog/%s/' % slug
                else: NOTES.append('the story %s stays: its facts are not in the post' % i)
            except Exception: pass
    return _M


def old_addresses():
    """A story that moved: its address leads to the post (GitHub Pages has no server redirects)."""
    for i, to in merged().items():
        u = 'https://labsnmx.com' + to; p = 'news/%s/index.html' % i
        s = ('<!DOCTYPE html>\n<html lang="en-IN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
             '<title>This story has moved | NMX Labs</title><link rel="canonical" href="%s"><meta http-equiv="refresh" content="0; url=%s"></head>'
             '<body><p>This story is now part of <a href="%s">our full article</a>.</p></body></html>\n' % (u, to, to))
        os.makedirs(os.path.join(ROOT, 'news', i), exist_ok=True)
        if not os.path.exists(os.path.join(ROOT, p)) or rd(p) != s: wr(p, s)


def fix_content():
    """The posts themselves, and what content/posts.json says about them."""
    E = lambda t: html.escape(t, quote=True); done = {}
    for slug in dict.fromkeys(list(TEXT) + list(HEAD)):
        p = 'blog/%s/index.html' % slug
        if not os.path.exists(os.path.join(ROOT, p)): continue
        s = t = rd(p)
        for a, b in TEXT.get(slug, []):
            if b and b in s: continue
            s = s.replace(a, b)
        if slug in HEAD:
            ot, oh, nt, nh, nd = HEAD[slug]
            m = re.search(r'<title>(.*?)</title>', s, re.S)
            if m and html.unescape(m.group(1)).replace(' | NMX Labs', '').strip() == ot:
                s = s[:m.start(1)] + html.escape(nt, quote=False) + s[m.end(1):]
                s = re.sub(r'(<meta name="description" content=")[^"]*', lambda x: x.group(1) + E(nd), s, count=1)
                s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda x: x.group(1) + E(nh), s, count=1)
                s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda x: x.group(1) + E(nd), s, count=1)
                i = s.find('"headline": "%s"' % oh)                      # and what the page tells search engines about itself
                if i > 0: s = s[:i] + re.sub(r'("description": ")(?:[^"\\\\]|\\\\.)*', lambda x: x.group(1) + nd, s[i:], count=1)
            s = s.replace('<h1>%s</h1>' % oh, '<h1>%s</h1>' % nh)
            for k in ('"headline": "%s"', '"name": "%s"', '"title":"%s"'): s = s.replace(k % oh, k % nh)
        if s != t: wr(p, s); done[slug] = 1
    p = 'content/posts.json'
    try: P = json.loads(rd(p))
    except Exception: P = None
    if isinstance(P, list) and done:
        for x in P:
            sl = x.get('slug')
            if sl not in done: continue
            if sl in HEAD and x.get('title') == HEAD[sl][1]: x['title'] = HEAD[sl][3]
            for a, b in TEXT.get(sl, []):
                x['dek'] = str(x.get('dek') or '').replace(a, b); x['takeaways'] = [str(k).replace(a, b) for k in x.get('takeaways') or []]
            if str(x.get('modified') or '') < DAY: x['modified'] = DAY
        wr(p, json.dumps(P, ensure_ascii=False, indent=1) + '\n')
    NOTES.append('%d posts with clearer titles or added facts, %d news stories moved into posts, %d kept out of Google' % (len(done), len(merged()), len(HIDDEN)))


# ------------------------------------------------------------------ 4. ask first, on every page
DEFAULT = """<!-- NMX consent mode: everything off until the reader says yes (assets/cookie-consent.js asks) -->
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
(function(){var c=null;try{c=JSON.parse(localStorage.getItem('nmx-consent')||'null');}catch(e){}
if(!c||c.v!==1)c={v:1,analytics:false,ads:false};window.NMX_CONSENT=c;
var a=c.analytics?'granted':'denied',d=c.ads?'granted':'denied';
gtag('consent','default',{ad_storage:d,ad_user_data:d,ad_personalization:d,analytics_storage:a,functionality_storage:'granted',security_storage:'granted',wait_for_update:500});})();</script>
"""
HOLD = "if(!(window.NMX_CONSENT&&window.NMX_CONSENT.ads))fbq('consent','revoke');   // until the reader accepts\n"
ASK = '<script defer src="/assets/cookie-consent.js?v=1"></script>\n'
SKIP = ('dashboard', '_scheduled', '_remove', '_phone-app', 'content', 'scripts', 'email-previews', 'icon-library', 'node_modules')


def patch(s):
    if '<html amp' in s[:600] or '<html ⚡' in s[:600]:          # Web Stories: no room to ask, so no Google Analytics cookie and no Meta Pixel; our own visit count stays
        return re.sub(r'[ \t]*<amp-analytics type="(?:gtag|facebookpixel)".*?</amp-analytics>\n?', '', s, flags=re.S)
    if not re.search(r'fbevents\.js|googletagmanager\.com/gtag|adsbygoogle\.js', s): return s
    if not re.search(r"""['"]consent['"]\s*,\s*['"]default['"]""", s):
        m = re.search(r'<meta[^>]+charset[^>]*>\n?', s, re.I) or re.search(r'<head[^>]*>\n?', s, re.I)
        if m: s = s[:m.end()] + DEFAULT + s[m.end():]
    if not re.search(r"""fbq\(\s*['"]consent['"]\s*,\s*['"]revoke['"]""", s): s = re.sub(r"""fbq\(\s*['"]init['"]""", lambda m: HOLD + m.group(0), s, count=1)
    s = re.sub(r'<noscript>(?:\s*<img[^>]*facebook\.com/tr[^>]*>)+\s*</noscript>', '<noscript></noscript>', s)          # a picture that counts people who can't be asked
    if 'src="/assets/cookie-consent.js' not in s and '</head>' in s: s = s.replace('</head>', ASK + '</head>', 1)
    return s


def consent():
    n = 0
    for d, ds, fs in os.walk(ROOT):
        if d == ROOT: ds[:] = [x for x in ds if x not in SKIP and not x.startswith('.')]
        for f in fs:
            if not f.endswith('.html'): continue
            p = os.path.relpath(os.path.join(d, f), ROOT)
            try: s = rd(p)
            except Exception: continue
            t = patch(s)
            if t != s: wr(p, t); n += 1
    NOTES.append('%d pages now wait for the reader’s yes' % n)
