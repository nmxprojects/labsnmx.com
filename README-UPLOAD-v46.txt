NMX Labs - site update v46 (5 December 2026)
============================================
Includes everything from v44 and earlier. Drop it into the repo root, keep folders as they are, commit.
This zip has nothing from /stories/ or assets/stories/.

WEB STORIES NOW LIVE AT labsnmx.com/web-stories/<slug>/
ORDER: upload this zip first, then the Web Story zip from Content Creator v39 (it creates /web-stories/ and moves your Spotify story).
  - Creator v39 writes web-stories/<slug>/, assets/web-stories/<slug>/, web-stories/stories.json, web-stories/index.html,
    sitemap-stories.xml and sitemap_index.xml (with the stories sitemap added) and robots.txt. The sitemap no longer depends on any build.
  - The site build (scripts/build_v13.py) keeps sitemap-stories.xml correct by scanning web-stories/, links each story from its blog post
    (plain HTML, under the key takeaways), adds a Web Stories row on the home page, and prints problems as "v13: story <slug>: ...".
  - The footer links to /web-stories/ on every page.
IN SEARCH CONSOLE: Sitemaps > submit sitemap_index.xml (it includes sitemap-stories.xml).
NOTE: .github/workflows/ is a hidden folder; edit publish-scheduled.yml on GitHub directly if drag-and-drop skips it.
