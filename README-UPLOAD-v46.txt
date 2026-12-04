NMX Labs - site update v46 (5 December 2026)
============================================
Includes everything from v44 and earlier. Drop it into the repo root, keep folders as they are, commit.
Nothing in /stories/ or assets/stories/ is in this zip: your live story and the Web Stories page are left exactly as they are.

WEB STORIES: HOW THE SITE NOW HANDLES THEM
Stories are made in the Web Story panel of the Content Creator (use v38, which also checks Google's guidelines on export).
After you upload a story, the site's build (scripts/build_v13.py, started by the GitHub Action when stories/stories.json changes,
and every night) does the rest by itself:
  - sitemap-stories.xml        every live story with its poster; added to sitemap_index.xml (found by scanning stories/, so it can't go stale)
  - the story's blog post      gets a plain-HTML "Watch this as a Web Story" link under its key takeaways (the story's "Source post")
  - the home page              gets a "Web Stories" row of the newest stories under the blog section
  - the footer                 links to /stories/ on every page
  - a check of each story      title, publisher, logo, posters, canonical, description, indexable, 4+ pages, alt text, structured data;
                               problems show in the Action log as "v13: story <slug>: ..."
Story pages are kept out of sitemap.xml and sitemap-pages.xml so each is listed once. The stories/sitemap.xml the creator writes
still works; Search Console may show both.

WHAT TO DO ONCE, IN SEARCH CONSOLE
  Sitemaps > make sure sitemap_index.xml is submitted (it now includes sitemap-stories.xml).
