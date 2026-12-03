NMX Labs — site v25 upload (2 December 2026)
=============================================

WHAT TO DO
----------
Drop everything in this folder into the root of your repository, keeping the
folder structure exactly as it is, and commit. Nothing here deletes anything;
every file either replaces one of yours or is new.

One move to be aware of: blog/author/anisha/ has become blog/author/aanya/.
The old address is kept as a redirect page, so existing links and anything
Google has indexed still land in the right place. Delete nothing by hand.


WHAT CHANGED
------------
1. Aanya Sharma (was Anisha)
   - Renamed on all 106 pages: bylines, author boxes, footers, titles, meta
     descriptions, breadcrumbs and the structured data Google reads.
   - Profile moved to /blog/author/aanya/, with /blog/author/anisha/ left
     behind as a redirect. Both sitemaps updated.

2. Author photographs
   - assets/authors/aanya.webp and assets/authors/neeraj.webp (320x320).
   - They replace the letter circles everywhere those appeared: 41 places.
   - The styling is inline, so they look right whether or not site.css has
     a rule for them.

3. Instagram
   - Each author box and profile now carries a one-line invitation with the
     Instagram mark, linked:
       Neeraj  -> instagram.com/pixelsnchai
       Aanya Sharma   -> instagram.com/basicallyaanya
   - Both handles are also in each page's structured data as "sameAs", which
     is how Google ties a byline to a real person. That is worth having.

4. Cookie banner, and consent that actually does something
   - New file: assets/cookie-consent.js
   - A short snippet now sits in each page's <head> BEFORE Google Analytics,
     AdSense and the Meta Pixel. It sets Google Consent Mode to "denied" and
     revokes the Pixel until the reader chooses. Nothing that measures or
     advertises runs before they answer.
   - The banner offers Accept all / Only what's needed / Choose, and the
     choice is kept in the reader's own browser, not on a server.
   - A "Cookie settings" link is in the footer of every page, and anything
     linking to #cookie-settings reopens the panel.
   - A browser sending Global Privacy Control or Do Not Track is taken at its
     word: nothing is switched on and the banner does not appear.
   - AMP pages carry no ads or Pixel, so they are left alone.

5. Privacy policy
   - Section 8 rewritten around the banner: the three groups, what each one
     turns on, how to change it later, what happens with GPC/DNT, and links
     to Google's and Meta's own cookie policies. Dated 2 December 2026.


PAGES NOT IN THIS ZIP
---------------------
This zip holds the 106 pages that were in the v24 set. If you have pages
outside it — the homepage and /clients/ are the likely ones — they will not
show the banner until they carry two lines. Add them by hand, or republish
those pages from Content Blog Creator v26, which now writes both into every
page it builds.

  a) Immediately BEFORE the googletagmanager script tag in <head>:

<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
(function(){var c=null;try{c=JSON.parse(localStorage.getItem('nmx-consent')||'null');}catch(e){}
if(!c||c.v!==1)c={v:1,analytics:false,ads:false};window.NMX_CONSENT=c;
var a=c.analytics?'granted':'denied',d=c.ads?'granted':'denied';
gtag('consent','default',{ad_storage:d,ad_user_data:d,ad_personalization:d,analytics_storage:a,functionality_storage:'granted',security_storage:'granted',wait_for_update:500});})();</script>

  b) Just before </head>:

<script defer src="/assets/cookie-consent.js?v=1"></script>

  c) And, in the Meta Pixel block, immediately above fbq('init', ...):

if(!(window.NMX_CONSENT&&window.NMX_CONSENT.ads))fbq('consent','revoke');


CHECKED BEFORE THIS WAS PACKAGED
--------------------------------
- All 107 HTML files parse, including the 20 AMP pages.
- All 204 JSON-LD blocks parse; all 81 author blocks carry the right handle.
- Both sitemaps are well-formed XML.
- No "Anisha" left anywhere except the redirect path itself.
- The banner was driven through a real page: defaults denied, granular
  choice saved, consent update delivered to gtag, footer link reopens it.
- No inline styles were added to any AMP page.
