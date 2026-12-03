NMX Labs - site update v35 (3 December 2026, evening)
=====================================================
This zip includes everything from v34 as well (notes in README-UPLOAD-v34.txt), so upload it even
if you haven't uploaded v34 yet. Same as before: drop it into the root of the repository, keep the
folders exactly as they are, and commit. Nothing is deleted.

WHAT CHANGED IN v35
-------------------
1. Homepage "Most read this month": each card's picture now runs edge to edge across the top of
   the card, under its rounded corners, with no inner border. On phones the cards are a swipeable
   carousel.
2. Services: "Website design & build" (from ₹25,000) is in the services list, the details window,
   the enquiry form and the homepage footer.
3. The double hairlines above About and FAQ are gone.
4. The footer tagline is "Designed to perform." on every page, and in new pages from the creator.
5. Body text is tracked in by 10 (-1%) across the site.
6. Blog posts:
   - The like button sits right under the main picture ("Like this post?"), on every post. The
     build puts it there for new posts too.
   - The lines that matter are highlighted in lemon green at 40%. On the published posts they were
     picked from each post's own key takeaways (2 or 3 per post; 3 posts had none that fitted).
     Change them any time in the Content Creator: Edit a post, select the words, press Highlight.
   - Related reading is a sideways slider of tall cards: arrows on desktop, swipe on phones.
7. Phone menu: set in Liliana and works like an iPhone picker wheel. Swipe up or down and the
   option in the middle grows a little while the others shrink and fade. It opens on the page
   you're on. No "Book a session" button in it any more.

Files changed for this: assets/site.css, assets/engage.js, assets/engage.css, assets/likes.js,
index.html, scripts/build.py, scripts/likes-snippet.html, every blog post, and the footers.
