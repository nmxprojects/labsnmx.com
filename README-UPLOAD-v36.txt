NMX Labs - site update v36 (3 December 2026, night)
===================================================
This zip includes everything from v34 and v35 as well, so it is the only one you need.
Drop it into the root of the repository, keep the folders exactly as they are, and commit.

DELETE THESE BY HAND (a zip can't delete files; on GitHub open each one and press the bin icon)
  blog/author/anisha/            the old author address; only Aanya and Neeraj remain
  stories/sitemap.xml            listed three retired Web Story addresses that redirect
  assets/authors/aanya-s.webp    renamed to assets/authors/aanya.webp
  assets/authors/neeraj-k.webp   renamed to assets/authors/neeraj.webp

WHAT CHANGED IN v36
-------------------
Posts
- The like button is back at the end, right under "Image credits", and the heart is always the
  filled one. The like count near the byline uses the same heart, same size.
- Related reading runs the full width of the browser as tall cards, five and a half on show, with
  the picture taking the top 30%. On phones it is a swipeable carousel.
- "Get the next post as a notification" and "Get new posts in your inbox" sit side by side on
  desktop and stack on phones.
- Author box: iPhone-style squircle photo, centred against the text.
- Names: Aanya Sharma and Neeraj everywhere (pages, schema, feeds, footers). Author addresses are
  /blog/author/aanya/ and /blog/author/neeraj/ only.
- Bylines show the publishing time as well as the date ("30 November 2026, 11:31 am IST"), on
  every post, old ones included. The build keeps it that way.
- Phones and iPhone: body text 16px on a 26px line, no tracking. "Quick answers" and "Notes and
  sources" stay folded until tapped (a citation tap opens the notes).

Every page
- One footer everywhere, the homepage and Clients page included (scripts/partials/footer.html +
  assets/footer.css). The build re-stamps it on every page each time it runs
  (scripts/sync_chrome.py), so pages made by the Content Creator can't drift. On phones it is a
  clean stack: tagline, contact icons, then folding groups.
- The header was already identical across the site and the creator; nothing to change there.

Blog page (phones only)
- "Notes from the studio" topics are small bento tiles with short copy.

Search and indexing
- Homepage title, description, social cards and schema now say what the site is first: marketing,
  advertising, branding and AI news and analysis from India (marked as a news publisher with
  editorial standards), with the studio second. News page title and description match.
- A "Trending in marketing" strip under the homepage header shows the latest news headlines,
  written into the page and refreshed from news/latest.json.
- Removed the homepage link to the retired Web Stories and the stale stories sitemap.
- One news story had research markers like [2.1.3] in its summary; cleaned, and the news build now
  strips them.

AFTER UPLOADING, IN GOOGLE SEARCH CONSOLE
1. Sitemaps: if stories/sitemap.xml is listed, remove it. Keep sitemap_index.xml (or sitemap.xml).
2. Page indexing > each reason > "Validate fix".
3. URL inspection > "Request indexing" for the homepage, /news/ and /blog/.
