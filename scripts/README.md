# How publishing works

`content/posts.json` is the single list of posts. Each entry:

```json
{
 "slug": "youtube-partner-programme-2027",
 "status": "scheduled",            // "published" | "scheduled" | "draft"
 "date": "2026-11-30",             // publish date (India time). Max 2 posts per date: the build refuses more.
 "modified": "2026-11-30",
 "track": "growth",                // "studio" (regular posts) or "growth" (YouTube / Instagram / SEO / policy changes)
 "category": "growth",             // design-news, ai-design, adobe, meta-ads, branding, brand-stories, growth
 "category_label": "Growth playbook",
 "author": "neeraj", "author_name": "Neeraj",
 "read_min": 5,
 "title": "...", "dek": "...",     // dek = one-paragraph summary used in listings, the feed and emails
 "image": "youtube-partner-programme-2027",   // needs assets/blog/<image>.jpg, .webp and -640.webp
 "image_alt": "...",
 "has_amp": false, "popular": false,
 "takeaways": ["...", "...", "..."], // shown as "The 60-second read" in the new-post email
 "time": "18:30"                   // v15, optional: goes live at this India time on its date (24-hour)
}
```

Commands (Python 3, no packages needed):

- `python scripts/build.py --check` shows what's scheduled and whether each file is in place.
- `python scripts/build.py` publishes anything due today and rebuilds listings, rails, feed, sitemaps and blog/posts.json.
- `python scripts/build.py --today 2026-12-01` previews the site as it will look on that date (don't commit the result).

The GitHub Action in `.github/workflows/publish-scheduled.yml` checks every 30 minutes (v15) with
`python scripts/build.py --due` and runs the full build when a post or story is due, plus once a night (00:00–01:00 IST).
If you upload by hand instead, run `python scripts/build.py` before each upload.

## Publish times and instant notifications (v15)

- A post or news story with `"time": "HH:MM"` (India time) goes live at the first check after that time on its date.
- A news story in `content/news.json` can carry `"push": "instant"`, `"push_audience": "blog"` or `"all"`, and optional
  `"push_title"` / `"push_text"`. The build gives each story `live_at` the first time it shows it; a story marked instant
  is then announced by `scripts/push_news.py`, which waits until it is on labsnmx.com and starts `send-push.yml`.
  `pushed_at` records the send. Each story gets its own notification. The original `"notify": true` still works.
- `"image_caption"` shows under a story's picture on /news/, with `"image_credit"` (linked to `"image_credit_url"`).
- `python scripts/build.py --due` prints what is due right now, without building.
- Content Blog Creator v10 writes all of these fields for you.

## Changing a publish time (v19)

"Change time" and "Publish now" under Coming up on labsnmx.com/dashboard/ ask Code-Blog.gs to start
`.github/workflows/reschedule.yml`, which runs `scripts/reschedule.py` and commits the new date and time. If that time
has already come, it starts "Publish scheduled posts" at once. The workflow file has to be on the main branch; without it
the dashboard says GitHub can't find it.

- It accepts every name a backend version may send (kind/type, item/id/slug, date/new_date, time/new_time, at), so a
  newer or older Code-Blog.gs keeps working without changing the workflow.
- If a publish run or an upload changes the branch while it runs, it starts again from the newest copy (up to 5 times).
- By hand: Actions > Change a publish time > Run workflow, or
  `KIND=post ITEM=<slug> NEW_DATE=2026-12-02 NEW_TIME=09:00 python scripts/reschedule.py` before an upload.

## Learn (Creator school) and Play (v5)

`content/lessons.json` lists the lessons; each lesson's text lives in `content/learn/<slug>.html` (plain `<p>`, `<h2>`,
`<h3>`, `<ul>`, `<ol>`). Each entry: `slug`, `status`, `date`, `author` (neeraj or anisha), `title`, `short` (a short
title for cards), `dek`, `read_min`, `takeaways` (the Quick summary), `quiz` (3 questions: `q`, `o` = four options,
`a` = index of the right one, `why`). Picture: `assets/learn/learn-<slug>.jpg`, `.webp` and `-640.webp` (1200 x 675),
like blog images. A lesson dated in the future stays hidden until its date; max 2 lessons per date.

`content/quiz-extra.json` holds the Branding and Meta ads questions for /play/.

- `python scripts/build_learn.py` rebuilds /learn/, every lesson page, /play/ and `assets/quiz-bank.js`.
- `python scripts/build.py` now runs that too, adds Learn and Play to the sitemaps, and adds the Learn / Play links to
  every page's menu and footer. The nightly GitHub Action does all of this; changing the lesson files also triggers it.

## The "New" badge, real publish times, NewsArticle and social posts (v20)

- **New badge.** One rule everywhere (homepage "Start with these", the blog tiles, category and author pages, the blog
  bento): the newest live post always shows "New"; every other post shows it for 48 hours after it went live (`live_at`).
  Each badge other than the newest carries `data-new-until`, and `assets/engage.js` removes it when the time is up, so it
  disappears on time even when nothing has been published since. Before v20 the rules were 3 days, 2 days and 4 days.
- **Publish times.** `datePublished`, `article:published_time` and the byline's `<time datetime>` now carry the time the post
  went live, in India time (`2026-11-29T13:02:58+05:30`), from `live_at`, else the post's `time`. A back-dated post keeps its
  own date. `sitemap-news.xml` uses the same time (it said 09:00 for every post before).
- **article_type.** A post in `content/posts.json` can carry `"article_type": "NewsArticle"` (or `BlogPosting`, `Article`).
  The build sets it in the page's structured data. Content Blog Creator v21 writes it: timely stories are NewsArticle,
  evergreen guides stay BlogPosting. Addresses stay under /blog/ (moving them would reset what they've earned in Google).
- **Social posts.** Posts made with Content Blog Creator v21 can show Instagram, X, LinkedIn and YouTube posts
  (`<figure class="sx">`) and a "Who's in this story" box with the person's profiles (also given to Google as `about`).
  `assets/social-embeds.js` loads Instagram's and X's own embed scripts when a post scrolls near; styles are in site.css.
- **Your font.** "From where we sit", "The angle nobody's covering" and the NMX take on /news/ are set in Liliana.
