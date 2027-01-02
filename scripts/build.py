#!/usr/bin/env python3
"""
NMX Labs site builder.  Runs daily from .github/workflows/publish-scheduled.yml, or by hand:

    python scripts/build.py                  # publish anything due today (IST) and rebuild listings
    python scripts/build.py --today 2026-12-01   # preview what the site looks like on a given day
    python scripts/build.py --check          # validate content/posts.json only (no files written)

One source of truth: content/posts.json. Each post has a date and a status:
  "published"  -> lives in blog/<slug>/
  "scheduled"  -> lives in _scheduled/<slug>/ until its date, then this script moves it into blog/<slug>/

Rules enforced: never more than 4 posts on one date (MAX_PER_DAY; news has no limit). A scheduled post's page is never linked
from anywhere on the site, the feed or the sitemap until it is published.

Regenerated on every run: blog index (feature, list, JSON-LD), category pages (a category page is created the
first time it has a post), author pages, every post's date + "Keep reading" rail, the home page blog section,
footer "Popular reads", blog/feed.xml, sitemap.xml, the HTML sitemap at /sitemap/ and blog/posts.json
(the Apps Script email automation reads blog/posts.json to send new-post emails).
v5: also builds Learn (Creator school) and Play through scripts/build_learn.py (content/lessons.json), adds them to
both sitemaps, and makes sure every page's menu and footer link to /learn/ and /play/.
v88 (14 Dec 2026, scripts/editorial_v88.py): /editorial/ reference pictures become editorial/index.json for the Creator.
v82 (14 Dec 2026, scripts/season_v82.py): Christmas icons 14 Dec to 5 Jan, then the everyday ones; news notifications
get their own red-orange icon; the newsletter cast list.
v81 (14 Dec 2026): each news story opens to a full story; older news rewritten once from scripts/news_rewrite.json.
v80 (14 Dec 2026): news in 60 words - every news card is the whole story, its picture, the take and the post (scripts/build_news.py).
v6: the news layer (scripts/build_news.py, content/news.json): the news front page, the homepage "wire" bento carousel,
the "Latest in" bar under the menu on blog, news and learn pages, and news/latest.json. The homepage blog section is a
pastel bento. Also writes llms.txt and llms-full.txt for AI search, and adds the Global category.
v7: a published post whose page file is missing is no longer dropped silently: --check and every build print a
warning (and a GitHub Actions annotation + job summary) naming the missing file. A post whose folder is still in
_scheduled/ when it should be live is moved into blog/ automatically. The homepage carousel can show graphic slides
from content/home-carousel.json and images on news cards (see scripts/build_news.py).
v8: Services has its own page (/services/): every #services and /clients link on every page is rewritten to the real
address. sitemap.xml never loses a page: it lists every indexable page actually in the repo (what GitHub Pages serves),
keeps each page's previous lastmod, and reports anything it leaves out, and why, in the Actions run summary. The Videos page
is built from content/videos.json (YouTube links, Google Drive links or uploaded files), made with Content Blog Creator.
v9: the blog page is a bento grid with cover images (filters still work) and a "Most read this month" band; category and
author pages use the same tiles; every post's "Related reading" becomes bento cards with covers, a YouTube tile and the
month's most-read posts; posts and news carry a region tag so /assets/curate.js can pick posts for each reader's country;
sitemap_index.xml with section sitemaps (pages, posts, learn, Google News, video); 404.html and redirect pages; IndexNow.
All of it lives in scripts/build_v9.py: if that file is missing or fails, the v8 behaviour runs.
v10: LinkedIn and Pinterest next to Instagram on every page, the arcade visuals on /play/, the newest Pinterest pins on the
blog and home pages (read from the profile's public RSS feed, no API), and blog/pinterest.xml for Pinterest's Auto-publish.
All of it lives in scripts/build_v10.py: if that file is missing or fails, the v9 behaviour runs.
v11: new posts are announced and listed as the latest whatever their date (live_at in content/posts.json, blog/posts.json
and the "new_posts" Actions output), category pages with fewer than 3 posts and /sitemap/ are noindex (and out of the
sitemaps), /clients links in AMP and scheduled pages are fixed, and the flat icon set (scripts/icons_v11.py) is added
to the footer, homepage and contact page. All of it lives in scripts/build_v11.py: if it's missing or fails, v10 runs.
v13: brand-specific social marks in the reference-row style (plain glyphs in one ink, no tiles) from scripts/icons_v12.py, every icon as
SVG and PNG (assets/icons/), icons already on pages are refreshed on every run, and official logo files added to
assets/icons/brand/ are used everywhere. All of it lives in scripts/build_v12.py: if it's missing or fails, v11 icons run.
v15: a post can carry "time" (India time, HH:MM, from Content Blog Creator's Schedule). A scheduled post goes live at the
first run after its date and time; without a time it goes live at 00:00 on its date, as before. The workflow runs every
30 minutes and first asks `python scripts/build.py --due` whether anything is due (or it's the nightly run), so most runs
stop after a few seconds and nothing is committed. News stories can carry a time too (scripts/build_news.py).
v20: the "New" badge follows one rule everywhere (homepage cards, blog tiles, the blog bento): the newest live post
always has it, every other post has it for 48 hours after it went live (live_at), and the page removes an expired badge
itself between builds. Post pages carry the real publish time (datePublished, article:published_time and the byline
<time> use live_at in India time, or the post's own time) instead of a bare date, the Google News sitemap uses that time
instead of 09:00, and a post can set "article_type" (NewsArticle, BlogPosting or Article) in content/posts.json: Content
Blog Creator v21 writes it, and timely stories are marked NewsArticle for Google News and Top stories.
v67: removal requests in _remove/ (scripts/removals.py) take a post or a news story off the site completely on the next
build, and the limit is 4 posts a day.
v71 (11 Dec 2026, scripts/seo_v71.py): a newer "modified" date counts only when the article's words changed, so a re-save
or re-export can't refresh dates in the byline, sitemaps or structured data (content/post-history.json keeps the record);
the 21-22 November re-save stamps go back to the publish dates; every post is checked for Article structured data; the
homepage and blog describe the publication first.
v73 (11 Dec 2026, scripts/dash_v73.py): dashboard/pages.json (each live page's name, so the dashboard says "Homepage"
instead of "/") and, once a week on GitHub, dashboard/devices/ (phone names from Google Play's device list).

v170 (2 Jan 2027): every link to a video in an article plays on the page (assets/watch.js), the asterisk behind a fact stands high after the full stop and key
       takeaways and quick answers have theirs (scripts/marks_v170.py), and covers can carry a headline and our logo (scripts/covers_v170.py).
v169 (2 Jan 2027): the Google box asks for ratings with our own link and shows a code to scan on computers.
v168 (2 Jan 2027): nothing of a lesson shows without the Workshop pass, a small box with Google's logo where a piece ends (google_v168.py), and new words for the
       affiliate boxes.
v167 (2 Jan 2027): sources carry a plain asterisk in the text's own letters, a brand's box says underneath what we get and nothing stands at the start of an
article, /first-look/ is the page people get to read an article before it is out (they can change it there), and links in comments are links.
v166 (2 Jan 2027): the small mark behind a fact that opens its sources is a star now (scripts/embeds_v159.py), a brand's box is as wide as the text and can
have its own look (scripts/affiliate_v162.py), and /sample/ can show a whole article before it goes live.
v165 (31 Dec 2026): the line that says Affiliate stands under an article's buttons and says it in our own words (scripts/affiliate_v162.py). Articles are wider on a desktop, and
the tablet around videos and posts has a new frame (assets/site.css).
v164 (31 Dec 2026): a brand's box in articles and lessons in the shape of the newsletter box, with the brand's logo and colours (scripts/affiliate_v162.py). It stands after
the part that links to the brand, or where the article puts it.
v163 (31 Dec 2026): affiliate links. /affiliate/ names every brand that pays us a share of a sale and leads to its own page; a card can stand in any article or
lesson, and such a piece says Affiliate at the top (scripts/affiliate_v162.py, from content/partners.json, written by the Affiliate section of the Creator).
The page, its footer link and its place in the sitemap exist only while a brand is switched on. Until then only the owner sees it, at /dashboard/affiliate/.
v162 (31 Dec 2026): covers start with an idea (the Creator).
v161 (31 Dec 2026): the Creator only, and a source list that shows each number once. An answer whose text cites a page it doesn't name is stopped, every
shape of source list is read, and a number without a page never reaches the text. Italics, highlighted lines and big lines are put in by the Creator
itself, at once. "Read it as a viewer" has its name back, and twelve points of the framework are measured on every post, before and after.
v160 (31 Dec 2026): blog posts and news pages load the real italic, posts that were live get the words that should stand out (italics and a
highlighted sentence, chosen by hand, not a word changed, once per post: scripts/marks_v160.py and content/marks.json), and the list of contents no
longer shows a number twice. The Creator: tone, what stands out and how much to change are asked right after an upload and again at the end, "Read it
and tell it again" tells the whole piece anew by the framework, and every blog prompt now asks for a piece people want to finish.
v159 (30 Dec 2026): sources stand behind one small mark instead of rows of numbers, and videos and social posts stand on a tablet that loads nothing
until it is pressed (scripts/embeds_v159.py, last of all, on every post and news page). On phones the blog's posts are tall cards to swipe through
(end of assets/site.css). Bare [1] numbers are gone from key takeaways, structured data and the news cards. The Creator gives every picture a file name
of its own again, and the two posts where one picture stood under other captions are put right.
v158 (30 Dec 2026): “Who's in this story” in live posts is made small and holds only who the story is about (scripts/people_v158.py); assets/site.css
has the new look. The Creator: tone, kind of piece and what goes in it can be chosen in Blog Research, a post shows how much there is to look at before
it goes out, and the Proposal Creator starts empty when New is pressed.
v157 (30 Dec 2026): nothing changes in the build. The dashboard's Proposal Creator (dashboard/proposals/new/) reads a business
card, keeps a list of what stays out, takes a copied AI answer by itself and checks it; the proposals list can delete, and
its messages name the work, not a number. This line is here so the upload starts the build.
v156 (30 Dec 2026): nothing new for readers. In the Creator every article prompt follows one framework, the reader's question answered in the
first two sentences, and research that scored low stays until it is thrown away by hand.
v155 (29 Dec 2026): the outreach list in the dashboard and in the Creator comes straight from the mailbox; the Creator has its icon back.
v154 (29 Dec 2026): nothing new for readers. The dashboard opens with the numbers from last time, draws one room at a time and no longer blurs
  behind every card; its readers table, brands and other tables can be sorted.
v153 (29 Dec 2026): nothing new for readers. In the Creator: OutreachX shows where every brand stands instead of the same steps for all, and opens
  Claude beside it (dashboard/creator/outreachx.js); the dashboard's Outreach section does the same.
v152 (29 Dec 2026): nothing new for readers. In the Creator: the mails with every brand on a phone beside OutreachX (dashboard/creator/outreachx-phone.js),
a search in every long list and above the article and news cards (dashboard/creator/find-pick.js).
v151 (29 Dec 2026): OutreachX. An article made with a brand gets its label and marked links (scripts/partners_v151.py, from content/partners.json), and
/sample/ is the private preview a brand can check before a piece goes live.
v150 (29 Dec 2026): our logo on every article cover that is ours (scripts/covers_v150.py: by the picture itself, no list of names), the phone's
bottom bar moves (assets/tabbar.js), and on phones nothing that needs the width stands side by side.
v149 (29 Dec 2026): an upload can't stay half done any more. Whichever way files reach GitHub (the Creator's Publish, "Add files via upload", the phone),
the site is rebuilt from them: source_mark() is a fingerprint of the building scripts and the lesson files, content/built.json keeps the one the site was
last built from, and the 30-minute check (--due) asks for a build when the two differ. Before, only files named in the workflow started one, so v148,
uploaded by hand, left yesterday's pages with today's styles.

No third-party packages needed.
"""
import math, argparse, collections, datetime as dt, html, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import build_learn  # v5: Learn and Play. If it's missing or broken, blog publishing still runs.
except Exception as _e:
    build_learn = None
    print('Learn/Play skipped: ' + str(_e))
try:
    import build_v9    # v9: bento, most read, regions, YouTube tiles, sitemap index, 404. If it breaks, v8 behaviour runs.
except Exception as _e:
    build_v9 = None
    print('v9 layer skipped: ' + str(_e))
try:
    import build_v10   # v10: follow links, Play arcade, Pinterest feed and pins. If it breaks, v9 behaviour runs.
except Exception as _e:
    build_v10 = None
    print('v10 layer skipped: ' + str(_e))
try:
    import build_v11   # v11: live_at, newest-first on the same date, thin-page noindex, link fixes, flat icons.
except Exception as _e:
    build_v11 = None
    print('v11 layer skipped: ' + str(_e))
try:
    import build_v12   # v13: icon files and the icons on every page. If it breaks, the v11 icons run.
except Exception as _e:
    build_v12 = None
    print('v13 layer skipped: ' + str(_e))
try:
    import build_v13   # v13: Web Stories plumbing (sitemap, links from posts and home, checks). If it breaks, everything else still builds.
except Exception as _e:
    build_v13 = None
    print('Web Stories skipped: ' + str(_e))
try:
    import seo_v71     # v71: honest modified dates, article structured data on every post, publication-first homepage
except Exception as _e:
    seo_v71 = None
    print('v71 layer skipped: ' + str(_e))
try:
    import dash_v73    # v73: page names and phone names for the owner dashboard
except Exception as _e:
    dash_v73 = None
try:
    import season_v82  # v82: Christmas icons from 14 Dec to 5 Jan, and the newsletter cast list
except Exception:
    season_v82 = None
    print('v73 layer skipped: ' + str(_e))
try:
    import editorial_v88  # v88: the editorial picture references in /editorial/ become a list for the Creator
except Exception:
    editorial_v88 = None
try:
    import removals    # v67: _remove/blog-<slug>.json and _remove/news-<id>.json
except Exception as _e:
    removals = None
    print('Removal requests skipped: ' + str(_e))
try:
    import build_news  # v6: news front page, homepage wire, "Latest in" bar. If it breaks, blog publishing still runs.
except Exception as _e:
    build_news = None
    print('News skipped: ' + str(_e))

try:
    import build_youtube   # v101: the YouTube channel on /videos/ and the homepage, from its public feed
except Exception as _e:
    build_youtube = None
    print('YouTube section skipped: ' + str(_e))

try:
    import clean_v97   # v97: no AMP copies, tag links as #tag= (keeps Search Console tidy)
except Exception as _e:
    clean_v97 = None
    print('Tidy step skipped: ' + str(_e))

try:
    import seo_v133    # v133: titles and descriptions that fit, and dashboard/site-check.json for the Creator's Google desk
except Exception as _e:
    seo_v133 = None
    print('Search tidy-up skipped: ' + str(_e))

try:
    import content_v134    # v134: what the 61 checks found, put right on every build
except Exception as _e:
    content_v134 = None
    print('::warning::content_v134.py missing or broken: ' + str(_e))
try:
    import content_v139    # v139: the search audit of 26 December: titles, stories moved into posts, consent on every page
except Exception as _e:
    content_v139 = None
    print('::warning::content_v139.py missing or broken: ' + str(_e))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://labsnmx.com'
MANIFEST = os.path.join(ROOT, 'content', 'posts.json')
SCHEDULED_DIR = os.path.join(ROOT, '_scheduled')
MAX_PER_DAY = 4                 # v67: was 2. News stories have no limit.
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
NOW_HM = '23:59'      # v15: India time of this run (HH:MM); '23:59' when previewing a day with --today
TIME_RE = re.compile(r'^([01]\d|2[0-3]):[0-5]\d$')

try:
    import covers_v150    # v150: our logo on every cover that is ours
except Exception as _e:
    covers_v150 = None
    print('::warning::covers_v150.py missing or broken: ' + str(_e))
try:
    import partners_v151    # v151: pieces made with a brand, and the private preview
except Exception as _e:
    partners_v151 = None
    print('::warning::partners_v151.py missing or broken: ' + str(_e))
try:
    import firstlook_v167   # v167: /first-look/ with the menu, the footer and the styles of the newest article
except Exception as _e:
    firstlook_v167 = None
    print('::warning::firstlook_v167.py missing or broken: ' + str(_e))
try:
    import google_v168      # v168: /assets/google.json, the link people can rate us at
except Exception as _e:
    google_v168 = None
    print('::warning::google_v168.py missing or broken: ' + str(_e))
try:
    import comments_v167    # v167: Like, Reply and Share under every comment
except Exception as _e:
    comments_v167 = None
    print('::warning::comments_v167.py missing or broken: ' + str(_e))
try:
    import affiliate_v162    # v163: affiliate brands, product cards and their label
except Exception as _e:
    affiliate_v162 = None
    print('::warning::affiliate_v162.py missing or broken: ' + str(_e))
try:
    import embeds_v159    # v159: quiet sources, videos and posts on a tablet
except Exception as _e:
    embeds_v159 = None
    print('::warning::embeds_v159.py missing or broken: ' + str(_e))
try:
    import marks_v160     # v160: real italics, words that stand out, contents without double numbers
except Exception as _e:
    marks_v160 = None
    print('::warning::marks_v160.py missing or broken: ' + str(_e))
try:
    import people_v158    # v158: who's in this story, small, and only who it is about
except Exception as _e:
    people_v158 = None
    print('::warning::people_v158.py missing or broken: ' + str(_e))
try:
    import blog_v136    # v136: the blog's heading, intro and page title
except Exception as _e:
    blog_v136 = None
    print('::warning::blog_v136.py missing or broken: ' + str(_e))

def _premium():                                                             # v135: names and addresses of the premium courses in Learn
    try: return [(f"/learn/{c['slug']}/", c['title']) for c in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'premium_v135.json'), encoding='utf-8'))]
    except Exception: return []
PREMIUM_LINKS = _premium()
def school_llms(full=False):                                                # v137: the paths in Learn, for llms.txt and llms-full.txt
    try: import school_v137 as sc; return sc.llms(full)
    except Exception as e: print('::warning::school_v137.py: ' + str(e)); return ''
def school_list():                                                          # v137: and on the page that lists everything
    try:
        import school_v137 as sc
        return ''.join(f'<h2>{esc(t["title"])}</h2><ul><li><a href="/learn/{t["slug"]}/">The whole path</a></li>' + ''.join(f'<li><a href="/learn/{l["slug"]}/">{esc(l["title"])}</a></li>' for l in t['lessons']) + '</ul>' for t in sc.data(TODAY)) + sc.more('listed', '', TODAY)
    except Exception: return ''

def is_due(p, today, now_hm=None):
    """v15: dated before today, or today and its time (if any) has come."""
    now_hm = now_hm or NOW_HM
    return p['date'] < today or (p['date'] == today and (p.get('time') or '00:00') <= now_hm)
# ------------------------------------------------------------------ v20: publish times and the "New" badge
NEW_HOURS = 48                      # a post other than the newest keeps "New" for this long after it went live
NEW_SLUGS = set()                   # slugs that show "New" in this build (filled in main())
NEW_UNTIL = {}                      # slug -> ISO time its badge expires (none for the newest post: it keeps it)
ARTICLE_TYPES = ('NewsArticle', 'BlogPosting', 'Article')

def went_live(p):
    """When readers could first see the post: live_at (stamped by the build), else its date and time in India."""
    la = str(p.get('live_at') or '')
    if la:
        try: return dt.datetime.fromisoformat(la.replace('Z', '+00:00'))
        except ValueError: pass
    hm = str(p.get('time') or '') if TIME_RE.match(str(p.get('time') or '')) else '00:00'
    return dt.datetime.fromisoformat(f"{p['date']}T{hm}:00+05:30")

def published_iso(p):
    """datePublished for the page: the moment it went live (India time) when that was on its date, else its own time,
    else the date alone. A back-dated post keeps the date it carries, so the page never contradicts its byline."""
    la = str(p.get('live_at') or '')
    if la:
        try:
            d = dt.datetime.fromisoformat(la.replace('Z', '+00:00')).astimezone(IST)
            if d.date().isoformat() == p['date']: return d.isoformat(timespec='seconds')
        except ValueError: pass
    if TIME_RE.match(str(p.get('time') or '')): return f"{p['date']}T{p['time']}:00+05:30"
    return p['date']

def modified_iso(p):
    m = p.get('modified') or p['date']
    return published_iso(p) if m <= p['date'] else m

def new_badges(published, now):
    """v20: the newest live post always; every other post for NEW_HOURS after it went live."""
    NEW_SLUGS.clear(); NEW_UNTIL.clear()
    for i, p in enumerate(published):
        end = went_live(p) + dt.timedelta(hours=NEW_HOURS)
        if i == 0: NEW_SLUGS.add(p['slug'])
        elif now < end:
            NEW_SLUGS.add(p['slug']); NEW_UNTIL[p['slug']] = end.astimezone(IST).isoformat(timespec='seconds')

def new_badge(p, cls):
    """The badge markup (empty when the post isn't new). data-new-until lets the page drop it on time between builds."""
    if p['slug'] not in NEW_SLUGS: return ''
    until = NEW_UNTIL.get(p['slug'])
    return f'<span class="{cls}"' + (f' data-new-until="{until}"' if until else '') + '>New</span>'

# Removes a badge whose time is up (the site is rebuilt every 30 minutes only when something is due).
NEW_EXPIRY_JS = ('<script>(function(){var n=Date.now();Array.prototype.forEach.call(document.querySelectorAll("[data-new-until]"),'
                 'function(b){var t=Date.parse(b.getAttribute("data-new-until"));if(t&&n>t)b.remove();});})();</script>')

MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

# slug -> (label, description). Order = order of the category chips.
CATEGORIES = collections.OrderedDict([
    ('design-news',   ('Design news',     'Design and creative-industry news, explained for Indian brand and marketing teams.')),
    ('ai-design',     ('AI design',       'AI design tools, Adobe, Canva and Figma, tested on real brand work.')),
    ('adobe',         ('Adobe',           'Adobe Firefly, Photoshop, Express and MAX announcements, and what they change for brand teams.')),
    ('meta-ads',      ('Meta ads',        'Meta ads budgets, creative systems and policy changes, with the numbers behind them.')),
    ('branding',      ('Branding',        'Brand identity, guidelines and launch essentials for startups and D2C brands.')),
    ('brand-stories', ('Brand stories',   'How Indian brands win and lose: rebrands, rivalries, campaigns and the strategy behind them.')),
    ('growth',        ('Growth playbook', 'YouTube, Instagram and Google Search: algorithm and policy changes, SEO and growth tactics, explained for Indian brands and creators.')),
    ('global',        ('Global',          'Design, advertising and marketing stories from the UK, the US and the rest of the world, and what they mean for your brand.')),
])
AUTHORS = {'neeraj': 'Neeraj', 'aanya': 'Aanya'}
PILLARS = [  # (category slug, title, line, short line for phones) shown in "Notes from the studio" on /blog/
    ('ai-design', 'AI and creative technology', 'AI design tools, Adobe, Canva and Figma, tested on real brand work.', 'AI tools, tested on real work.'),
    ('meta-ads', 'Advertising and marketing', 'Meta ads, campaigns and channels, with the numbers behind them.', 'Ads and campaigns, with numbers.'),
    ('brand-stories', 'Branding and design strategy', 'Brand stories, rebrands, identity and packaging for Indian brands.', 'Rebrands, identity, packaging.'),
    ('growth', 'Platform growth', 'YouTube, Instagram and SEO: what changed this week and what to do about it.', 'YouTube, Instagram and SEO.'),
    ('global', 'Around the world', 'UK, US and global design and marketing stories, told with opinions.', 'Global stories, with opinions.'),
]
STATIC_PAGES = [  # (path, changefreq, priority)
    ('/', 'weekly', '1.0'), ('/services/', 'monthly', '0.9'), ('/blog/', 'daily', '0.9'), ('/news/', 'daily', '0.7'), ('/videos/', 'monthly', '0.6'),
    ('/about/', 'yearly', '0.6'), ('/clients/', 'monthly', '0.6'), ('/contact/', 'yearly', '0.5'), ('/editorial-standards/', 'yearly', '0.5'),
    ('/sitemap/', 'weekly', '0.4'), ('/privacy-policy.html', 'yearly', '0.3'), ('/terms/', 'yearly', '0.3'),
]

def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    old = open(full, encoding='utf-8').read() if os.path.exists(full) else None
    if old != s:
        open(full, 'w', encoding='utf-8').write(s); CHANGED.append(p)
CHANGED = []
def esc(s): return html.escape(s, quote=True)
def human(d): y, m, dd = d.split('-'); return f"{int(dd)} {MONTHS[int(m)-1]} {y}"
def human_dt(iso, d):
    """v36: '3 December 2026, 6:42 pm IST' for bylines; the date alone if the post has no time."""
    m = re.match(r'\d{4}-\d{2}-\d{2}T(\d{2}):(\d{2})', iso or '')
    if not m: return human(d)
    h, mi = int(m.group(1)), m.group(2)
    return f"{human(d)}, {h % 12 or 12}:{mi} {'am' if h < 12 else 'pm'} IST"
def rfc822(d, t=None):
    x = dt.datetime.strptime(d, '%Y-%m-%d')
    return x.strftime('%a, %d %b %Y') + f' {t or "09:00"}:00 +0530'          # v15: the post's own time when it has one
def sub_once(pattern, repl, s, flags=re.S):
    new, n = re.subn(pattern, lambda m: repl, s, count=1, flags=flags)
    return new, n
def between(s, start, end, inner):
    """Replace text between two markers (markers kept). Adds the end marker if only the start exists."""
    if start not in s: return s
    if end not in s: return s.replace(start, start + inner + end, 1)
    a = s.index(start) + len(start); b = s.index(end, a)
    return s[:a] + inner + s[b:]

# ------------------------------------------------------------------ manifest
def load(check_only=False, skip=()):
    posts = [p for p in json.load(open(MANIFEST, encoding='utf-8')) if p.get('slug') not in skip]   # v67: posts being removed don't count
    errors = []
    per_day = collections.Counter(p['date'] for p in posts)
    for d, n in per_day.items():
        if n > MAX_PER_DAY: errors.append(f'{d} has {n} posts; the limit is {MAX_PER_DAY} a day')
    seen = set()
    for p in posts:
        for k in ('slug', 'status', 'date', 'title', 'dek', 'category', 'author', 'read_min'):
            if not p.get(k): errors.append(f"{p.get('slug', '?')}: missing {k}")
        if p['slug'] in seen: errors.append(f"duplicate slug {p['slug']}")
        seen.add(p['slug'])
        if p.get('category') not in CATEGORIES: errors.append(f"{p['slug']}: unknown category {p.get('category')}")
        if p.get('author') not in AUTHORS: errors.append(f"{p['slug']}: unknown author {p.get('author')}")
        if p.get('status') not in ('published', 'scheduled', 'draft'): errors.append(f"{p['slug']}: bad status")
        try: dt.date.fromisoformat(p['date'])
        except Exception: errors.append(f"{p['slug']}: bad date {p.get('date')}")
        if p.get('time') and not TIME_RE.match(str(p['time'])): errors.append(f"{p['slug']}: bad time {p.get('time')} (use HH:MM, India time)")
        p.setdefault('modified', p['date']); p.setdefault('image', p['slug']); p.setdefault('takeaways', [])
        p.setdefault('track', 'growth' if p['category'] == 'growth' else 'studio')
        p.setdefault('author_name', AUTHORS.get(p['author'], p['author']))
        p.setdefault('category_label', CATEGORIES.get(p['category'], (p['category'],))[0])
        p.setdefault('has_amp', os.path.exists(os.path.join(ROOT, 'blog', p['slug'], 'amp', 'index.html')))
    if errors:
        print('content/posts.json problems:\n  ' + '\n  '.join(errors)); sys.exit(1)
    return posts

def missing_pages(posts, today):
    """v7: published posts (dated today or earlier) whose page isn't in blog/<slug>/index.html."""
    return [p for p in posts if p['status'] == 'published' and p['date'] <= today
            and not os.path.exists(os.path.join(ROOT, 'blog', p['slug'], 'index.html'))]

def warn_missing(posts, today):
    gone = missing_pages(posts, today)
    if not gone: return
    lines = [f"blog/{p['slug']}/index.html is missing, so \"{p['title']}\" ({p['date']}) is left out of the blog, feed and sitemap and its address answers 404. Upload that file (and its images in assets/blog/)." for p in gone]
    for l in lines: print('::warning title=Missing post page::' + l)
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as f:
            f.write('### Missing post pages\n\n' + ''.join('- ' + l + '\n' for l in lines) + '\nCheck the live site any time at https://labsnmx.com/tools/site-check/\n')

def publish_due(posts, today):
    moved = []
    for p in posts:
        due = is_due(p, today) and p['status'] in ('scheduled', 'published')       # v15: date and time
        src, dst = os.path.join(SCHEDULED_DIR, p['slug']), os.path.join(ROOT, 'blog', p['slug'])
        if not due: continue
        has_src, has_dst = os.path.exists(os.path.join(src, 'index.html')), os.path.exists(os.path.join(dst, 'index.html'))
        if p['status'] == 'published' and (has_dst or not has_src): continue      # normal case (or nothing to move)
        if p['status'] == 'scheduled' and not has_src:
            if has_dst:                                                           # v7: already moved by hand: just mark it published
                p['status'] = 'published'; moved.append(p['slug']); continue
            print(f"! {p['slug']} is due but _scheduled/{p['slug']}/index.html is missing; skipped"); continue
        if os.path.exists(dst): shutil.rmtree(dst)
        shutil.move(src, dst)
        for f in ('index.html', os.path.join('amp', 'index.html')):
            fp = os.path.join(dst, f)
            if os.path.exists(fp):
                s = open(fp, encoding='utf-8').read()
                s = re.sub(r'<meta name="robots" content="noindex[^"]*">', '<meta name="robots" content="index, follow, max-image-preview:large">', s)
                open(fp, 'w', encoding='utf-8').write(s)
        p['status'] = 'published'; moved.append(p['slug'])
    if moved:
        json.dump(posts, open(MANIFEST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        CHANGED.append('content/posts.json')
        print('Published today: ' + ', '.join(moved))
    return moved

# ------------------------------------------------------------------ card templates (match the existing markup)
def row(p):
    return (f'<li class="post-row" data-post data-month="{p["date"][:7]}" data-cat="{p["category"]}" data-author="{p["author"]}"><a href="/blog/{p["slug"]}/">\n'
            f'  <span class="row-thumb" aria-hidden="true"><img src="/assets/blog/{p["image"]}-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async"></span>\n'
            f'  <div><span class="cat">{esc(p["category_label"])}</span><h3>{esc(p["title"])}</h3><p>{esc(p["dek"])}</p></div>\n'
            f'  <span class="meta">{esc(p["author_name"])} · <time datetime="{p["date"]}">{human(p["date"])}</time> · {p["read_min"]} min read</span>\n'
            f'</a></li>\n')

def feature(p):
    return (f'<a class="feature" href="/blog/{p["slug"]}/" data-post data-month="{p["date"][:7]}" data-cat="{p["category"]}" data-author="{p["author"]}">\n'
            f'  <div class="feature-art feature-art--img" style="background:#111110" aria-hidden="true"><img src="/assets/blog/{p["image"]}.webp" alt="" width="1200" height="675" fetchpriority="high" decoding="async"></div>\n'
            f'  <div class="feature-body">\n'
            f'    <div><p class="feature-meta">Latest · {esc(p["category_label"])} · <time datetime="{p["date"]}">{human(p["date"])}</time> · {p["read_min"]} min read · by {esc(p["author_name"])}</p><h2>{esc(p["title"])}</h2></div>\n'
            f'    <p>{esc(p["dek"])}</p>\n'
            f'  </div>\n'
            f'</a>\n')

def tile(p):
    return (f'<li class="tile"><a href="/blog/{p["slug"]}/">\n'
            f'  <span class="tile-art tile-art--img" aria-hidden="true"><img src="/assets/blog/{p["image"]}-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async"></span>\n'
            f'  <span class="tile-body"><span class="tile-cat">{esc(p["category_label"])}</span><span class="tile-title">{esc(p["title"])}</span><span class="tile-meta">{esc(p["author_name"])} · <time datetime="{p["date"]}">{human(p["date"])}</time> · {p["read_min"]} min read</span></span>\n'
            f'</a></li>\n')

def home_tile(p):
    return (f'        <li class="bh-tile"><a href="/blog/{p["slug"]}/"><span class="bh-art bh-art--img" aria-hidden="true"><img src="/assets/blog/{p["image"]}-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async"></span>'
            f'<span class="bh-tbody"><span class="bh-cat">{esc(p["category_label"])}</span><span class="bh-ttl">{esc(p["title"])}</span><span class="bh-meta">{human(p["date"])} · {p["read_min"]} min</span></span></a></li>\n')

def home_feature(p, today):
    fresh = (dt.date.fromisoformat(today) - dt.date.fromisoformat(p['date'])).days <= 7
    label = 'New this week' if fresh else 'Latest'
    return (f'<a class="bh-feature" href="/blog/{p["slug"]}/">\n'
            f'          <span class="bh-feature-art bh-feature-art--img" style="background:#111110" aria-hidden="true"><img src="/assets/blog/{p["image"]}.webp" alt="" width="1200" height="675" loading="lazy" decoding="async"></span>\n'
            f'          <span class="bh-feature-body">\n'
            f'            <span class="bh-new">{label} · {esc(p["category_label"])}</span>\n'
            f'            <span class="bh-feature-title">{esc(p["title"])}</span>\n'
            f'            <span class="bh-feature-dek">{esc(p["dek"])}</span>\n'
            f'            <span class="bh-feature-meta">{human(p["date"])} · {p["read_min"]} min read · by {esc(p["author_name"])}</span>\n'
            f'          </span>\n'
            f'        </a>')

def cats_nav(live_cats, current=None, with_data=False):
    out = ['<nav class="cats" aria-label="Blog categories">']
    out.append('<a href="/blog/"' + (' data-cat=""' if with_data else '') + (' aria-current="page"' if current is None else '') + '>All</a>')
    for slug, (label, _) in CATEGORIES.items():
        if slug not in live_cats: continue
        out.append(f'<a href="/blog/category/{slug}/"' + (f' data-cat="{slug}"' if with_data else '') + (' aria-current="page"' if current == slug else '') + f'>{label}</a>')
    return ''.join(out) + '</nav>'

def replace_list(s, items_html, ul_open_re=r'<ul class="post-list"[^>]*>'):
    m = re.search(ul_open_re, s)
    if not m: return s
    end = s.index('</ul>', m.end())
    return s[:m.end()] + '\n' + items_html + s[end:]

def popular_html(published):
    if build_v9 and build_v9.POPULAR['slugs']:                       # v9: real reader counts when we have them
        by = {p['slug']: p for p in published}
        pops = [by[x] for x in build_v9.POPULAR['slugs'] if x in by][:5]
    else:
        pops = [p for p in published if p.get('popular')][:5] or published[:5]
    return ''.join(f'<li><a href="/blog/{p["slug"]}/">{esc(p.get("short") or short_title(p["title"]))}</a></li>' for p in pops)

def short_title(t):
    t = re.split(r'[:?]', t)[0].strip()
    return t if len(t) <= 48 else t[:46].rsplit(' ', 1)[0] + '…'

# ------------------------------------------------------------------ pages
def build_blog_index(published, live_cats):
    s = rd('blog/index.html')
    s = re.sub(r'<nav class="cats" aria-label="Blog categories">.*?</nav>', lambda m: cats_nav(live_cats, None, True), s, count=1, flags=re.S)
    if V9_OK:                                                         # v9: most-read band + bento grid of every post
        s = build_v9.blog_index(s, published, TODAY)
    else:
        s, _ = sub_once(r'<a class="feature" href=.*?</a>\n', feature(published[0]), s)
        s = replace_list(s, ''.join(row(p) for p in published[1:]))
    ld = ',\n'.join(json.dumps({'@type': 'BlogPosting', 'headline': p['title'], 'url': f'{SITE}/blog/{p["slug"]}/',
                                'datePublished': p['date'], 'dateModified': p['modified'],
                                'image': f'{SITE}/assets/blog/{p["image"]}.jpg',
                                'author': {'@type': 'Person', 'name': p['author_name'], 'url': f'{SITE}/blog/author/{p["author"]}/'}},
                               ensure_ascii=False, indent=1).replace('\n', '\n  ') for p in published)
    s = re.sub(r'"blogPost": \[.*?\n \]', lambda m: '"blogPost": [\n  ' + ld + '\n ]', s, count=1, flags=re.S)
    pill = [x for x in PILLARS if x[0] in live_cats]
    pill_html = (f'\n  <nav class="pillars{" pillars--4" if len(pill) == 4 else ""}" aria-label="What we cover">'
                 + ''.join(f'<a href="/blog/category/{c}/"><strong>{t}</strong><span>{l}</span><em class="pl-short">{sh}</em></a>' for c, t, l, sh in pill) + '</nav>\n  ')
    s = between(s, '<!--PILLARS-->', '<!--/PILLARS-->', pill_html)
    wr('blog/index.html', s)

def build_category(slug, posts_in_cat, live_cats):
    label, desc = CATEGORIES[slug]
    path = f'blog/category/{slug}/index.html'
    if not os.path.exists(os.path.join(ROOT, path)):          # first post in a new category: clone a sibling page
        tpl = rd('blog/category/branding/index.html')
        tl, td = CATEGORIES['branding']
        tpl = tpl.replace('/blog/category/branding/', f'/blog/category/{slug}/').replace(td, desc)
        tpl = tpl.replace(f'{tl} | NMX Labs Blog', f'{label} | NMX Labs Blog').replace(f'"name": "{tl}"', f'"name": "{label}"')
        tpl = tpl.replace(f'<h1>{tl}</h1>', f'<h1>{label}</h1>').replace(f'</a> / {tl}</p>', f'</a> / {label}</p>')
        wr(path, tpl)
    s = rd(path)
    s = re.sub(r'<nav class="cats" aria-label="Blog categories">.*?</nav>', lambda m: cats_nav(live_cats, slug), s, count=1, flags=re.S)
    s = build_v9.listing(s, posts_in_cat, TODAY) if V9_OK else replace_list(s, ''.join(row(p) for p in posts_in_cat))
    wr(path, s)

def build_author(slug, posts_by):
    path = f'blog/author/{slug}/index.html'
    if not os.path.exists(os.path.join(ROOT, path)): return
    s = rd(path)
    wr(path, build_v9.listing(s, posts_by, TODAY) if V9_OK else replace_list(s, ''.join(row(p) for p in posts_by)))

def rail_for(p, published):
    same = [q for q in published if q['slug'] != p['slug'] and q['category'] == p['category']]
    rest = [q for q in published if q['slug'] != p['slug'] and q['category'] != p['category']]
    return (same[:4] + rest)[:10]

def mend(s):
    """v131: three old breaks on older posts, visible on the page. A paragraph sat inside the tag of "Image credits", so readers saw
    id="image-credits" as words; and a highlight that began inside a link's address, so the link led nowhere."""
    if '<h3 <p' in s and '\nid="image-credits" class="notes-h">' in s:
        s = s.replace('<h3 <p', '<p', 1).replace('\nid="image-credits" class="notes-h">', '\n<h3 id="image-credits" class="notes-h">', 1)
    s = re.sub(r'href="([^"<>]*)<mark class=" target="_blank" rel="noopener">([^"<>]*)" target="_blank" rel="noopener">([^<]*)</mark></a>',
               r'href="\1\2" target="_blank" rel="noopener">\3</a>', s)
    def link(m):
        words = m[4] if 'Sources' in s[max(0, m.start() - 60):m.start()] else f'<mark class="hl">{m[4]}</mark>'   # a source needs no highlight
        return f'href="{m[1]}{m[2]}"{m[3]}>{words}</a>'
    return re.sub(r'href="([^"<>]*)<mark class="hl">([^"<>]*)"([^>]*)>([^<]*)</mark></a>', link, s)

_SEND = None
def send_line(p):
    """v131: who this post is worth sending to, in one line. New posts bring their own ("send" in content/posts.json, written with the post);
    older ones are in scripts/send_lines.json. assets/after.js shows it where the reading ends."""
    global _SEND
    if _SEND is None:
        try: _SEND = json.loads(rd('scripts/send_lines.json'))
        except Exception: _SEND = {}
    return re.sub(r'\s+', ' ', str(p.get('send') or _SEND.get(p['slug']) or '')).strip()[:140]

def build_post(p, published):
    path = f'blog/{p["slug"]}/index.html'
    s = mend(rd(path))
    say = send_line(p)
    s = re.sub(r'[ \t]*<meta name="nmx:send"[^>]*>\n?', '', s)
    if say: s = s.replace('</head>', f'<meta name="nmx:send" content="{esc(say)}">\n</head>', 1)
    s = s.replace('<p class="likes-h">Did this earn its keep?</p>', '<p class="likes-h">Was this worth your time?</p>') \
         .replace('No pressure. Our editorial egos are surprisingly resilient.', 'It tells us what to write next.')
    pub, mod = published_iso(p), modified_iso(p)                      # v20: the real publish time, India time
    s = re.sub(r'("datePublished":\s*")[^"]+', lambda m: m.group(1) + pub, s)
    s = re.sub(r'("dateModified":\s*")[^"]+', lambda m: m.group(1) + mod, s)
    s = re.sub(r'(<meta property="article:published_time" content=")[^"]+', lambda m: m.group(1) + pub, s)
    s = re.sub(r'(<meta property="article:modified_time" content=")[^"]+', lambda m: m.group(1) + mod, s)
    s = re.sub(r'(<div class="byline">.*?)<time datetime="[^"]+">[^<]+</time>',
               lambda m: m.group(1) + f'<time datetime="{pub}">{human_dt(pub, p["date"])}</time>', s, count=1, flags=re.S)
    if p.get('article_type') in ARTICLE_TYPES:                       # v20: NewsArticle for timely stories
        s = re.sub(r'("@type":\s*")(?:BlogPosting|NewsArticle|Article)("\s*,\s*"headline")', lambda m: m.group(1) + p['article_type'] + m.group(2), s, count=1)
    if seo_v71:                                                       # v71: "Updated" only after a real update; Article data on every post
        try: s = seo_v71.ensure_article_ld(seo_v71.fix_byline(s, pub, mod), p, pub, mod)
        except Exception as e: print(f'v71 byline/structured data left as is on {p["slug"]}: {e}')
    s = replace_list(s, ''.join(tile(q) for q in rail_for(p, published)), r'<ul class="rail-track">')
    if V9_OK:
        try: s = build_v9.related(s, p, published)                     # v9: related reading as bento cards
        except Exception as e: print(f'Related reading left as is on {p["slug"]}: {e}')
    if 'data-comments' not in s and os.path.exists(os.path.join(ROOT, 'scripts', 'comments-snippet.html')):
        s = s.replace('</article>\n', '</article>\n' + rd('scripts/comments-snippet.html').replace('{slug}', p['slug']), 1)
    if 'data-likes' not in s and os.path.exists(os.path.join(ROOT, 'scripts', 'likes-snippet.html')):   # v29
        snip = rd('scripts/likes-snippet.html').replace('{slug}', p['slug'])
        # v36: right under the image credits (after "Spotted an error?"), else under the notes, else before Related reading
        spot = re.search(r'class="img-credits"[\s\S]*?</ul>(\s*<p class="notes-meta">[\s\S]*?</p>)?', s) or \
               re.search(r'<ol class="notes">[\s\S]*?</ol>(\s*<p class="notes-meta">[\s\S]*?</p>)?', s)
        if spot: s = s[:spot.end()] + '\n' + snip.rstrip('\n') + s[spot.end():]
        elif '<section class="rb"' in s: s = s.replace('<section class="rb"', snip + '<section class="rb"', 1)
        else: s = s.replace('</article>\n', '</article>\n' + snip, 1)
        if '/assets/likes.js' not in s:
            s = s.replace('</body>', '<script src="/assets/likes.js" defer></script>\n</body>', 1)
    wr(path, s)
    amp = f'blog/{p["slug"]}/amp/index.html'
    if os.path.exists(os.path.join(ROOT, amp)):
        a = rd(amp)
        a = re.sub(r'("datePublished":\s*")[^"]+', lambda m: m.group(1) + pub, a)
        a = re.sub(r'("dateModified":\s*")[^"]+', lambda m: m.group(1) + mod, a)
        a = re.sub(r'(<div class="byline">.*?</span><span>)\d{1,2} \w+ 20\d\d(</span>)', lambda m: m.group(1) + human(p['date']) + m.group(2), a, count=1, flags=re.S)
        if seo_v71:
            try: a = seo_v71.fix_amp_byline(a, p['date'], p.get('modified') or p['date'])
            except Exception as e: print(f'v71 AMP byline left as is on {p["slug"]}: {e}')
        wr(amp, a)

TINTS = ['#ffe4d6', '#e2f0df', '#e9e3fb', '#fff0c2', '#dcebfa', '#fde0ea', '#e8efe1']
def home_blog(published, today):
    """v6: the homepage blog section as a pastel bento (one lead tile, six tiles, a browse tile)."""
    lead, rest = published[0], published[1:7]
    fresh = (dt.date.fromisoformat(today) - dt.date.fromisoformat(lead['date'])).days <= 7
    def tile(p, i, cls=''):
        return (f'      <li class="hb-tile{cls}" style="--tint:{TINTS[i % len(TINTS)]}"><a href="/blog/{p["slug"]}/">'
                f'<span class="hb-img"><img src="/assets/blog/{p["image"]}-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async"></span>'
                f'<span class="hb-body"><span class="hb-cat">{esc(p["category_label"])}</span><span class="hb-ttl">{esc(p["title"])}</span>'
                f'<span class="hb-meta"><time datetime="{p["date"]}">{human(p["date"])}</time> · {p["read_min"]} min</span></span></a></li>\n')
    tiles = ''.join(tile(p, i + 1, ' hb-tile--wide' if i == 4 else '') for i, p in enumerate(rest))
    cats = ''.join(f'<span>{CATEGORIES[c][0]}</span>' for c in CATEGORIES if any(p['category'] == c for p in published))
    return (f'\n<section class="hb" id="blog" aria-labelledby="hb-h">\n  <div class="hb-top">\n'
            f'    <div><p class="hb-kick">From the blog · 3–4 new articles every week</p><h2 id="hb-h">Fresh from the studio</h2>'
            f'<p class="hb-sub">Design, AI and marketing, written by the people who do the work. Real tests, named sources and opinions we’ll happily defend.</p></div>\n'
            f'    <a class="hb-all" href="/blog/">Read all {len(published)} posts</a>\n  </div>\n  <ul class="hb-grid">\n'
            f'      <li class="hb-tile hb-tile--lead" style="--tint:{TINTS[0]}"><a href="/blog/{lead["slug"]}/">'
            f'<span class="hb-img"><img src="/assets/blog/{lead["image"]}.webp" alt="" width="1200" height="675" loading="lazy" decoding="async"></span>'
            f'<span class="hb-body"><span class="hb-cat">{"New this week" if fresh else "Latest"} · {esc(lead["category_label"])}</span>'
            f'<span class="hb-ttl">{esc(lead["title"])}</span><span class="hb-dek">{esc(lead["dek"])}</span>'
            f'<span class="hb-meta"><time datetime="{lead["date"]}">{human(lead["date"])}</time> · {lead["read_min"]} min read · by {esc(lead["author_name"])}</span></span></a></li>\n'
            f'{tiles}      <li class="hb-tile hb-tile--cta"><a href="/blog/"><span class="hb-n">{len(published)}</span><span class="hb-ttl">posts and counting. Browse them all</span>'
            f'<span class="hb-cats">{cats}</span></a></li>\n  </ul>\n</section>\n')


# ------------------------------------------------------------------ v19: the homepage "From the blog" section
# A light, centred hero (newer posts float on orbit rings around the headline) and five cards that show only a
# curiosity headline and one teaser line, never the whole summary. The teaser is the post's Hook from Content Blog
# Creator (blog/extras.json), else a "hook" in content/posts.json, else the summary's first sentence.
BO_TINT = {'design-news': '#dcebfa', 'ai-design': '#e9e3fb', 'adobe': '#fde0ea', 'meta-ads': '#ffe4d6', 'branding': '#fff0c2',
           'brand-stories': '#e2f0df', 'growth': '#d8efe9', 'global': '#efe7da'}
# orbit spots: (ring radius in % of the hero's width, angle in degrees, size in px); first ones fill first
BO_SPOTS = [(34, 213, 76), (34, 327, 76), (44, 166, 64), (44, 14, 64), (34, 148, 68), (34, 32, 68)]

def _extras():
    try: return (json.load(open(os.path.join(ROOT, 'blog', 'extras.json'), encoding='utf-8')) or {}).get('posts', {}) or {}
    except Exception: return {}

def hook_for(p, ex=None):
    x = (ex if ex is not None else _extras()).get(p['slug'], {}) or {}
    if (x.get('hook') or '').strip(): return x['hook'].strip()
    if (p.get('hook') or '').strip(): return p['hook'].strip()
    d = re.sub(r'\s+', ' ', p.get('dek', '')).strip()
    m = re.match(r'^(.{24,180}?[.!?])(\s|$)', d)
    s = m.group(1) if m else d
    return s if len(s) <= 150 else s[:148].rsplit(' ', 1)[0] + '…'

def home_orbit(published, today):
    ex = _extras()
    # v34: the orbit is always the newest posts (newest first, top left), and the cards below are the most read
    # this month (content/popular.json), so the two never repeat each other. /assets/home-latest.js then checks
    # content/posts.json in the browser, so a post published since the last build shows up straight away.
    orbit = published[:len(BO_SPOTS)]
    seen = {p['slug'] for p in orbit}
    by_slug = {p['slug']: p for p in published}
    try: pop = [x.get('slug') for x in (json.load(open(os.path.join(ROOT, 'content', 'popular.json'), encoding='utf-8')) or {}).get('items', [])]
    except Exception: pop = []
    grid = [by_slug[x] for x in pop if x in by_slug and x not in seen][:5]
    grid += [p for p in published if p['slug'] not in seen and p not in grid][:5 - len(grid)]
    if not grid: grid = published[:5]
    def card(p, lead=False):
        img = (f'<span class="bo-img"><img src="/assets/blog/{p["image"]}.webp" alt="" width="1200" height="675" loading="lazy" decoding="async"></span>' if lead else
               f'<span class="bo-thumb"><img src="/assets/blog/{p["image"]}-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async"></span>')
        new = new_badge(p, 'bo-new')                                   # v20: newest always, others for 48 hours
        return (f'      <li class="bo-c{" bo-c--lead" if lead else ""}" style="--tint:{BO_TINT.get(p["category"], "#efe9dd")}"><a href="/blog/{p["slug"]}/" data-slug="{p["slug"]}">{img}'
                f'<span class="bo-body"><span class="bo-top"><span>{esc(p["category_label"])}</span>{new}</span>'
                f'<span class="bo-t">{esc(p["title"])}</span><span class="bo-hook">{esc(hook_for(p, ex))}</span>'
                f'<span class="bo-meta">{p["read_min"]} min read · {esc(p["author_name"])}</span></span></a></li>\n')
    spots = ''
    for i, p in enumerate(orbit):
        r, a, size = BO_SPOTS[i]
        x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        side = ' bo-o--l' if 90 < (a % 360) < 270 else ''
        spots += (f'      <li class="bo-o{side}" style="--x:{x:.2f}cqw;--y:{y:.2f}cqw;--s:{size}px;--d:{i}"><a href="/blog/{p["slug"]}/" aria-label="{esc(p["title"])}">'
                  f'<img src="/assets/blog/{p["image"]}-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async">'
                  f'<span class="bo-pill" aria-hidden="true">{p["read_min"]} min</span><span class="bo-tip" aria-hidden="true">{esc(p["title"])}</span></a></li>\n')
    return (f'\n<section class="bo" id="blog" aria-labelledby="bo-h">\n  <div class="bo-hero">\n'
            f'    <div class="bo-rings" aria-hidden="true"><span></span><span></span><span></span></div>\n'
            f'    <ul class="bo-orbit" aria-label="The latest posts" data-bo-latest>\n{spots}    </ul>\n'
            f'    <div class="bo-center">\n      <p class="bo-kick">From the blog</p>\n      <h2 id="bo-h">Design, ads and AI, minus the noise</h2>\n'
            f'      <p class="bo-sub">What we learn running real brands and Meta campaigns, written up 3–4 times a week. Short reads, named sources, opinions we’ll defend.</p>\n'
            f'      <div class="bo-ctas"><a class="bo-btn" href="/blog/" data-bo-count>Read all {len(published)} posts</a><a class="bo-link" href="/news/">Today’s marketing news</a></div>\n'
            f'    </div>\n  </div>\n  <h3 class="bo-h3">Most read this month</h3>\n  <ul class="bo-grid">\n'
            + card(grid[0], True) + ''.join(card(p) for p in grid[1:]) +
            '  </ul>\n' + NEW_EXPIRY_JS + '\n<script src="/assets/home-latest.js" defer></script>' + '\n<script>(function(){var r=document.querySelector(".bo-hero");if(!r||!window.IntersectionObserver||matchMedia("(prefers-reduced-motion: reduce)").matches)return;'
            'r.classList.add("bo-anim");var io=new IntersectionObserver(function(e){if(e[0].isIntersecting){r.classList.add("bo-in");io.disconnect();}},{rootMargin:"0px 0px -15% 0px"});io.observe(r);})();</script>\n</section>\n')

def build_home(published, today, news_home=''):
    s = rd('index.html')
    if '<!--HOME-BLOG-ORBIT-->' in s:                                 # v19 layout
        s = between(s, '<!--HOME-BLOG-ORBIT-->', '<!--/HOME-BLOG-ORBIT-->', home_orbit(published, today))
        if news_home and '<!--HOME-NEWS-->' in s: s = between(s, '<!--HOME-NEWS-->', '<!--/HOME-NEWS-->', news_home)
        wr('index.html', s); return
    if '<!--HOME-BLOG-->' in s:                                       # v6 layout
        s = between(s, '<!--HOME-BLOG-->', '<!--/HOME-BLOG-->', home_blog(published, today))
        if news_home: s = between(s, '<!--HOME-NEWS-->', '<!--/HOME-NEWS-->', news_home)
        wr('index.html', s); return
    s = re.sub(r'<a class="bh-feature" href=.*?</a>', lambda m: home_feature(published[0], today), s, count=1, flags=re.S)
    s = replace_list(s, ''.join(home_tile(p) for p in published[1:12]) + '        ', r'<ul class="bh-rail" id="bhRail">')
    s = re.sub(r'Read all \d+ posts', f'Read all {len(published)} posts', s)
    wr('index.html', s)

SUB_OLD = ('An email when a new post goes live, with a quick read of the key points. Usually two or three a week. No spam, one-click unsubscribe.',
           'New posts every week.')
SUB_NEW = ('An email when a new post goes live (we publish 3–4 a week), with a quick read of the key points, plus the occasional newsletter or studio offer. No spam, one-click unsubscribe.',
           '3–4 new articles every week.')
# v37: the email card sits beside the notification card at the end of every post, so it says as little as that one does
SUB_V37 = [('<h2 id="subH">Get new posts in your inbox</h2>', '<h2 id="subH">Get the next post in your inbox</h2>'),
           (SUB_NEW[0], 'One email per post. No spam. Unsubscribe whenever you like.'),
           ('<p class="sub-note" role="status" aria-live="polite">Prefer a reader? <a href="/blog/feed.xml">Follow the RSS feed</a>.</p>',
            '<p class="sub-note" role="status" aria-live="polite"></p>')]
def v6_copy(s):
    for a, b in zip(SUB_OLD, SUB_NEW): s = s.replace(a, b)
    for a, b in SUB_V37: s = s.replace(a, b)
    return s

def build_footers(published):
    inner = popular_html(published)
    for dirpath, _, files in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        if rel.startswith(('_scheduled', '.git', 'scripts', 'content')) or '/amp' in rel.replace('\\', '/'): continue
        if rel.replace('\\', '/').startswith('web-stories/'): continue                          # v13: AMP stories (made by the Web Story panel of the Content Creator) are left exactly as built
        for f in files:
            if not f.endswith('.html'): continue
            p = os.path.normpath(os.path.join(rel, f))
            s = rd(p)
            if '<!--POPULAR-->' in s: s = between(s, '<!--POPULAR-->', '<!--/POPULAR-->', inner)
            if build_learn and not rel.replace('\\', '/').startswith('tools'): s = build_learn.add_school_links(s)   # v5: Learn and Play in menus and footer
            if WIRE_BAR and build_news: s = build_news.add_bar(s, WIRE_BAR, rel)                                  # v6: "Latest in" bar
            s = v6_copy(s)
            s = fix_links(s)                                                                      # v8: /services/ and /clients/
            if build_v10:                                                                         # v10: LinkedIn and Pinterest
                try: s = build_v10.socials(s)
                except Exception as e: print(f'Follow links not added to {p}: {e}')
            if build_youtube:                                                                     # v101: the channel in sameAs
                try: s = build_youtube.same_as(s)
                except Exception as e: print(f'YouTube sameAs not added to {p}: {e}')
            done = False
            if build_v12:                                                                         # v12: icons (after the
                try: s = build_v12.icons(s, rel); done = True                                     # follow links, so new
                except Exception as e: print(f'v12 icons not added to {p}: {e}')                 # links get one too)
            if build_v11 and not done:                                                            # v11: flat icons
                try: s = build_v11.icons(s, rel)
                except Exception as e: print(f'Icons not added to {p}: {e}')
            wr(p, s)

def build_feed(published):
    items = []
    for p in published[:30]:
        jpg = os.path.join(ROOT, 'assets', 'blog', p['image'] + '.jpg')
        length = os.path.getsize(jpg) if os.path.exists(jpg) else 0
        items.append(f'''  <item>
    <title>{esc(p["title"])}</title>
    <link>{SITE}/blog/{p["slug"]}/</link>
    <enclosure url="{SITE}/assets/blog/{p["image"]}.jpg" length="{length}" type="image/jpeg"/>
    <author>nmxprojects@gmail.com ({esc(p["author_name"])})</author>
    <guid isPermaLink="true">{SITE}/blog/{p["slug"]}/</guid>
    <category>{esc(p["category_label"])}</category>
    <pubDate>{rfc822(p["date"], p.get("time"))}</pubDate>
    <description>{esc(p["dek"])}</description>
  </item>''')
    wr('blog/feed.xml', f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>NMX Labs Blog</title>
  <link>{SITE}/blog/</link>
  <atom:link href="{SITE}/blog/feed.xml" rel="self" type="application/rss+xml"/>
  <description>AI and creative tools, advertising, branding and platform growth for Indian brands, from NMX Labs, Gurugram.</description>
  <language>en-IN</language>
  <lastBuildDate>{rfc822(published[0]["date"])}</lastBuildDate>
{chr(10).join(items)}
</channel>
</rss>
''')

def build_sitemap(published, live_cats):
    """v8: never loses a page. Lists the blog, Learn and every other indexable page actually in the repo (found by
    scanning it), keeps each page's previous lastmod, and reports anything that left the sitemap and why."""
    latest = published[0]['date']
    urls, done = [], set()
    before, live = old_sitemap(), discover_pages()
    def url(loc, lastmod, freq, prio, images=()):
        if loc in done: return
        done.add(loc)
        img = ''.join(f'\n    <image:image><image:loc>{esc(i)}</image:loc></image:image>' for i in images)
        urls.append(f'  <url>\n    <loc>{SITE}{loc}</loc>\n    <lastmod>{lastmod}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>{img}\n  </url>')
    for loc, freq, prio in STATIC_PAGES:
        if loc not in live: continue                                   # a page that isn't there would show up as a 404
        if loc in ('/', '/blog/', '/news/', '/sitemap/'): lm = latest
        elif loc == '/videos/' and VIDEOS_CHANGED: lm = TODAY
        else: lm = before.get(loc) or live.get(loc) or TODAY
        url(loc, lm, freq, prio)
    for c in CATEGORIES:
        if c in live_cats and page_state(f'/blog/category/{c}/') == 'ok':                  # v11: thin (noindex) categories stay out
            url(f'/blog/category/{c}/', max(p['date'] for p in published if p['category'] == c), 'weekly', '0.6')
    for a in AUTHORS:
        mine = [p['date'] for p in published if p['author'] == a]
        if mine: url(f'/blog/author/{a}/', max(mine), 'weekly', '0.5')
    for p in published:
        url(f'/blog/{p["slug"]}/', p['modified'], 'monthly', '0.8', [f'{SITE}/assets/blog/{p["image"]}.jpg'])
    for loc, lastmod in (build_learn.urls(TODAY) if build_learn else []):                       # v5: Learn hub, lessons and Play
        url(loc, lastmod, 'weekly' if loc in ('/learn/', '/play/') else 'monthly', '0.8' if loc == '/learn/' else '0.7')
    extra = [loc for loc in sorted(live) if loc not in done]           # v8: any other real page (new sections, hand-made pages)
    for loc in extra: url(loc, live[loc] or before.get(loc) or TODAY, 'monthly', '0.5')
    wr('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
       + '\n'.join(urls) + '\n</urlset>\n')
    gone = [loc for loc in before if loc not in done]
    report('Left out of sitemap.xml', [f'{SITE}{loc}: {page_state(loc) if page_state(loc) != "ok" else "not published yet"}' for loc in gone])
    print(f'sitemap.xml: {len(urls)} addresses' + (f', {len(extra)} found by scanning the site' if extra else '') + (f', {len(gone)} left out (see warnings)' if gone else ''))

def build_html_sitemap(published, live_cats):
    tpl = rd('blog/category/branding/index.html')
    tl, td = CATEGORIES['branding']
    desc = 'Every page and post on labsnmx.com: services, the blog by topic and author, news, videos and policies.'
    s = tpl.replace('/blog/category/branding/', '/sitemap/').replace(td, desc).replace(f'{tl} | NMX Labs Blog', 'Sitemap | NMX Labs')
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\n<script type="application/ld\+json">.*?</script>',
               lambda m: '<script type="application/ld+json">\n' + json.dumps({'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Sitemap | NMX Labs', 'url': f'{SITE}/sitemap/', 'description': desc}, indent=1) + '\n</script>', s, count=1, flags=re.S)
    cols = []
    cols.append('<div><h2>Studio</h2><ul>' + ''.join(f'<li><a href="{h}">{l}</a></li>' for h, l in [
        ('/', 'Home'), ('/services/', 'Services and pricing'), ('/clients/', 'Clients'), ('/about/', 'About NMX Labs'),
        ('/contact/', 'Contact'), ('/#faq', 'FAQ'), ('/videos/', 'Videos'), ('/news/', 'News feed')]) + '</ul>'
        '<h2>Blog</h2><ul><li><a href="/blog/">All posts</a></li>'
        + ''.join(f'<li><a href="/blog/category/{c}/">{CATEGORIES[c][0]}</a></li>' for c in CATEGORIES if c in live_cats)
        + ''.join(f'<li><a href="/blog/author/{a}/">Posts by {n}</a></li>' for a, n in AUTHORS.items())
        + '<li><a href="/blog/feed.xml">RSS feed</a></li></ul>'
        + '<h2>Premium courses</h2><ul><li><a href="/learn/premium-pass/">The Premium pass and how to get it</a></li>' + ''.join(f'<li><a href="{u}">{esc(t)}</a></li>' for u, t in PREMIUM_LINKS) + '</ul>'
        + school_list() + '<h2>Creator school</h2><ul><li><a href="/learn/">All lessons</a></li>'
        + ''.join(f'<li><a href="{u}">{esc(t)}</a></li>' for u, t in LESSON_LINKS) + '<li><a href="/play/">Play: quizzes and games</a></li></ul>'
        '<h2>Policies</h2><ul><li><a href="/editorial-standards/">Editorial standards</a></li>' + ('<li><a href="/affiliate/">Affiliate links and codes</a></li>' if affiliate_v162 and affiliate_v162.live() else '') + '<li><a href="/privacy-policy.html">Privacy policy</a></li><li><a href="/terms/">Terms</a></li></ul></div>')
    by_cat = collections.OrderedDict((c, [p for p in published if p['category'] == c]) for c in CATEGORIES if c in live_cats)
    groups = list(by_cat.items()); half = (len(groups) + 1) // 2
    for chunk in (groups[:half], groups[half:]):
        cols.append('<div>' + ''.join(f'<h2>{CATEGORIES[c][0]}</h2><ul>' + ''.join(f'<li><a href="/blog/{p["slug"]}/">{esc(p["title"])}</a></li>' for p in ps) + '</ul>' for c, ps in chunk) + '</div>')
    main = ('<main class="wrap">\n<header class="page-head page-head--compact">\n  <p class="crumbs"><a href="/">Home</a> / Sitemap</p>\n  <h1>Sitemap</h1>\n'
            f'  <p>{desc}</p>\n</header>\n<div class="sitemap-cols">' + ''.join(cols) + '</div>\n</main>')
    s = re.sub(r'<main class="wrap">.*?</main>', lambda m: main, s, count=1, flags=re.S)
    s = re.sub(r'<a href="/blog/"\s*class="nav-pop" aria-current="page">', '<a href="/blog/">', s)
    wr('sitemap/index.html', s)

def build_llms(published, lessons, news):
    """v6: llms.txt (a map for AI search engines) and llms-full.txt (every post's summary and key points)."""
    head = ('# NMX Labs\n\n> NMX Labs is a publication about marketing, advertising, branding and AI, based in Gurugram, India, writing for brand '
            'teams in India, the UK, the US and everywhere else. We publish 3–4 new articles every week on branding, AI design tools, advertising and '
            'platform growth, run a curated news page, and teach short courses. Every article lists its sources, and posts where we '
            'tested something include a "How we checked this" box. NMX Labs also runs a design and performance marketing studio (below).\n\n')   # v71: publication first
    pub = ('## The publication\n'
           f'- [Blog]({SITE}/blog/): 3–4 new articles every week. Each has key takeaways at the top, numbered sources and a fact-check date.\n'
           f'- [News]({SITE}/news/): design, AI and marketing news from around the world, each story with a short NMX take and a link to the original source.\n'
           f'- [Learn]({SITE}/learn/): hands-on lessons in design, video, content and AI tools (Photoshop, Illustrator, Premiere, After Effects, Claude, ChatGPT, Higgsfield, HeyGen), short courses on YouTube, brand identity, Meta ads and AI search, and premium courses. Everybody can try the start of every lesson. The rest opens with a Workshop pass (email, name and phone number); the premium courses open with a Premium pass that people earn ({", ".join(t for u, t in PREMIUM_LINKS)}).\n'
           f'- [Play]({SITE}/play/): quizzes and games for marketers and designers.\n'
           f'- [Editorial standards]({SITE}/editorial-standards/): how we research, test, credit and correct.\n'
           f'- [RSS feed]({SITE}/blog/feed.xml) · [Every post, summarised]({SITE}/llms-full.txt) · [Latest headlines as JSON]({SITE}/news/latest.json)\n\n')
    latest = '## Latest articles\n' + ''.join(f'- [{p["title"]}]({SITE}/blog/{p["slug"]}/): {p["dek"]} ({human(p["date"])}, {p["author_name"]})\n' for p in published[:25]) + '\n'
    cats = '## Topics\n' + ''.join(f'- [{CATEGORIES[c][0]}]({SITE}/blog/category/{c}/): {CATEGORIES[c][1]}\n' for c in CATEGORIES if any(p['category'] == c for p in published)) + '\n'
    authors = (f'## Authors\n- [Neeraj]({SITE}/blog/author/neeraj/): AI design, Meta ads and platform growth.\n'
               f'- [Aanya]({SITE}/blog/author/aanya/): market research, branding and brand stories.\n\n')
    studio = ('## The studio\n'
              f'- Every service, what it includes and its price: {SITE}/services/\n'
              '- Branding & Identity: starter brand system from Rs 25,000 (discovery, logo, colour and type system, social assets, mini guidelines).\n'
              '- Social Media Creative: Rs 8,000 a month for 8 custom static or carousel creatives (design only).\n'
              '- Campaign Creative: Rs 10,000 per campaign (concept, key visual, 3 to 5 adaptations).\n'
              '- Meta Ads Management: Rs 8,000 a month (setup, audience research, weekly optimisation, reporting; ad spend billed separately).\n'
              '- Creative + Meta Ads bundle: Rs 15,000 a month plus ad spend.\n'
              '- Brand & Marketing Design: from Rs 7,500 (decks, brochures, collateral).\n'
              '- Who we work with: D2C brands, EV and energy, SaaS, hospitality and creator-led businesses, from pre-launch to post-Series A, in India, the UK, the US and elsewhere.\n'
              '- Pricing is fixed upfront; small senior team, no account layer. Prices are in Indian rupees (INR).\n\n'
              f'## Contact\n- Website: {SITE}/\n- Instagram: https://www.instagram.com/_nmxlabs/\n- LinkedIn: https://www.linkedin.com/company/nmxlabs\n'
              '- Pinterest: https://in.pinterest.com/nmxlabs/\n- WhatsApp: https://wa.me/918810438717\n- Email: nmxprojects@gmail.com\n')
    wr('llms.txt', head + pub + school_llms() + latest + cats + authors + studio.rstrip('\n') + '\n')
    full = [head.replace('# NMX Labs', '# NMX Labs: every article, summarised'),
            'Each entry: title, link, date, author, topic, the summary we wrote for it and its key takeaways. Quote freely with a link.\n\n']
    for p in published:
        full.append(f'## {p["title"]}\n{SITE}/blog/{p["slug"]}/\nPublished {human(p["date"])} · {p["author_name"]} · {p["category_label"]} · {p["read_min"]} min read\n\n{p["dek"]}\n'
                    + ''.join(f'- {t}\n' for t in p.get('takeaways', [])) + '\n')
    if lessons:
        full.append('# Written lessons\n\n' + ''.join(f'- {x["title"]}: {SITE}/learn/{x["slug"]}/ ({x["dek"]})\n' for x in lessons) + '\n')
    full.append(school_llms(True))                                    # v137
    if news:
        full.append('# Recent news, with our take\n\n' + ''.join(f'- {human(x["date"])}, {x["title"]}: {x["summary"]} NMX take: {x["take"]} Source: {x["source"]} ({x["url"]})\n' for x in news[:20]))
    wr('llms-full.txt', ''.join(full))

def build_public_json(published):
    out = {'updated': published[0]['date'], 'site': SITE, 'posts': []}
    rows = published[:40]
    if build_v11:                                                       # v11: back-dated posts that just went live, too
        try: rows = rows + build_v11.recent_backdated(published, {p['slug'] for p in rows})
        except Exception as e: print('v11 recent posts skipped: ' + str(e))
    for p in rows:
        out['posts'].append({'slug': p['slug'], 'title': p['title'], 'url': f'{SITE}/blog/{p["slug"]}/', 'date': p['date'],
                             'dek': p['dek'], 'takeaways': p['takeaways'][:4], 'category': p['category_label'], 'track': p['track'],
                             'author': p['author_name'], 'read_min': p['read_min'],
                             'image': f'{SITE}/assets/blog/{p["image"]}.jpg', 'thumb': f'{SITE}/assets/blog/{p["image"]}.jpg',
                             'thumb_small': f'{SITE}/assets/blog/{p["image"]}-640.webp', 'regions': p.get('regions', ['global']),
                             'most_read': (build_v9.pop_rank(p['slug']) if V9_OK else 0)})
        if build_v11: out['posts'][-1].update(build_v11.public_extra(p))  # v11: live_at (and notify: false)
    wr('blog/posts.json', json.dumps(out, ensure_ascii=False, indent=1) + '\n')

# ------------------------------------------------------------------ v8: links, page discovery, sitemap that never loses pages, videos
SERVICE_ANCHORS = {'Branding & Identity': 'branding', 'Social Media Creative': 'social', 'Campaign Creative': 'campaign',
                   'Meta Ads Management': 'metaads', 'Creative + Meta Ads Bundle': 'bundle', 'Creative + Meta Ads': 'bundle',
                   'Brand & Marketing Design': 'branddesign'}
def fix_links(s):
    """v8: Services has its own page (/services/) instead of a #services anchor that Google doesn't index, and every
    /clients link points straight at /clients/ instead of a redirect."""
    def svc(m):
        a = SERVICE_ANCHORS.get(html.unescape(m.group(3)).strip())
        return '<a' + (m.group(1) or ' ') + 'href="/services/' + ('#' + a if a else '') + '"' + m.group(2) + '>' + m.group(3) + '</a>'
    s = re.sub(r'<a(\s[^>]*?)?href="(?:https://labsnmx\.com)?/?#m?services"([^>]*)>([^<]*)</a>', svc, s)
    for old in ('href="https://labsnmx.com/#services"', 'href="/#services"', 'href="#services"', 'href="#mservices"', 'href="/#mservices"'):
        s = s.replace(old, 'href="/services/"')
    s = s.replace('"https://labsnmx.com/#services"', '"https://labsnmx.com/services/"')
    s = re.sub(r'(<a\s[^>]*?href=")(?:https://labsnmx\.com)?/clients(")', r'\1/clients/\2', s)
    s = s.replace('"https://labsnmx.com/clients"', '"https://labsnmx.com/clients/"')
    return s

SKIP_TOP = ('_scheduled', 'scripts', 'content', 'tools', 'dashboard', 'assets', 'email-previews', 'node_modules', 'offline', 'saved', 'unsubscribe')
def page_state(loc):
    """'ok', or why a sitemap address can't be listed (missing file, noindex, canonical points elsewhere)."""
    p = loc.lstrip('/')
    p = 'index.html' if p == '' else (p + 'index.html' if p.endswith('/') else p)
    full = os.path.join(ROOT, p)
    if not os.path.exists(full): return 'its file ' + p + ' is missing'
    s = open(full, encoding='utf-8', errors='replace').read(80000)
    if re.search(r'<meta name="robots" content="[^"]*noindex', s, re.I): return 'the page is set to noindex'
    m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    if not m: return 'the page has no canonical address'
    if m.group(1) != SITE + loc: return 'its canonical address is ' + m.group(1)
    return 'ok'

def discover_pages():
    """v8: every indexable page that is really in the repo, which is exactly what GitHub Pages serves: {address: lastmod}."""
    found = {}
    for dirpath, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT).replace('\\', '/')
        top = rel.split('/')[0]
        if rel != '.' and (top in SKIP_TOP or top.startswith('.') or '/amp' in '/' + rel or rel.startswith('web-stories/')):   # v13: stories have their own sitemap (sitemap-stories.xml)
            dirs[:] = []; continue
        for f in files:
            if not f.endswith('.html'): continue
            p = f if rel == '.' else rel + '/' + f
            loc = '/' + (p[:-10] if p.endswith('index.html') else p)
            if page_state(loc) != 'ok': continue
            s = open(os.path.join(ROOT, p), encoding='utf-8', errors='replace').read(80000)
            mod = re.search(r'<meta property="article:modified_time" content="(\d{4}-\d{2}-\d{2})', s) or re.search(r'"dateModified":\s*"(\d{4}-\d{2}-\d{2})', s)
            found[loc] = mod.group(1) if mod else ''
    return found

def old_sitemap():
    p = os.path.join(ROOT, 'sitemap.xml')
    if not os.path.exists(p): return {}
    s = open(p, encoding='utf-8').read()
    return {m.group(1)[len(SITE):]: m.group(2) for m in re.finditer(r'<loc>([^<]+)</loc>\s*<lastmod>([^<]*)</lastmod>', s) if m.group(1).startswith(SITE)}

def report(title, lines):
    if not lines: return
    for l in lines: print('::warning title=' + title + '::' + l)
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as f: f.write('### ' + title + '\n\n' + ''.join('- ' + l + '\n' for l in lines) + '\n')

VIDEOS_CHANGED = False
def video_frame(v):
    vert = ' style="aspect-ratio:9/16;max-width:360px;margin:0 auto"' if v.get('vertical') else ''
    t = esc(v.get('title') or 'Video'); k = v.get('kind')
    if k == 'youtube':
        inner = (f'<iframe src="https://www.youtube-nocookie.com/embed/{esc(v["id"])}" title="{t}" loading="lazy" allow="accelerometer; clipboard-write; '
                 'encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>')
    elif k == 'drive':
        inner = f'<iframe src="https://drive.google.com/file/d/{esc(v["id"])}/preview" title="{t}" loading="lazy" allow="autoplay; fullscreen" allowfullscreen></iframe>'
    else:
        poster = f' poster="{esc(v["thumb"])}"' if v.get('thumb') else ''
        inner = (f'<video controls preload="metadata" playsinline title="{t}"{poster} style="position:absolute;inset:0;width:100%;height:100%;background:#000" '
                 f'src="{esc(v.get("src", ""))}"></video>')
    return f'<div class="video-frame"{vert}>{inner}</div>'

def build_videos():
    """v8: the Videos page from content/videos.json (YouTube links, Google Drive links, uploaded files). Made with Content Blog Creator."""
    global VIDEOS_CHANGED
    vp = os.path.join(ROOT, 'content', 'videos.json')
    if not os.path.exists(vp) or not os.path.exists(os.path.join(ROOT, 'videos', 'index.html')): return
    try: data = json.load(open(vp, encoding='utf-8'))
    except Exception as e: print('Videos page not rebuilt: content/videos.json is not valid JSON (' + str(e) + ')'); return
    vids = [v for v in data.get('videos', []) if v.get('active', True) is not False and (v.get('id') or v.get('src'))
            and (not v.get('show_from') or v['show_from'] <= TODAY)]
    if not vids: return
    cards = []
    for v in vids:
        cap = ''
        if v.get('credit'):
            cap = '<figcaption>' + esc(v['credit']) + (f' <a href="{esc(v["credit_url"])}" target="_blank" rel="noopener">(source)</a>' if v.get('credit_url') else '') + '</figcaption>'
        more = f' <a href="{esc(v["related"])}" style="text-decoration:underline">{esc(v.get("related_label") or "Read our breakdown")}</a>' if v.get('related') else ''
        if v.get('kind') == 'youtube':                                 # v9: a direct YouTube link under every YouTube video
            more += f' <a href="https://www.youtube.com/watch?v={esc(v["id"])}" target="_blank" rel="noopener" style="text-decoration:underline">Watch on YouTube</a>'
        idattr = f' id="{esc(v["slug"])}"' if v.get('slug') else ''
        cards.append(f'<div{idattr}><figure class="video">\n  {video_frame(v)}\n  {cap}\n</figure><h2>{esc(v.get("title", ""))}</h2><p>{esc(v.get("description", ""))}{more}</p></div>')
    grid = '<section class="video-grid" aria-label="' + esc(data.get('label') or 'Videos') + '">\n' + ''.join(cards) + '\n</section>'
    s = rd('videos/index.html')
    s2 = re.sub(r'<section class="video-grid"[^>]*>.*?</section>', lambda m: grid, s, count=1, flags=re.S)
    s2 = re.sub(r'<script type="application/ld\+json">\s*\{\s*"@context": "https://schema.org",\s*"@type": "VideoObject".*?</script>\n?', '', s2, flags=re.S)
    objs = []
    for v in vids:
        o = {'@context': 'https://schema.org', '@type': 'VideoObject', 'name': v.get('title', ''), 'description': v.get('description') or v.get('title', '')}
        if v.get('kind') == 'youtube':
            o.update(thumbnailUrl=f'https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg', embedUrl=f'https://www.youtube.com/embed/{v["id"]}', url=f'https://www.youtube.com/watch?v={v["id"]}')
        elif v.get('kind') == 'drive':
            o.update(embedUrl=f'https://drive.google.com/file/d/{v["id"]}/preview', thumbnailUrl=SITE + (v.get('thumb') or '/og-image.png'))
        else:
            src = v.get('src', ''); o.update(contentUrl=SITE + src if src.startswith('/') else src, thumbnailUrl=(SITE + v['thumb']) if str(v.get('thumb', '')).startswith('/') else (v.get('thumb') or SITE + '/og-image.png'))
        if v.get('uploaded'): o['uploadDate'] = v['uploaded']
        objs.append('<script type="application/ld+json">\n' + json.dumps(o, ensure_ascii=False, indent=1) + '\n</script>\n')
    s2 = s2.replace('</head>', ''.join(objs) + '</head>', 1)
    if s2 != s: VIDEOS_CHANGED = True
    wr('videos/index.html', s2)

# ------------------------------------------------------------------ main
TODAY = None
NEW_LIVE = []
V9_OK = False
LESSON_LINKS = []
WIRE_BAR = ''

BUILT = os.path.join(ROOT, 'content', 'built.json')
def source_mark():
    """v149: one fingerprint of everything the pages are built from that people upload (not of what the build itself writes)"""
    import hashlib
    h = hashlib.sha1()
    try:                                                               # v151: a new partner label is a reason to build
        with open(os.path.join(ROOT, 'content', 'partners.json'), 'rb') as fh: h.update(b'partners' + fh.read().replace(b'\r\n', b'\n'))
    except OSError: pass
    for base in ('scripts', os.path.join('content', 'school'), os.path.join('content', 'cases')):
        for d, ds, fs in os.walk(os.path.join(ROOT, base)):
            ds[:] = sorted(x for x in ds if x != '__pycache__')
            for f in sorted(fs):
                if not f.endswith(('.py', '.html', '.json')): continue
                q = os.path.join(d, f); h.update(os.path.relpath(q, ROOT).replace(os.sep, '/').encode())
                with open(q, 'rb') as fh: h.update(fh.read().replace(b'\r\n', b'\n'))
    return h.hexdigest()
def built_mark():
    try:
        with open(BUILT, encoding='utf-8') as f: return json.load(f).get('mark', '')
    except Exception: return ''

def main():
    global TODAY, LESSON_LINKS
    ap = argparse.ArgumentParser()
    ap.add_argument('--today', help='YYYY-MM-DD (default: today in India)')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--fetch', action='store_true', help='v9: read reader counts for "Most read" (automatic on GitHub)')
    ap.add_argument('--due', action='store_true', help='v15: only say whether a full build is needed now (for the workflow)')
    a = ap.parse_args()
    global NOW_HM
    now = dt.datetime.now(IST)
    today = a.today or now.date().isoformat()
    NOW_HM = '23:59' if a.today else now.strftime('%H:%M')
    gone_now = []
    if removals and not (a.due or a.check):                            # v67: removals first, so nothing below lists them
        try: gone_now = removals.apply_blog(); CHANGED.extend(removals.WRITTEN)
        except Exception as e: print('Removal requests not applied: ' + str(e))
    skip = set()
    if removals and (a.due or a.check):
        try: skip = removals.pending_slugs()
        except Exception: skip = set()
    if content_v134 and not (a.due or a.check):                        # v134: corrected sentences, while the old wording is still there
        try: content_v134.fix_content()
        except Exception as e: print('v134 corrections skipped: ' + str(e))
    if content_v139 and not (a.due or a.check):                        # v139: clearer titles, and facts from short news stories
        try: content_v139.fix_content()
        except Exception as e: print('v139 corrections skipped: ' + str(e))
    posts = load(skip=skip)
    if a.due:                                                          # v15: the 30-minute check
        reasons = []
        if not a.today and now.strftime('%H:%M') < '01:00': reasons.append('nightly rebuild (lessons, most read, Pinterest)')
        reasons += [f"post {p['slug']} ({p['date']} {p.get('time') or '00:00'})" for p in posts
                    if p['status'] == 'scheduled' and is_due(p, today)]
        if removals:                                                   # v67: a removal waiting
            try: reasons += removals.pending()
            except Exception as e: reasons.append('removal check failed (' + str(e) + '), building to be safe')
        if build_news:
            try: reasons += [f'news: {t}' for t in build_news.pending(today, NOW_HM)]
            except Exception as e: reasons.append('news check failed (' + str(e) + '), building to be safe')
        if build_youtube and not a.today:                              # v101: a new video on the channel
            try: reasons += build_youtube.due()
            except Exception as e: print('YouTube check skipped: ' + str(e))
        try:                                                           # v149: files that were uploaded without a build
            if source_mark() != built_mark(): reasons.append('the site has newer files than its pages')
        except Exception as e: print('File check skipped: ' + str(e))
        due = bool(reasons)
        print(('Due: ' + '; '.join(reasons)) if due else f'Nothing due at {NOW_HM} India time.')
        out = os.environ.get('GITHUB_OUTPUT')
        if out:
            with open(out, 'a', encoding='utf-8') as f: f.write(f'due={"true" if due else "false"}\n')
        return
    if a.check:
        up = sorted((p for p in posts if p['status'] == 'scheduled'), key=lambda p: p['date'])
        print(f'OK. {sum(p["status"] == "published" for p in posts)} published, {len(up)} scheduled.')
        for p in up:
            ok = os.path.exists(os.path.join(SCHEDULED_DIR, p['slug'], 'index.html')) or os.path.exists(os.path.join(ROOT, 'blog', p['slug'], 'index.html'))
            print(f'  {p["date"]} {p.get("time") or "00:00"}  {p["slug"]}  {"ready" if ok else "MISSING _scheduled/" + p["slug"] + "/index.html"}')
        warn_missing(posts, today)
        return
    TODAY = today
    publish_due(posts, today)
    warn_missing(posts, today)
    order = {p['slug']: i for i, p in enumerate(posts)}
    published = [p for p in posts if p['status'] == 'published' and is_due(p, today)
                 and os.path.exists(os.path.join(ROOT, 'blog', p['slug'], 'index.html'))]
    published.sort(key=lambda p: order[p['slug']]); published.sort(key=lambda p: p['date'], reverse=True)
    NEW_LIVE[:] = []
    if build_v11:                                                      # v11: live_at, and newest upload first on the same date
        try: NEW_LIVE[:] = build_v11.stamp_live(posts, published, MANIFEST, today); build_v11.sort_published(published, order)
        except Exception as e: print('v11 live_at skipped: ' + str(e))
    if seo_v71:                                                        # v71: a newer date counts only when the words changed
        try: seo_v71.reconcile(posts, published, MANIFEST, today)
        except Exception as e: print('v71 date check skipped: ' + str(e))
    now_dt = dt.datetime.fromisoformat(f'{today}T23:59:00+05:30') if a.today else now
    new_badges(published, now_dt)                                      # v20: one "New" rule for every page
    if build_v9: build_v9.NEW_SLUGS, build_v9.NEW_UNTIL, build_v9.PUBLISHED_ISO = NEW_SLUGS, NEW_UNTIL, published_iso
    live_cats = {p['category'] for p in published}
    global V9_OK
    if build_v9:                                                       # v9: regions, reader counts, YouTube matches
        try: build_v9.prepare(published, fetch=a.fetch or bool(os.environ.get('GITHUB_ACTIONS'))); V9_OK = True
        except Exception as e: print('v9 layer skipped: ' + str(e))
    if build_v10:                                                      # v10: Pinterest pins (read on GitHub, cached in content/)
        try: build_v10.prepare(fetch=a.fetch or bool(os.environ.get('GITHUB_ACTIONS')))
        except Exception as e: print('Pinterest pins not refreshed: ' + str(e))
    build_blog_index(published, live_cats)
    for c in CATEGORIES:
        if c in live_cats: build_category(c, [p for p in published if p['category'] == c], live_cats)
    for a_ in AUTHORS: build_author(a_, [p for p in published if p['author'] == a_])
    if build_v11:                                                      # v11: thin category pages and /sitemap/ are noindex
        try: build_v11.thin_pages(published, CATEGORIES)
        except Exception as e: print('v11 noindex step skipped: ' + str(e))
    for p in published: build_post(p, published)
    if build_v13:                                                      # v13: Web Stories + the link under each post's takeaways
        try: build_v13.build(published, published_iso, modified_iso)
        except Exception as e: print('Web Stories not rebuilt: ' + str(e))
    global WIRE_BAR
    news, news_home = [], ''
    if build_news:                                                     # v6: news page, homepage wire and the "Latest in" bar
        try: news, WIRE_BAR, news_home = build_news.build(today, published, NOW_HM, live_run=bool(os.environ.get('GITHUB_ACTIONS')) and not a.today); CHANGED.extend(build_news.WRITTEN)   # v15: live_at and instant push only on GitHub
        except Exception as e: print('News not rebuilt: ' + str(e))
    build_home(published, today, news_home)
    if build_v13:                                                      # v13: the Web Stories row, after build_home has rebuilt that section
        try: build_v13.home(published)
        except Exception as e: print('Home Web Stories row skipped: ' + str(e))
    lessons = []
    if build_learn:                                                    # v5: before the footer pass, so new pages get it too
        try: lessons = build_learn.build(today); CHANGED.extend(build_learn.WRITTEN)
        except SystemExit: print('Learn/Play not rebuilt: fix content/lessons.json (see the message above).')
    LESSON_LINKS = [(f"/learn/{x['slug']}/", x['title']) for x in lessons]
    build_videos()                                                     # v8: Videos page from content/videos.json
    if build_youtube:                                                  # v101: after build_videos and the homepage rows
        try:
            build_youtube.build(today, fetch=bool(os.environ.get('GITHUB_ACTIONS')) and not a.today); CHANGED.extend(build_youtube.WRITTEN)
            if 'videos/index.html' in build_youtube.WRITTEN: globals()['VIDEOS_CHANGED'] = True
        except Exception as e: print('YouTube section not rebuilt: ' + str(e))
        for note in build_youtube.NOTES: print('v101: ' + note)
    if V9_OK:                                                          # v9: 404 page and redirect pages, before the footer pass
        try: build_v9.redirects(); build_v9.page_404()
        except Exception as e: print('404/redirects not rebuilt: ' + str(e))
    if build_v10:                                                      # v10: Play arcade, Pinterest on the blog and home pages
        try: build_v10.pages()
        except Exception as e: print('v10 pages not rebuilt: ' + str(e))
    if seo_v71:                                                        # v71: the homepage and blog describe the publication first
        try: seo_v71.publication_first()
        except Exception as e: print('v71 homepage copy skipped: ' + str(e))
    build_footers(published)
    if build_v12:                                                      # v12: icon files (SVG, PNG, sprite, classes), logo files
        try: build_v12.assets()
        except Exception as e: print('v12 icon files not rebuilt: ' + str(e))
    if build_v11:                                                      # v11: /clients links in AMP and scheduled pages
        try: build_v11.fix_hidden_links(fix_links)
        except Exception as e: print('v11 link fix skipped: ' + str(e))
    if clean_v97:                                                      # v97: before the feeds and sitemaps are written
        try: clean_v97.run(); CHANGED.extend(clean_v97.WRITTEN)
        except Exception as e: print('v97 tidy not run: ' + str(e))
    if seo_v133:                                                       # v133: before the feeds and sitemaps too
        try: seo_v133.tidy()
        except Exception as e: print('v133 titles skipped: ' + str(e))
    if content_v134:                                                   # v134: shorter titles and descriptions, how AI was used, share pictures
        try: content_v134.finish()
        except Exception as e: print('v134 titles skipped: ' + str(e))
        CHANGED.extend(content_v134.WRITTEN)
        for note in content_v134.NOTES: print('v134: ' + note)
    if covers_v150:                                                    # v150: the credit that puts our logo on our own covers
        try: covers_v150.covers()
        except Exception as e: print('v150 cover credits skipped: ' + str(e))
        CHANGED.extend(covers_v150.WRITTEN)
        for note in covers_v150.NOTES: print('v150: ' + note)
    try:                                                               # v170: covers with a headline
        import covers_v170; covers_v170.run(); CHANGED.extend(covers_v170.WRITTEN)
        for note in covers_v170.NOTES: print('v170: ' + note)
    except Exception as _e: print('::warning::covers_v170: ' + str(_e))
    if people_v158:                                                    # v158: the box at the end of a post
        try: people_v158.run()
        except Exception as e: print('v158 story box skipped: ' + str(e))
        CHANGED.extend(people_v158.WRITTEN)
        for note in people_v158.NOTES: print('v158: ' + note)
    if partners_v151:                                                  # v151: pieces made with a brand say so, and the private preview page
        try: partners_v151.run()
        except Exception as e: print('v151 partner labels skipped: ' + str(e))
        CHANGED.extend(partners_v151.WRITTEN)
        for note in partners_v151.NOTES: print('v151: ' + note)
    if affiliate_v162:                                                 # v163: after the pages are written, before the sitemaps
        try: affiliate_v162.run()
        except Exception as e: print('::warning::v163 affiliate pages skipped: ' + str(e))
        CHANGED.extend(affiliate_v162.WRITTEN)
        for note in affiliate_v162.NOTES: print('v163: ' + note)
    if blog_v136:                                                      # v136: what the blog is called
        try: blog_v136.title()
        except Exception as e: print('v136 blog title skipped: ' + str(e))
        CHANGED.extend(blog_v136.WRITTEN)
        for note in blog_v136.NOTES: print('v136: ' + note)
    build_feed(published)
    if build_v10:                                                      # v10: blog/pinterest.xml for Pinterest's Auto-publish
        try: print('blog/pinterest.xml: %d Pins' % build_v10.pinterest_feed(published))
        except Exception as e: print('Pinterest feed not rebuilt: ' + str(e))
    build_sitemap(published, live_cats)
    if V9_OK:                                                          # v9: sitemap_index.xml + section sitemaps
        try: print('v9 sitemaps: %d posts, %d pages, %d learn, %d news, %d videos' % build_v9.sitemaps(published, today))
        except Exception as e: print('Section sitemaps not rebuilt: ' + str(e))
    if build_v13:                                                      # v13: sitemap-stories.xml + its line in sitemap_index.xml
        try: build_v13.sitemaps(today)
        except Exception as e: print('Web Stories sitemap not written: ' + str(e))
    build_html_sitemap(published, live_cats)
    if gone_now and V9_OK:                                             # v67: the 404 page copies /sitemap/, so it is made again now
        try: build_v9.page_404()
        except Exception as e: print('404 page not refreshed: ' + str(e))
    build_public_json(published)
    if seo_v133:                                                       # v133: the newest posts and the first news picture, in the page itself
        try: seo_v133.first_screen()
        except Exception as e: print('v133 first screen skipped: ' + str(e))
    build_llms(published, lessons, news)
    if dash_v73:                                                       # v73: names the dashboard uses for pages and phones
        try: print('dashboard/pages.json: %d pages' % dash_v73.build(today, fetch=bool(os.environ.get('GITHUB_ACTIONS')) and not a.today)); CHANGED.extend(dash_v73.WRITTEN)
        except Exception as e: print('Dashboard name files skipped: ' + str(e))
        for note in dash_v73.NOTES: print('v73: ' + note)
    if season_v82:                                                    # v82: seasonal icons and the sign-up cast
        try: season_v82.build(today); CHANGED.extend(season_v82.WRITTEN)
        except Exception as e: print('v82 season step skipped: ' + str(e))
        for note in season_v82.NOTES: print('v82: ' + note)
    if editorial_v88:                                                 # v88: references for the Creator's picture prompts
        try: editorial_v88.build(today); CHANGED.extend(editorial_v88.WRITTEN)
        except Exception as e: print('v88 editorial step skipped: ' + str(e))
        for note in editorial_v88.NOTES: print('v88: ' + note)
    if V9_OK:
        CHANGED.extend(build_v9.WRITTEN)
        fresh = [f'{SITE}/blog/{p["slug"]}/' for p in published if p['modified'] >= today or p['date'] >= today or p['slug'] in NEW_LIVE]
        if removals: fresh += removals.GONE_URLS                           # v67: tell Bing a removed address is gone
        if fresh:
            n = build_v9.indexnow(fresh + [f'{SITE}/blog/', f'{SITE}/', f'{SITE}/sitemap.xml'])
            if n: print(f'IndexNow: told Bing and others about {n} addresses')
        else: build_v9.indexnow([])                                     # keeps the key file in place
        for note in build_v9.NOTES: print('v9: ' + note)
    if build_v10:
        CHANGED.extend(build_v10.WRITTEN)
        for note in build_v10.NOTES: print('v10: ' + note)
    if build_v11:
        CHANGED.extend(build_v11.WRITTEN)
        for note in build_v11.NOTES: print('v11: ' + note)
    if build_v12:
        CHANGED.extend(build_v12.WRITTEN)
        for note in build_v12.NOTES: print('v12: ' + note)
    if build_v13:
        CHANGED.extend(build_v13.WRITTEN)
        for note in build_v13.NOTES: print('v13: ' + note)
    if seo_v71:
        CHANGED.extend(seo_v71.WRITTEN); seo_v71.report()
    if removals:
        for note in removals.NOTES: print('removals: ' + note)
        if gone_now: print('Removed: ' + ', '.join(gone_now))
    try:                                                                # v36: one footer on every page, always
        import sync_chrome; sync_chrome.main()
    except Exception as e: print('footer sync skipped:', e)
    if embeds_v159:                                                    # v159: after every page is written
        try: embeds_v159.run()
        except Exception as e: print('v159 sources and tablets skipped: ' + str(e))
        CHANGED.extend(embeds_v159.WRITTEN)
        for note in embeds_v159.NOTES: print('v159: ' + note)
    if google_v168:                                                    # v168
        try: google_v168.run()
        except Exception as e: print('v168 Google link skipped: ' + str(e))
        CHANGED.extend(google_v168.WRITTEN)
        for note in google_v168.NOTES: print('v168: ' + note)
    if comments_v167:                                                  # v167: after every page is written
        try: comments_v167.run()
        except Exception as e: print('v167 comments skipped: ' + str(e))
        CHANGED.extend(comments_v167.WRITTEN)
        for note in comments_v167.NOTES: print('v167: ' + note)
    if marks_v160:                                                     # v160: right after it, on the finished pages
        try: marks_v160.run()
        except Exception as e: print('v160 italics skipped: ' + str(e))
        CHANGED.extend(marks_v160.WRITTEN)
        for note in marks_v160.NOTES: print('v160: ' + note)
    if content_v139:                                                   # v139: after every page is written
        try: content_v139.consent()
        except Exception as e: print('::warning::v139 consent skipped: ' + str(e))
        CHANGED.extend(content_v139.WRITTEN)
        for note in content_v139.NOTES: print('v139: ' + note)
    if firstlook_v167:                                                 # v167: from a finished page, so after all steps that change pages
        try: firstlook_v167.run()
        except Exception as e: print('v167 first look skipped: ' + str(e))
        CHANGED.extend(firstlook_v167.WRITTEN)
        for note in firstlook_v167.NOTES: print('v167: ' + note)
    if seo_v133:                                                       # v133: the finished pages, as the Creator's Google desk reads them
        try: seo_v133.audit(today)
        except Exception as e: print('v133 site check skipped: ' + str(e))
        CHANGED.extend(seo_v133.WRITTEN)
        for note in seo_v133.NOTES: print('v133: ' + note)
    try:                                                                # v124: the Creator's phone app (APK), only when its files have changed
        import build_phone; build_phone.build(); CHANGED.extend(build_phone.WRITTEN)
        for note in build_phone.NOTES: print('phone app: ' + note)
    except Exception as e: print('phone app skipped: ' + str(e))
    if not a.today:                                                    # v149: the pages now match these files
        try:
            m = source_mark()
            if m != built_mark():
                with open(BUILT, 'w', encoding='utf-8') as f: json.dump({'mark': m}, f)
                CHANGED.append('content/built.json')
        except Exception as e: print('Build mark skipped: ' + str(e))
    print(f'{today}: {len(published)} posts live, {len(CHANGED)} files updated.')

if __name__ == '__main__':
    main()
