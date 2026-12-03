NMX Labs - site update v34 (3 December 2026)
============================================

WHAT TO DO
----------
Drop everything in this zip into the root of your repository, keeping the folders exactly as they
are, and commit. Nothing is deleted; every file either replaces one of yours or is new.
The site's colours, fonts and look are unchanged.

After it is live: on your Samsung and your iPhone, remove the NMX Labs icon from the home screen
and add it again. Phones keep the old icon until you do.


WHAT CHANGED
------------
1. App icon (Android and iPhone)
   - Every icon is now the yellow square, edge to edge, with the blue nmx mark: favicons,
     the iPhone home-screen icon (favicon-180.png) and the Android app icons.
   - The old iPhone icon was a cream rounded square with see-through corners, which is why
     iOS showed a white background. It is now solid yellow, so iOS rounds it itself.
   - Android gets proper "maskable" icons (192 and 512), so Samsung's launcher fills the whole
     shape with yellow instead of shrinking the logo onto a white plate.
   - Icon links carry ?v=2 so browsers fetch the new files.

2. Homepage
   - Services: a new section, "Need a hand with the stuff we write about?", a clean price list
     (Creative + Meta ads first) beside a short intro, two buttons and three reasons to trust you.
     Tapping a service still opens the same details window and cart. It sits after the blog and
     Pinterest sections now, so the content comes first. The old service tiles at the top of the
     phone view are gone; the same new section shows on phones.
   - "Brands we've worked with" moved to the bottom, just above the footer, with plenty of space,
     larger logos and a "See the work" link. It no longer runs into the services heading.
   - From the blog: the circles around the headline are always the 6 newest posts, newest first.
     assets/home-latest.js also checks content/posts.json in the browser, so a post published
     after the last build appears straight away, and "Read all N posts" counts itself.
     The cards underneath are now "Most read this month" (from content/popular.json), so they
     never repeat the circles. scripts/build.py builds it this way from now on.
   - Blog and News are no longer highlighted in the menu (all pages, phone tab bar included).
   - Phone menu: the "Book a 1:1 Session" button text was invisible (same colour as the button)
     and About/Contact appeared twice on the homepage. Both fixed (assets/engage.js).

3. Blog posts
   - Headings are clearly heavier than body text: Liliana only comes in one light weight, so the
     H2s are thickened with a hairline stroke and made larger; H3s are bold Inter. This applies to
     every published post automatically (assets/site.css).
   - "What we'd do this week" removed from the two posts that had it.
   - The like button: a real heart that fills, the like count inside the button, a burst of sparks
     and a ring when someone likes, a small heartbeat on tap and a light vibration on phones. The
     heading no longer disappears after a like, so nothing jumps. Works on every published post
     without touching them (assets/likes.js + assets/site.css). No change to Code-Likes.gs.

4. Phones and accessibility
   - Form fields are 16px on phones so iOS doesn't zoom in, safe-area padding for notched
     phones, bigger tap targets on tags and breadcrumbs.

Files from the nightly build (blog listings, learn pages, feed) are included because the
homepage and listings were rebuilt with the new layout.
