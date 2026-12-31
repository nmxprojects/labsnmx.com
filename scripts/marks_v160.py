"""v160 (31 Dec 2026): words that stand out on the page, for the posts that are live and for every new one.

1. Italics. Pages asked Google Fonts for upright Inter only, so every italic was a slanted copy made by the browser. Blog posts and news pages
   ask for the real italic now; a browser fetches it only when a page has a word in italics.
2. Posts that were live on 31 December 2026 had one word in italics at most, and the newest had none. The words the voice leans on were chosen
   by hand (MARKS: *italics*, ==a highlighted sentence==). No word changes. Each post is done once and remembered in content/marks.json, so a
   mark taken off later in the Creator stays off.
3. The list of contents counts by itself. A heading that carries its own "2." no longer shows as "2. 2.".
Running it again changes nothing.
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = os.path.join(ROOT, 'content', 'marks.json')
WRITTEN, NOTES = [], []
OLD_FONT = re.compile(r'family=Inter:wght@400;500;600;700(&(?:amp;)?display=swap)')
NEW_FONT = r'family=Inter:ital,wght@0,400;0,500;0,600;0,700;1,400;1,600\1'
MARKS = {
 "five-indian-ad-campaigns-that-kept-winning-in-2026": [
  "has two category wins, not two *different* awards programmes.",
  "The campaign did not *arrive* in 2026, but it kept collecting",
  "Those are *case-reported* results, not independently audited figures.",
  "These totals count *category placements*, not a national ranking of ad recall.",
  "Several of these campaigns gave people something to *use* or take part in.",
  "Knowing exactly *what it counts* is more useful.",
  "==The more honest number is the one with a clear counting rule.==",
  "==The advertising had a job beyond explaining the brand.=="],
 "the-office-secret-santa-problem-starts-with-a-name": [
  "But the name draw solves only the *allocation* problem.",
  "Even *agreeing* on a budget does not make the decision easier.",
  "but it can also make choosing *harder*.",
  "==A wishlist should guide the giver, rather than become a compulsory shopping instruction.==",
  "A customer arriving with a Secret Santa assignment *already* has a reason to shop.",
  "group creation is only the *first* conversion point.",
  "The information should remain *optional*.",
  "==A large number of groups does not automatically mean a successful gifting experience.=="],
 "openai-skydive-usage-limits-the-cost-of-idle-listening": [
  "They are *not* hours reserved exclusively for Skydive.",
  "Typing is *not* free usage.",
  "The microphone should be on when you are *giving* spoken instructions",
  "==Mute voice input when you stop speaking; stop the task when you want the work to end.==",
  "Stopping a task and closing the feature are *different* actions.",
  "Judge it by whether the task finished *correctly*",
  "Skydive uses allowance *while it listens*, even if the person at the desk has stopped speaking.",
  "==The longer it listens or takes action, the more of your included usage it consumes.=="],
 "youtubes-new-india-creator-shows-four-asks-of-brands": [
  "==One show has a season, one has a track record, and the rest are promises.==",
  "==Until both exist, show-level sponsorship is a conversation, not a plan.=="],
 "ultraviolette-sells-ev-design-its-779-crore-plant-now-has-to": [
  "The sachet buyer meets the brand through the *price tag* first.",
  "Bookings are *not* sales",
  "The scooter is where Ultraviolette *finds out*.",
  "design was *never* the constraint.",
  "==Change what irritates users, keep what identifies the brand.=="],
 "one-indian-brand-two-ai-search-scores-and-a-44-point-gap": [
  "In practice *each* platform counts for a quarter",
  "The conclusion was *narrower* than the headline suggests:",
  "A blended score is not *wrong*.",
  "whether the breakdown *reaches* the pitch deck."],
 "searching-for-nano-banana-3-several-top-results-arent": [
  "That is *Google's* claim, not our result.",
  "Each post describes a *different* place to use it",
  "It *isn't* fine for a packshot going into a Meta ad.",
  "Neither page says it *is* Google"],
 "apollo-tyres-runs-ai-in-its-plants-and-cricket-in-its-ads": [
  "They tell a driver *nothing* about grip on a wet NH-48."],
 "panchayat-makes-fans-work-for-its-release-date-a-d2c-brand": [
  "The task and the delay look like one idea, but they are *two*.",
  "A withdrawal only stings if people were *waiting*.",
  "and then admits it *lied*.",
  "==Our rule of thumb for clients is simple: we'd reuse the task and drop the lie.=="],
 "spotifys-advertiser-wrapped-is-a-planning-tool-not-proof-of": [
  "But I would be careful about calling it *evidence* of advertising effectiveness.",
  "A listening preference is not a media strategy *by itself*.",
  "These are related, but they are *not* interchangeable.",
  "Incrementality asks whether the action would have happened *without* that advertising.",
  "My objection is not to the *recap*.",
  "Each answers a *different* measurement question."],
 "instagram-for-tv-india-reels-living-room-brands": [
  "Meta has *not* announced TV ad placements.",
  "Notice what that sentence leaves out: *ads*.",
  "On a phone, a Reel is often a *private*, one-person discovery moment.",
  "when *everyone* can see it.",
  "Use *fewer*, larger words.",
  "It is to make the idea work *in the room*."],
 "desi-batman-viral-sujal-jaiswar-ai-content": [
  "this was *not* an anonymous AI page reposting a prompt.",
  "People can recognise the melody *before* they understand the scene",
  "but a brand still needs a reason to *belong* in it.",
  "Desi Batman did *not* travel because AI made a superhero look expensive.",
  "The creative judgement made people *care* about it.",
  "but not necessarily *why* people kept sharing it."],
 "whatsapp-scheduled-messages-feature-latest-updates": [
  "it may *not* appear on every account immediately.",
  "*without* creating a WhatsApp account.",
  "Customer messaging still needs *clear consent*",
  "the *wider* product story is just as interesting."],
 "google-november-2026-core-update-calm-guide": [
  "Break it down *by page*, not just site-wide.",
  "Compare *like with like*.",
  "A click drop with *stable* rankings",
  "A core update *isn’t* a penalty.",
  "Add what *only you* have:"],
 "rebrand-for-ai-agents-docker-futurebrand": [
  "It’s what *machines* make in your name.",
  "This is a rebrand done for the *right* reason.",
  "is *guessing* what your brand is",
  "You need a better *rulebook*.",
  "Taste still sets the *ceiling*.",
  "that make you *you*."],
 "fmcg-brands-shifting-tv-to-digital-advertising-india": [
  "The *direction* is clear.",
  "A dashboard is *very* persuasive in a budget meeting.",
  "Some of the money changed *pipes*, not rooms.",
  "And British results don’t *automatically* travel to India.",
  "Pick *one* main job."],
 "john-lewis-christmas-ad-2026-backlash-vs-effectiveness": [
  "it was a rout. The internet *hated* it.",
  "The professional testers *loved* it.",
  "are answering *different* questions.",
  "The useful question is *what* people are angry about.",
  "If they’re angry about *values*, listen harder."],
 "blogging-is-dead-why-are-you-reading-this": [
  "Short version: *a lot* of blogging is dead.",
  "Just not the kind you’re reading *right now*.",
  "You can’t *average* your way to an opinion.",
  "A cost you *actually* paid.",
  "that could have been written by *anyone*.",
  "for *on purpose* is the best SEO there is."],
 "asia-cup-2026-cricket-sponsorship-brands": [
  "There is *more than one* Asia Cup story in 2026.",
  "Passion is the *easy* part.",
  "A cricket sponsorship is not *one* placement.",
  "does not necessarily need the *largest* logo.",
  "It needs the *clearest* connection"],
 "generative-video-d2c-ads-veo-firefly": [
  "Some of that is *real*.",
  "generate the world *around* the product, *film* the product.",
  "The lesson isn’t about *OpenAI*.",
  "Keep the *product* out of them.",
  "just not in the way the *demos* suggest."],
 "custom-brand-typefaces-india": [
  "the most-read text is often a *price*.",
  "even the ₹ sign can’t be *taken for granted*.",
  "It shows that “we use font X” is *not* a complete answer",
  "Most small brands do *not* need to commission their own font."],
 "latest-adobe-ai-updates-november-2026": [
  "A new camera angle of your product is a *guess*",
  "There is *no* team-wide control for admins yet.",
  "agents can only work with what they can *understand*."],
 "canva-figma-adobe-ai-design-war": [
  "Canva’s biggest move was giving something *away*.",
  "AI *dissolved* those borders.",
  "All three now *meter* AI use.",
  "The risk for Adobe is *price*.",
  "The mistake is switching *every time* a launch event"],
 "ten-minute-food-zepto-cafe-swiggy-bolt-blinkit-bistro": [
  "The difference was *who* had to cook.",
  "it doesn’t cook *anything*.",
  "ten minutes stopped being a reason to *choose* one.",
  "Bolt lived inside an app people *already* had.",
  "by the company that *didn’t* build one."],
 "swiggy-zomato-push-notification-copy-war": [
  "lines that people remember as *yours*.",
  "but only one of them *compounds*.",
  "is what lets the voice *stay* loose",
  "once a voice is famous, people *forge* it.",
  "*Never* guess about pregnancy, illness, money trouble or relationships."],
 "cadbury-not-just-a-cadbury-ad-ai-personalisation": [
  "The first version didn’t use *any* AI.",
  "The fewer slots, the *safer* and better it looks.",
  "has to be *generous* rather than gimmicky.",
  "because the *shopkeeper* got something.",
  "is a brand saying *your name* back to you."],
 "adobe-max-2026-sneaks-explained": [
  "almost *none* of the projects rely on typing a prompt.",
  "Copy and paste, but for *edits*.",
  "Adobe *isn’t* trying to replace the designer",
  "Change a jacket colour *once* and it holds across every shot."],
 "campa-cola-comeback-price-war": [
  "Campa owned a *number*.",
  "Why does a *coin* matter so much?",
  "A cola *your parents* drank, at ₹10, sounds like a good deal.",
  "Campa has to win on something *other* than price:",
  "is a way to lose money *slowly*.",
  "==Most brands spend years trying to own a word.=="],
 "zomato-to-eternal-house-of-brands": [
  "For a customer, *nothing* moved.",
  "The parent name is abstract *on purpose*.",
  "is where a new name costs *least*.",
  "Descriptive names age *badly* when a company expands.",
  "A house of brands *contains* damage."],
 "quick-commerce-brand-war-blinkit-zepto-instamart": [
  "has quietly turned into a *brand* war.",
  "it needs to be the *reflex*.",
  "making a big, slow-feeling brand feel *instant*.",
  "a retailer that owns the *shelf*.",
  "isn’t who delivers *fastest*."],
 "cred-against-type-celebrity-ads": [
  "broke the shortcut *on purpose*.",
  "Everyone *already* knew the joke.",
  "The joke only works if it’s *affectionate*.",
  "Against-type casting depends on *surprise*.",
  "isn’t “hire a *legend*”.",
  "==You need something your audience has a strong expectation about, and the confidence to flip it.=="],
 "amul-topical-ads-moment-marketing": [
  "Only the *topic* changes.",
  "reads as a *wink*, not a verdict.",
  "could be posted by *any* brand",
  "A *recognisable* series, repeated for months, builds memory.",
  "it kept everything the same except the *joke*."],
 "adobe-max-2026-what-it-means-for-indian-brands": [
  "only works if you *have* standards written down.",
  "A weak concept produced *faster* is still a weak ad.",
  "not on a *keynote stage*.",
  "*Everything* AI does with your product starts from them."],
 "meta-ai-info-labels-ai-creative": [
  "What the label *does* change is trust.",
  "*Never* let a model redraw your label or logo.",
  "None of that is a reason to *avoid* AI.",
  "A generated background behind a *real* product rarely bothers anyone."],
 "whatsapp-business-pricing-click-to-whatsapp-ads": [
  "WhatsApp *is* the sales channel.",
  "The ad is *still* paid like any other Meta ad.",
  "Set up a quick automated greeting, then a *human*.",
  "which ad brought *the person* in"],
 "ai-design-workflow-for-brands": [
  "AI tools are good at *expanding* ideas and bad at *choosing* between them.",
  "polished versions of the *wrong* idea.",
  "We’re *not* looking for a final image here.",
  "Every file stays *layered*.",
  "This is the step that *separates* brand work from AI slop.",
  "==Tools change monthly; the shape of the process hasn’t changed in a year.=="],
 "meta-andromeda-creative-diversity": [
  "Ten *genuinely* different concepts are different.",
  "But they *extend* a concept",
  "changes which ads get a *chance*",
  "at least the *angle* or the *format*, usually both."],
 "meta-ads-creative-system": [
  "On Meta, creative *is* targeting.",
  "An angle is the *reason to buy*",
  "You *don’t* fill every cell.",
  "on the same *winning* angle first.",
  "Nobody argued about *taste*; the system told us what to make next.",
  "==A high CPA alone doesn’t tell you what to change.=="],
 "packaging-label-rules-india-d2c": [
  "This is a *designer’s* overview, not legal advice.",
  "the *same* information as the box.",
  "scaling up is easy, scaling *down* is not.",
  "==Packaging is where branding meets regulation.=="],
 "meta-ads-budget-guide-india": [
  "The *useful* answer is a calculation",
  "One well-funded ad set learns *faster* than four starved ones.",
  "is *Meta’s* view of attribution.",
  "separate money that *proves* things from money that *earns*.",
  "it can’t *optimise* for them"],
 "trademark-registration-india-founders": [
  "*Before* you pay for a logo.",
  "who has to *rename* a brand after launch.",
  "Use ® only *after* the registration is granted",
  "Fees are charged *per class*",
  "An *invented* or unexpected word is easier.",
  "==Similar-sounding marks in the same category can be refused or opposed even if the spelling differs.=="],
 "ai-product-photography-d2c": [
  "Then they *zoom in*.",
  "The scene is often *good*.",
  "The product is often *wrong*.",
  "AI mistakes are *confident* mistakes",
  "it’s on the *fiftieth*.",
  "Is *every* word on the pack readable and correct?",
  "==If it doesn’t, that’s a misleading image, not a styling choice.=="],
 "brand-guidelines-what-to-include": [
  "*None* of them want your brand story in 40 pages.",
  "settles arguments *faster* than any rule.",
  "People copy *examples* far more reliably than they follow rules.",
  "the one that saves the *most* trouble.",
  "==Every repeated question is a missing rule.=="],
 "logo-design-cost-india": [
  "These are *typical* ranges, not rules.",
  "takes a skilled designer *hours*, not weeks.",
  "Often it’s the *last* one.",
  "so you can weigh this post knowing *where we sit*."],
 "startup-branding-checklist": [
  "Skip what you don’t need, but skip it *on purpose*.",
  "If you can’t say it in *one* sentence",
  "Say it *out loud* on a phone call.",
  "looks like a *palette*, not a brand.",
  "Make sure you *own* the source files",
  "Sort out ownership on *day one*.",
  "==Two typefaces and a tight palette, used consistently, beat a rich system used randomly.=="]
}

SKIP = re.compile(r'<(figure|table|script|style|aside|blockquote|pre|code|h[1-6]|a|em|i|mark|strong|b|sup|button|svg|footer|nav)\b.*?</\1>', re.S)


def letters(h):
    """the text a reader sees, with the place of each letter in the page; every tag, and all that is left alone, is a wall"""
    out, at, i = [], [], 0
    while i < len(h):
        if h[i] == '<':
            m = SKIP.match(h, i); j = m.end() if m else h.find('>', i) + 1
            if j <= i: j = i + 1
            out.append('\x00'); at.append(i); i = j; continue
        if h[i] == '&':
            m = re.match(r'&(?:#\d+|#x[0-9a-fA-F]+|\w+);', h[i:])
            if m:
                c = html.unescape(m[0])
                if len(c) == 1: out.append(c); at.append(i); i += len(m[0]); continue
        c = ' ' if h[i].isspace() else h[i]
        if not (c == ' ' and out and out[-1] == ' '): out.append(c); at.append(i)
        i += 1
    at.append(len(h)); return ''.join(out), at


def body(h):
    a = re.search(r'<div class="prose[ "]', h)
    if not a: return None
    b = h.find('</article>', a.start()); return (a.start(), b) if b > 0 else None


def put(h, line):
    """one line of MARKS into the page; None if its sentence isn't there, word for word and once"""
    kind = 'mark' if line.startswith('==') else 'em'; parts = line.split('==' if kind == 'mark' else '*'); plain = ''.join(parts).replace("'", '\u2019')
    s = body(h); t, at = letters(h[s[0]:s[1]]); z = t.replace("'", '\u2019'); n = z.find(plain)
    if n < 0 or z.find(plain, n + 1) >= 0: return None
    pos, cut = n, []
    for k, x in enumerate(parts):
        if k % 2: cut.append((pos, pos + len(x)))
        pos += len(x)
    p = h[s[0]:s[1]]
    for a, b in reversed(cut): p = p[:at[a]] + f'<{kind}>' + p[at[a]:at[b]] + f'</{kind}>' + p[at[b]:]
    return h[:s[0]] + p + h[s[1]:]


def words(h): return re.sub(r'\s+', ' ', re.sub(r'</?(?:em|mark)>', '', h))


TOC = re.compile(r'<nav\b[^>]*class="[^"]*toc[^"]*"[^>]*>.*?</nav>|<details\b[^>]*class="[^"]*toc[^"]*"[^>]*>.*?</details>', re.S)


def contents(h):
    return TOC.sub(lambda m: re.sub(r'(<li\b[^>]*>\s*<a\b[^>]*>)\s*\d{1,2}[.)]\s+(?=\S)', r'\1', m[0]) if '<ol' in m[0] else m[0], h)


NOTE = re.compile(r'(<li id="note-\d+"[^>]*>\s*(?:<a\b[^>]*>)?)\s*\[\d{1,2}\]\s+')


def notes(h):
    """v161: the list of sources counts by itself too: no "1. [1]"""
    return NOTE.sub(r'\1', h)


def run():
    try: done = json.load(open(KEEP, encoding='utf-8'))
    except (OSError, ValueError): done = {}
    before, n = dict(done), [0, 0, 0]
    for f in sorted(glob.glob(os.path.join(ROOT, 'blog', '*', 'index.html')) + glob.glob(os.path.join(ROOT, 'news', '**', '*.html'), recursive=True)):
        h = open(f, encoding='utf-8').read(); slug = os.path.basename(os.path.dirname(f)); z = OLD_FONT.sub(NEW_FONT, h)
        if os.sep + 'blog' + os.sep in f and body(z):
            z = notes(contents(z))
            if slug in MARKS and slug not in done:
                y = z; k = 0
                for line in MARKS[slug]:
                    x = put(y, line)
                    if x is None: NOTES.append(f'{slug}: not found, left out: {line[:70]}'); continue
                    y = x; k += 1
                if words(y) == words(z): z = y; n[1] += k; n[2] += 1; done[slug] = k
        if z != h: open(f, 'w', encoding='utf-8').write(z); WRITTEN.append(os.path.relpath(f, ROOT)); n[0] += 1
    if done != before:
        json.dump(done, open(KEEP, 'w', encoding='utf-8'), indent=1, sort_keys=True); WRITTEN.append('content/marks.json')
    if n[0]: NOTES.append(f'{n[0]} pages: real italics; {n[1]} places marked in {n[2]} posts')
