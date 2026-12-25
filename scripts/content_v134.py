#!/usr/bin/env python3
"""v134 (25 Dec 2026): what the 61 checks against Google's guidance found, put right by the build.

Every correction holds only while the old wording is still there, so anything edited later in the Creator wins, and a second
run changes nothing. No content file has to be uploaded for it.
  fix_content()  before the build reads the posts: sentences that had aged, leftover instructions, headings that ask the question
  SOURCES        read by build_learn.py: where each lesson's facts come from (a lesson's own "sources" field wins)
  finish()       on the finished pages: titles and descriptions that fit, how AI was used, share pictures
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
WRITTEN, NOTES = [], []


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f: return f.read()
def wr(p, s):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f: f.write(s)
    if p not in WRITTEN: WRITTEN.append(p)


# ------------------------------------------------------------------ 1. sentences and headings
CRIC = 'https://www.cricinfo.com/series/asia-cup-rising-stars-50-overs-2026-27-1562333/pakistan-a-vs-sri-lanka-a-final-1562356/live-cricket-score'
ASIA = 'asia-cup-2026-cricket-sponsorship-brands'
TEXT = {
 'blog/' + ASIA + '/index.html': [
  ('The current Rising Stars tournament features eight teams and 15 matches, running from 19 to 29 November in Doha.', 'The 2026 Rising Stars tournament had eight teams and 15 matches, and ran from 19 to 29 November in Doha.'),
  ('The current Asia Cup has a different kind of brand story', 'The Rising Stars Asia Cup has a different kind of brand story'),
  ('The DP World Asia Cup Rising Stars is being played in Doha from 19 to 29 November.', 'The DP World Asia Cup Rising Stars was played in Doha from 19 to 29 November 2026.'),
  ('Eight teams are competing across 15 matches, with', 'Eight teams competed across 15 matches, with'),
  ('The semi-finals are scheduled for 26 and 27 November, followed by the final on 29 November.<sup class="fn"><a href="#note-2" id="ref-2" aria-label="Note 2">2</a></sup>',
   'In the final on 29 November, Sri Lanka A beat Pakistan A by one wicket.<sup class="fn"><a href="#note-2" id="ref-2" aria-label="Note 2">2</a></sup><sup class="fn"><a href="#note-4" id="ref-4" aria-label="Note 4">4</a></sup>'),
  ('Excitel’s branding is scheduled for the pitch mat', 'Excitel’s branding was planned for the pitch mat'),
  ('Matches are being shown on Sony Sports Network and Sony LIV.', 'Matches were shown on Sony Sports Network and Sony LIV.'),
  ('<p>[Cover image placeholder: a wide, editorial photograph of a cricket ground in Doha, with the pitch and boundary advertising visible. Keep the image unbranded unless approved event photography is available.]</p>\n', ''),
  ('<p>Caption: The Asia Cup Rising Stars puts emerging Asian cricketers in front of a regional audience, while brands compete for a place in the match-day picture.</p>\n', ''),
  ('<a class="back" href="#ref-3" aria-label="Back to note 3 in the text">↩</a></li></ol>',
   '<a class="back" href="#ref-3" aria-label="Back to note 3 in the text">↩</a></li><li id="note-4"><a href="' + CRIC + '" target="_blank" rel="noopener">ESPNcricinfo, 29 November 2026: scorecard and result of the final. Read source</a> <a class="back" href="#ref-4" aria-label="Back to note 4 in the text">↩</a></li></ol>\n<p class="notes-meta">Updated 25 December 2026: the tournament is over, so its dates now stand in the past and the result of the final is in.</p>')],
 'blog/latest-adobe-ai-updates-november-2026/index.html': [
  ('<p>Eleven days ago Adobe spent its <a href="/blog/adobe-max-2026-what-it-means-for-indian-brands/">MAX 2026 keynote</a> on agents,', '<p>On 10 November 2026 Adobe spent its <a href="/blog/adobe-max-2026-what-it-means-for-indian-brands/">MAX 2026 keynote</a> on agents,'),
  ('who want to know what to open this week, not what Adobe hopes', 'who want to know what they can open already, not what Adobe hopes'),
  ('Adobe’s Black Friday offer gives first-time subscribers 57% off the first year of Creative Cloud Pro. In the US that is $29.99 a month', 'Adobe’s Black Friday offer, which ended on 27 November 2026, gave first-time subscribers 57% off the first year of Creative Cloud Pro. In the US that was $29.99 a month')],
 'blog/one-indian-brand-two-ai-search-scores-and-a-44-point-gap/index.html': [
  ('A second product arrived two days ago:', 'A second product had arrived two days before that:')],
 'blog/adobe-max-2026-sneaks-explained/index.html': [
  ('<h2>Would change our week</h2>', '<h2>Which Sneaks would change our week?</h2>'), ('<h2>The pattern worth noticing</h2>', '<h2>What do the ten Sneaks have in common?</h2>')],
 'blog/packaging-label-rules-india-d2c/index.html': [
  ('<h2>The mandatory declarations</h2>', '<h2>What must every pack in India show?</h2>'), ('<h2>Online listings count too</h2>', '<h2>Do online listings need the same details?</h2>')],
 'content/learn/first-edit-free-editors.html': [
  ('with no watermark on the free version at the time of writing.', 'with no watermark on the free version (checked in December 2026).'),
  ('<h2>Free editors worth learning</h2>', '<h2>Which free editors are worth learning?</h2>')],
 'content/learn/titles-and-thumbnails.html': [
  ('<p>Make it 1280 × 720 pixels, a 16:9 rectangle, under 2 MB, as a JPG or PNG. Custom thumbnails need a verified account;',
   '<p>Make it a 16:9 rectangle, as a JPG, GIF or PNG. YouTube now asks for 3840 × 2160 pixels, with a width of 640 as the least it takes. The file can be up to 50 MB from a computer and 2 MB from a phone. Custom thumbnails need a verified account;'),
  ('<p>YouTube Studio has a Test &amp; Compare feature that shows different thumbnails to different viewers and picks the one people watch most. If your channel has it, make',
   '<p>YouTube Studio can test up to three titles and thumbnails against each other, and then shows everyone the one that earned the most watch time. If your channel has it, make'),
  ('<h2>Thumbnails</h2>', '<h2>What makes a thumbnail work?</h2>')],
 'content/learn/ai-visibility-check.html': [('<h2>Ask four tools</h2>', '<h2>Which AI tools should you ask?</h2>')],
 'content/learn/colour-and-type-system.html': [('<h2>Check the contrast</h2>', '<h2>How much contrast does text need?</h2>')],
 'content/learn/first-campaign-small-budget.html': [('<h2>The setup</h2>', '<h2>How should you set up a ₹500 campaign?</h2>')],
 'content/learn/five-numbers-that-matter.html': [('<h2>The five</h2>', '<h2>Which five numbers matter?</h2>')],
 'content/learn/proof-structure-freshness.html': [('<h2>Freshness</h2>', '<h2>How often should you update a page?</h2>')],
 'content/learn/shooting-educational-videos.html': [('<h2>Pick the format that fits the subject</h2>', '<h2>Which format fits your subject?</h2>')],
 'content/learn/write-answer-first-pages.html': [('<h2>The shape of an answer-first page</h2>', '<h2>What does an answer-first page look like?</h2>')],
 'content/learn/youtube-analytics-weekly-routine.html': [('<h2>The 30-minute weekly routine</h2>', '<h2>What does the 30-minute weekly routine look like?</h2>')],
 'content/learn/youtube-rules-to-follow.html': [('<h2>Community Guidelines and strikes</h2>', '<h2>How do Community Guidelines strikes work?</h2>')],
 'content/learn/creative-is-the-targeting.html': [
  ('<h2>Why creative became targeting</h2>', '<h2>Why did creative become the targeting?</h2>')],
 'content/news.json': [("That accounting distinction matters for Chadha's argument because it describes", "That accounting distinction matters because it describes")],
 'editorial-standards/index.html': [('We publish no more than two posts a day.', 'We publish no more than four posts a day.')],
}
DATED = {ASIA: '2026-12-25'}                              # only where the facts on the page really changed
AFTER = {'creative-is-the-targeting': '<p>Want the technical side? Our post explains <a href="/blog/meta-andromeda-creative-diversity/">what Andromeda is and how it picks ads</a>.</p>'}


def fix_content():
    n = 0
    for p, L in TEXT.items():
        if not os.path.exists(os.path.join(ROOT, p)): continue
        s = t = rd(p)
        for a, b in L: s = s.replace(a, b)
        if s != t: wr(p, s); n += 1
    p = 'content/posts.json'
    try: P = json.loads(rd(p))
    except Exception: P = None
    if isinstance(P, list):
        ch = False
        for x in P:
            for a, b in TEXT.get('blog/%s/index.html' % x.get('slug'), []):
                tk = [str(k).replace(a, b) for k in x.get('takeaways') or []]
                if tk != (x.get('takeaways') or []):
                    x['takeaways'] = tk; ch = True
                    if x['slug'] in DATED and str(x.get('modified') or '') < DATED[x['slug']]: x['modified'] = DATED[x['slug']]
        if ch: wr(p, json.dumps(P, ensure_ascii=False, indent=1) + '\n')
    NOTES.append('%d pages with corrected sentences or headings' % n)


# ------------------------------------------------------------------ 2. where the lessons' facts come from
H = 'https://support.google.com/youtube/answer/'
M = 'https://www.facebook.com/business/help/'
LEARN = ('Meta Business Help Centre: about the learning phase', M + '112167992830700')
EDITS = ('Meta Business Help Centre: significant edits and the learning phase', M + '316478108955072')
AUCT = ('Meta Business Help Centre: about ad auctions', M + '430291176997542')
FATIG = ('Meta Business Help Centre: creative fatigue', M + '1346816142327858')
FREQ = ('Meta Business Help Centre: frequency', M + '1546570362238584')
ANDRO = ('Engineering at Meta, 2 December 2024: Meta Andromeda', 'https://engineering.fb.com/2024/12/02/production-engineering/meta-andromeda-advantage-automation-next-gen-personalized-ads-retrieval-engine/')
GAI = ('Google Search Central: optimising for generative AI features', 'https://developers.google.com/search/docs/fundamentals/ai-optimization-guide')
GHC = ('Google Search Central: helpful, reliable, people-first content', 'https://developers.google.com/search/docs/fundamentals/creating-helpful-content')
ENC = ('YouTube Help: recommended upload settings', H + '1722171')
PERF = ('YouTube Help: understand your content performance', H + '12220281')
SOURCES = {
 'you-dont-need-an-iphone': [ENC],
 'youtube-rules-to-follow': [('YouTube Help: Community Guidelines strike basics', H + '2802032'), ('YouTube Help: channel monetisation policies', H + '1311392'), ('YouTube Help: disclosing AI-made content', H + '14328491'), ('YouTube Help: paid product placements, sponsorships and endorsements', H + '154235')],
 'shooting-educational-videos': [('YouTube Help: upload videos, with chapters', H + '57407')],
 'first-edit-free-editors': [('VideoDubber, 1 December 2026: where CapCut is blocked', 'https://videodubber.ai/blogs/capcut-ban-status'), ENC],
 'titles-and-thumbnails': [('YouTube Help: add custom thumbnails', H + '72431'), ('YouTube Help: A/B test titles and thumbnails', H + '16391400')],
 'shorts-and-long-form': [('YouTube Help: create YouTube Shorts', H + '10343433'), ('YouTube Help: Partner Programme overview and eligibility', H + '72851')],
 'youtube-monetisation-basics': [('YouTube Help: Partner Programme overview and eligibility', H + '72851'), ('YouTube Help: changes from 1 February 2027', H + '12843009'), ('YouTube Help: the expanded Partner Programme', H + '13429240')],
 'youtube-analytics-weekly-routine': [PERF, ('YouTube Help: click-through rate and impressions', H + '16767369')],
 'colour-and-type-system': [('W3C: understanding contrast (minimum)', 'https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html')],
 'creative-is-the-targeting': [AUCT, LEARN, ANDRO],
 'five-numbers-that-matter': [FREQ, AUCT],
 'thirty-minute-weekly-routine': [EDITS, FATIG],
 'one-idea-ten-ads': [ANDRO, FATIG],
 'first-campaign-small-budget': [LEARN, EDITS],
 'how-ai-search-picks-sources': [('OpenAI: overview of its crawlers', 'https://developers.openai.com/api/docs/bots'), ('Perplexity: its crawlers', 'https://docs.perplexity.ai/docs/resources/perplexity-crawlers'), GAI],
 'write-answer-first-pages': [GHC, GAI],
 'proof-structure-freshness': [GHC, GAI],
 'ai-visibility-check': [('Google Search Central, December 2026: clicks from AI features in Search Console', 'https://developers.google.com/search/blog/2026/12/search-generative-ai-insights'), GAI],
 'structured-data-that-helps': [GAI, ('Google Search Central: documentation updates', 'https://developers.google.com/search/updates')],
}

METHOD = {'the-one-sentence-brand', 'a-logo-that-survives-small', 'brand-voice-in-five-rules', 'one-page-brand-guidelines', 'light-and-sound-on-a-budget', 'recipe-for-a-good-video'}


def lesson_sources(x, body):
    if re.search(r'<h2[^>]*>\s*(Notes and sources|Sources)\s*</h2>', body): return ''
    L = [((y.get('title') or y.get('source') or y.get('url')), y.get('url')) if isinstance(y, dict) else tuple(y) for y in (x.get('sources') or SOURCES.get(x['slug']) or [])]
    L = [(a, u) for a, u in L if str(u or '').startswith('https://')]
    more = AFTER.get(x['slug'], '')
    if not L: return more + ('\n<p class="notes-meta notes-method">This lesson describes a way of working. It quotes no outside figures, so there are no sources to list.</p>\n' if x['slug'] in METHOD else '')
    return more + '\n<h2 id="notes" class="notes-h">Sources</h2>\n<ol class="notes">' + ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (html.escape(u, quote=True), html.escape(a)) for a, u in L) + '</ol>\n'


# ------------------------------------------------------------------ 3. how AI was used, said where the reader is
AI_LINE = 'AI tools help us with research and first drafts. We check the facts against their sources before anything goes live.'
AI_HTML = '<span class="ai-how">' + AI_LINE + '</span>'


def ai_note(s):
    """Posts: after the line about corrections."""
    if 'class="ai-how"' in s: return s
    return re.sub(r'(<p class="notes-meta">Spotted an error\?(?:(?!</p>).)*?)(</p>)', lambda m: m.group(1) + ' ' + AI_HTML + m.group(2), s, count=1, flags=re.S)


# ------------------------------------------------------------------ 4. titles and descriptions that fit (old wording, new wording)
def _pairs():
    try: return json.loads(rd('scripts/titles_v134.json'))
    except Exception: return {}


def finish():
    J = _pairs(); c = dict(t=0, d=0, a=0, p=0)
    for u, x in J.items():
        rel = u.lstrip('/') + 'index.html'
        if not os.path.exists(os.path.join(ROOT, rel)): continue
        s = t = rd(rel)
        if x.get('t'):
            old, new = x['t']; m = re.search(r'<title>(.*?)</title>', s, re.S)
            now = html.unescape(m.group(1)).strip() if m else ''
            if now == old or now == old + ' | NMX Labs' or now.startswith(old + ' | NMX Labs'):
                s = s[:m.start(1)] + html.escape(new, quote=False) + s[m.end(1):]; c['t'] += 1
        if x.get('d'):
            old, new = x['d']; m = re.search(r'<meta name="description" content="([^"]*)"', s)
            if m and html.unescape(m.group(1)).strip() == old:
                s = s[:m.start(1)] + html.escape(new, quote=True) + s[m.end(1):]; c['d'] += 1
        if s != t: wr(rel, s)
    for sl in sorted(os.listdir(os.path.join(ROOT, 'blog'))):
        rel = 'blog/' + sl + '/index.html'
        if sl in ('category', 'author') or not os.path.exists(os.path.join(ROOT, rel)): continue
        s = rd(rel); t = ai_note(s)
        if t != s: wr(rel, t); c['a'] += 1
    rel = 'play/index.html'                                                                  # the share picture was a square
    if os.path.exists(os.path.join(ROOT, rel)) and os.path.exists(os.path.join(ROOT, 'og-image.png')):
        s = t = rd(rel)
        if 'og:image" content="' + SITE + '/assets/play/game-brain-1x1.jpg"' in s:
            s = s.replace('og:image" content="' + SITE + '/assets/play/game-brain-1x1.jpg"', 'og:image" content="' + SITE + '/og-image.png"').replace('og:image:width" content="1080"', 'og:image:width" content="1200"').replace('og:image:height" content="1080"', 'og:image:height" content="630"')
        if s != t: wr(rel, s); c['p'] += 1
    NOTES.append('%(t)d titles and %(d)d descriptions shortened, %(a)d posts now say how AI was used' % c)
