NMX Labs - site update v43 (4 December 2026)
============================================
This zip includes everything from v34 to v42 as well, so it is the only one you need.
Drop it into the root of the repository, keep the folders exactly as they are, and commit.

DELETE THESE BY HAND if you haven't already (a zip can't delete files)
  blog/author/anisha/
  stories/sitemap.xml
  assets/authors/aanya-s.webp
  assets/authors/neeraj-k.webp

WHAT CHANGED IN v43
-------------------
- New: labsnmx.com/dashboard/proposals/ - the proposals dashboard (owner only). Every proposal you send or
  download from the Proposal Creator is listed with who it went to, when and how, the options and prices,
  offers, validity, follow-ups and notes. WhatsApp and Gmail buttons open your conversation with that client;
  the follow-up buttons open a ready message and log it. Works on phones (bottom sheet, swipe to close).
- New: labsnmx.com/dashboard/proposals/new/ - the Proposal Creator, hosted. It asks for the Google sign-in as
  nmxprojects@gmail.com (or the dashboard admin key) before it opens.
- The main dashboard has a "Proposals" button next to Refresh.
- Both pages sit under /dashboard/, which robots.txt already blocks and the service worker never caches.
  No ads, no site menu, noindex.
- They need the backend: Code-Blog.gs v13 and Code-Proposals.gs (steps at the top of Code-Proposals.gs).

WHAT CHANGED IN v42
-------------------
- Phone menu: only the main pages again (Home, Blog, News, Learn, Services, Clients, About, Contact, Videos, Play,
  FAQ). The desktop hover panels no longer leak into it, and the retired Stories link is gone.
  (assets/engage.js, plus assets/nmx.js so phones fetch the new file.)

WHAT CHANGED IN v41
-------------------
- Menu panel: the header and the open panel become one frosted sheet, 70% opaque with the page blurred behind it.
- Footer: regular weight everywhere except the column headings; nothing wraps onto a second line (long titles end
  in "…"). On desktop the address sits on the bottom line next to the copyright.

WHAT CHANGED IN v40
-------------------
- Header menu is now Apple-style: hovering Blog, News, Learn, Services or About slides a full-width panel down
  from the header (big "Explore" links first, smaller columns after, the page behind softens). No arrows.
  Moving across the menu swaps panels instantly. Keyboard focus opens them too. Still plain, crawlable links.

WHAT CHANGED IN v39
-------------------
- Header menu (desktop): Blog, News, Learn, Services and About open a panel on hover or keyboard focus.
  Every link is plain HTML, so Google crawls the whole menu; a click on the top word still opens that
  section. Stamped onto every page at each build (scripts/sync_chrome.py, assets/nav.css). Phones keep
  the full-screen menu.
- Homepage: the "About us" block is gone; equal 42px space above and below the "Trending in marketing" line.
- /about/ is now the full About page, with that block at the top (now including what we publish and
  website design & build), and an updated title and description.

WHAT CHANGED IN v38 (AdSense and indexing)
------------------------------------------
- AMP: all 20 AMP copies had an extra CSS rule glued inside the required "amp-boilerplate" block.
  Google flagged one so far (Adobe MAX Sneaks); all 20 are fixed. In Search Console > AMP, press
  "Validate fix".
- No AdSense script on pages Google doesn't allow ads on: 404, the HTML sitemap, Play (games),
  Videos (mostly other people's YouTube videos). The build keeps it that way (scripts/sync_chrome.py).
  Every content page still carries the script, which is also how AdSense checks the site.

WHAT CHANGED IN v37
-------------------
Footer
- "Designed to perform." sits right under the logo like a lockup line, at the same size as the
  address. The footer now lines up with the header's content edge.

End of every post
- The email card matches the notification card: icon, heading, one short line, action at the
  bottom. "Get the next post in your inbox / One email per post. No spam. Unsubscribe whenever
  you like."

Related reading
- Every card has the same anatomy: picture, category, title (up to 4 lines), a hook of exactly
  20 words, read time. Type scales with the card, so there is no empty space at any screen size.
- All 36 posts have a new 20-word curiosity hook (content/posts.json, blog/posts.json,
  blog/extras.json). The build trims longer hooks and flags shorter ones. The homepage cards show
  the full hook too.
- The "Most read" card lists from the top; the YouTube card has a picture area like the others.

Alignment
- Header: logo on the left edge, menu dead centre, booking button and theme switch together on the
  right edge, all on the same 1200px edge as the "Latest in" bar and the footer.
- Post tools: one row of equal-height buttons; Save, Like and Share are round icon buttons.

Writing (existing posts)
- Contextual internal links: every post now links to related NMX posts inside its sentences.
- 12 posts gained a verified source quote in the house format (italic quote, publisher, linked
  title, date) followed by a line on what it means. Quotes were checked word for word on 4 Dec.
- Older posts without a notes section end with a "Sources:" line.
- The AMP copies are unchanged (Google uses the main pages).
